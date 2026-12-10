from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import (
    ListView,
    CreateView,
    UpdateView,
    DeleteView,
    DetailView,
    TemplateView,
    View,
)

from apps.crops.models import Crop
from apps.analytics.models import Expense
from .models import Buyer, Sale, Invoice
from .forms import BuyerForm, SaleForm, FarmExpenseForm, FinancialFilterForm
from .business_services import (
    get_farm_financial_summary,
    generate_invoice_pdf,
    generate_financial_pdf_report,
    generate_financial_excel_csv,
)


# --- Customer / Buyer Management ---


class BuyerListView(LoginRequiredMixin, ListView):
    """Customer / Buyer directory for the farmer."""

    model = Buyer
    template_name = "sales/buyer_list.html"
    context_object_name = "buyers"
    paginate_by = 20

    def get_queryset(self):
        return Buyer.objects.filter(
            Q(farmer=self.request.user) | Q(farmer__isnull=True)
        ).order_by("name")


class BuyerCreateView(LoginRequiredMixin, CreateView):
    """Creates a customer profile."""

    model = Buyer
    form_class = BuyerForm
    template_name = "sales/buyer_form.html"
    success_url = reverse_lazy("sales:buyer_list")

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        messages.success(self.request, f"Customer '{form.instance.name}' added successfully.")
        return super().form_valid(form)


class BuyerUpdateView(LoginRequiredMixin, UpdateView):
    """Updates a customer profile."""

    model = Buyer
    form_class = BuyerForm
    template_name = "sales/buyer_form.html"
    success_url = reverse_lazy("sales:buyer_list")

    def get_queryset(self):
        return Buyer.objects.filter(farmer=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, f"Customer '{form.instance.name}' updated.")
        return super().form_valid(form)


class BuyerDeleteView(LoginRequiredMixin, DeleteView):
    """Deletes a customer profile."""

    model = Buyer
    success_url = reverse_lazy("sales:buyer_list")

    def get_queryset(self):
        return Buyer.objects.filter(farmer=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Customer removed.")
        return super().delete(request, *args, **kwargs)


# --- Sales Management ---


class SaleListView(LoginRequiredMixin, ListView):
    """Harvest crop sales journal with search, status filters and revenue summary."""

    model = Sale
    template_name = "sales/sale_list.html"
    context_object_name = "sales"
    paginate_by = 20

    def get_queryset(self):
        qs = Sale.objects.filter(farmer=self.request.user).select_related("buyer", "crop", "crop_cycle")
        q = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status", "").strip()
        crop_id = self.request.GET.get("crop", "").strip()

        if q:
            qs = qs.filter(Q(crop__name__icontains=q) | Q(buyer__name__icontains=q))
        if status:
            qs = qs.filter(payment_status=status)
        if crop_id:
            qs = qs.filter(crop_id=crop_id)

        return qs.distinct()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user_sales = Sale.objects.filter(farmer=self.request.user)

        total_rev = Decimal("0.00")
        total_paid = Decimal("0.00")
        for s in user_sales:
            total_rev += s.total_amount
            total_paid += s.amount_paid

        ctx["total_revenue"] = total_rev
        ctx["total_collected"] = total_paid
        ctx["total_outstanding"] = max(Decimal("0.00"), total_rev - total_paid)
        ctx["crops"] = Crop.objects.all().order_by("name")
        ctx["q"] = self.request.GET.get("q", "")
        ctx["selected_status"] = self.request.GET.get("status", "")
        ctx["selected_crop"] = self.request.GET.get("crop", "")
        ctx["status_choices"] = Sale.PAYMENT_STATUS
        return ctx


class SaleCreateView(LoginRequiredMixin, CreateView):
    """Records a new harvest sale and generates an invoice within an atomic transaction."""

    model = Sale
    form_class = SaleForm
    template_name = "sales/sale_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def form_valid(self, form):
        with transaction.atomic():
            form.instance.farmer = self.request.user
            response = super().form_valid(form)
            # Create unique invoice ensuring no duplicates
            Invoice.objects.get_or_create(sale=self.object)
            messages.success(
                self.request,
                f"Sale #{self.object.pk} for {self.object.crop.name} recorded. Invoice generated.",
            )
            return response

    def get_success_url(self):
        return reverse_lazy("sales:sale_detail", kwargs={"pk": self.object.pk})


class SaleUpdateView(LoginRequiredMixin, UpdateView):
    """Updates sale transaction details."""

    model = Sale
    form_class = SaleForm
    template_name = "sales/sale_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_queryset(self):
        return Sale.objects.filter(farmer=self.request.user)

    def form_valid(self, form):
        with transaction.atomic():
            response = super().form_valid(form)
            Invoice.objects.get_or_create(sale=self.object)
            messages.success(self.request, f"Sale #{self.object.pk} updated successfully.")
            return response

    def get_success_url(self):
        return reverse_lazy("sales:sale_detail", kwargs={"pk": self.object.pk})


class SaleDeleteView(LoginRequiredMixin, DeleteView):
    """Deletes a sale and its corresponding invoice (multi-tenant protected)."""

    model = Sale
    template_name = "sales/sale_confirm_delete.html"
    success_url = reverse_lazy("sales:sale_list")

    def get_queryset(self):
        return Sale.objects.filter(farmer=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Sale record and invoice removed.")
        return super().delete(request, *args, **kwargs)


class SaleDetailView(LoginRequiredMixin, DetailView):
    """Invoice preview & transaction detail view."""

    model = Sale
    template_name = "sales/sale_detail.html"
    context_object_name = "sale"

    def get_queryset(self):
        return Sale.objects.filter(farmer=self.request.user).select_related(
            "buyer", "crop", "crop_cycle", "invoice"
        )


class InvoiceGenerateView(LoginRequiredMixin, View):
    """Streams a high-fidelity PDF invoice generated with ReportLab."""

    def get(self, request, sale_id):
        sale = get_object_or_404(Sale, pk=sale_id, farmer=request.user)
        invoice, _ = Invoice.objects.get_or_create(sale=sale)

        try:
            pdf_bytes = generate_invoice_pdf(invoice)
            response = HttpResponse(pdf_bytes, content_type="application/pdf")
            response["Content-Disposition"] = f'inline; filename="{invoice.invoice_number}.pdf"'
            return response
        except Exception:
            # Fallback text representation if PDF engine encounters an issue
            content = (
                f"INVOICE: {invoice.invoice_number}\n"
                f"Date: {sale.sale_date}\n"
                f"Farmer: {sale.farmer}\n"
                f"Buyer: {sale.buyer.name}\n"
                f"Crop: {sale.crop.name} - {sale.quantity_kg} kg @ ₹{sale.price_per_kg}/kg\n"
                f"Total Amount: ₹{sale.total_amount}\n"
                f"Amount Paid: ₹{sale.amount_paid}\n"
                f"Balance Due: ₹{sale.balance_due}\n"
            )
            return HttpResponse(content, content_type="text/plain")


# --- Farm Expense Records (Seeds, Fertilizer, Labour, Transport) ---


class FarmExpenseListView(LoginRequiredMixin, ListView):
    """Farm expenses log (seeds, fertilizers, pesticides, labor, transport, equipment)."""

    model = Expense
    template_name = "sales/expense_list.html"
    context_object_name = "expenses"
    paginate_by = 25

    def get_queryset(self):
        qs = Expense.objects.filter(
            Q(farmer=self.request.user) | Q(crop_cycle__farmer=self.request.user)
        ).select_related("crop", "crop_cycle")

        cat = self.request.GET.get("category", "").strip()
        crop_id = self.request.GET.get("crop", "").strip()

        if cat:
            qs = qs.filter(category=cat)
        if crop_id:
            qs = qs.filter(Q(crop_id=crop_id) | Q(crop_cycle__crop_id=crop_id))

        return qs.distinct()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        all_user_exp = Expense.objects.filter(
            Q(farmer=self.request.user) | Q(crop_cycle__farmer=self.request.user)
        )
        ctx["total_expenses"] = sum(e.amount for e in all_user_exp)
        ctx["categories"] = Expense.CATEGORY_CHOICES
        ctx["crops"] = Crop.objects.all().order_by("name")
        ctx["selected_category"] = self.request.GET.get("category", "")
        ctx["selected_crop"] = self.request.GET.get("crop", "")
        return ctx


class FarmExpenseCreateView(LoginRequiredMixin, CreateView):
    """Records a seed/fertilizer/labour/transport expense."""

    model = Expense
    form_class = FarmExpenseForm
    template_name = "sales/expense_form.html"
    success_url = reverse_lazy("sales:expense_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        messages.success(self.request, f"Expense of ₹{form.instance.amount} recorded.")
        return super().form_valid(form)


class FarmExpenseDeleteView(LoginRequiredMixin, DeleteView):
    """Deletes an expense record (multi-tenant protected)."""

    model = Expense
    success_url = reverse_lazy("sales:expense_list")

    def get_queryset(self):
        return Expense.objects.filter(
            Q(farmer=self.request.user) | Q(crop_cycle__farmer=self.request.user)
        )

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Expense record removed.")
        return super().delete(request, *args, **kwargs)


# --- Financial Summary & P&L Statement ---


class FinancialSummaryView(LoginRequiredMixin, TemplateView):
    """
    Comprehensive farm business dashboard:
    Gross revenue, Direct expenses, Operating expenses, Gross profit, Net profit & margins.
    """

    template_name = "sales/financial_summary.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        farmer = self.request.user

        filter_form = FinancialFilterForm(self.request.GET)
        crop = filter_form.cleaned_data.get("crop") if filter_form.is_valid() else None
        start_date = filter_form.cleaned_data.get("start_date") if filter_form.is_valid() else None
        end_date = filter_form.cleaned_data.get("end_date") if filter_form.is_valid() else None

        summary = get_farm_financial_summary(
            farmer=farmer,
            start_date=start_date,
            end_date=end_date,
            crop_id=crop.pk if crop else None,
        )

        ctx["summary"] = summary
        ctx["filter_form"] = filter_form
        ctx["crops"] = Crop.objects.all().order_by("name")
        return ctx


class FinancialReportPDFView(LoginRequiredMixin, View):
    """Downloads official Profit & Loss Statement PDF report."""

    def get(self, request):
        farmer = request.user
        summary = get_farm_financial_summary(farmer=farmer)
        pdf_bytes = generate_financial_pdf_report(farmer, summary)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="Farm_Profit_Loss_Statement.pdf"'
        return response


class FinancialReportExcelView(LoginRequiredMixin, View):
    """Downloads complete farm financial ledger in CSV / Excel format."""

    def get(self, request):
        farmer = request.user
        summary = get_farm_financial_summary(farmer=farmer)
        csv_data = generate_financial_excel_csv(farmer, summary)
        response = HttpResponse(csv_data, content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="Farm_Financial_Report.csv"'
        return response
