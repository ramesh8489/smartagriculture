from datetime import date, timedelta
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView, DeleteView

from apps.crops.models import Crop, CropCycle
from apps.farmers.models import Farm
from .models import InventoryItem, StockTransaction, Supplier
from .forms import (
    SupplierForm,
    InventoryItemForm,
    StockPurchaseForm,
    StockIssueForm,
    StockAdjustmentForm,
)
from .services import (
    record_stock_transaction,
    get_inventory_dashboard_metrics,
    generate_inventory_csv_export,
)


# ==============================================================================
# INVENTORY ITEM VIEWS
# ==============================================================================


class InventoryItemListView(LoginRequiredMixin, ListView):
    """
    Catalog of inventory items with live stock metrics, category filtering,
    stock status filtering, search, and pagination.
    """

    model = InventoryItem
    template_name = "inventory/item_list.html"
    context_object_name = "items"
    paginate_by = 15

    def get_queryset(self):
        qs = InventoryItem.objects.filter(farmer=self.request.user).select_related(
            "crop", "preferred_supplier"
        ).order_by("category", "name")

        # Search filter
        query = self.request.GET.get("q", "").strip()
        if query:
            qs = qs.filter(
                Q(name__icontains=query)
                | Q(sku__icontains=query)
                | Q(storage_location__icontains=query)
                | Q(preferred_supplier__name__icontains=query)
            )

        # Category filter
        cat = self.request.GET.get("category", "").strip()
        if cat:
            qs = qs.filter(category=cat)

        # Status filter
        status_filter = self.request.GET.get("status", "").strip()
        if status_filter:
            # We filter in memory or evaluate based on stock status
            filtered_ids = []
            for item in qs:
                stock = item.current_stock
                if status_filter == "out_of_stock" and stock <= Decimal("0.00"):
                    filtered_ids.append(item.id)
                elif status_filter == "low_stock" and item.minimum_threshold > Decimal("0.00") and stock <= item.minimum_threshold:
                    filtered_ids.append(item.id)
                elif status_filter == "adequate" and (item.minimum_threshold == Decimal("0.00") or stock > item.minimum_threshold) and stock > Decimal("0.00"):
                    filtered_ids.append(item.id)
                elif status_filter == "expiring_soon" and item.expiring_batches_count > 0:
                    filtered_ids.append(item.id)
                elif status_filter == "expired" and item.expired_batches_count > 0:
                    filtered_ids.append(item.id)
            qs = qs.filter(id__in=filtered_ids)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["metrics"] = get_inventory_dashboard_metrics(self.request.user)
        ctx["current_q"] = self.request.GET.get("q", "")
        ctx["current_category"] = self.request.GET.get("category", "")
        ctx["current_status"] = self.request.GET.get("status", "")
        ctx["categories"] = InventoryItem.CATEGORY_CHOICES
        return ctx


class InventoryItemDetailView(LoginRequiredMixin, DetailView):
    """
    Detailed profile of an inventory item including verified stock,
    active batches, recent movements, and supplier details.
    """

    model = InventoryItem
    template_name = "inventory/item_detail.html"
    context_object_name = "item"

    def get_queryset(self):
        return InventoryItem.objects.filter(farmer=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        item = self.object
        ctx["recent_transactions"] = item.transactions.all()[:20]
        ctx["inward_batches"] = item.transactions.filter(
            transaction_type="purchase"
        ).order_by("-date")[:10]
        return ctx


class InventoryItemCreateView(LoginRequiredMixin, CreateView):
    """Create a new inventory input/material item."""

    model = InventoryItem
    form_class = InventoryItemForm
    template_name = "inventory/item_form.html"
    success_url = reverse_lazy("inventory:item_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        messages.success(self.request, f"Item '{form.instance.name}' added to inventory catalog.")
        return super().form_valid(form)


class InventoryItemUpdateView(LoginRequiredMixin, UpdateView):
    """Update item specifications, reorder threshold, or preferred supplier."""

    model = InventoryItem
    form_class = InventoryItemForm
    template_name = "inventory/item_form.html"

    def get_queryset(self):
        return InventoryItem.objects.filter(farmer=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def get_success_url(self):
        return reverse("inventory:item_detail", kwargs={"pk": self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, f"Item '{form.instance.name}' updated successfully.")
        return super().form_valid(form)


class InventoryItemDeleteView(LoginRequiredMixin, DeleteView):
    """Delete an item only if no stock transactions exist."""

    model = InventoryItem
    template_name = "inventory/item_confirm_delete.html"
    success_url = reverse_lazy("inventory:item_list")

    def get_queryset(self):
        return InventoryItem.objects.filter(farmer=self.request.user)

    def post(self, request, *args, **kwargs):
        item = self.get_object()
        if item.transactions.exists():
            messages.error(
                request,
                f"Cannot delete '{item.name}' because it has {item.transactions.count()} recorded stock transactions. "
                "Archiving or stock adjustments should be used instead to maintain accounting integrity."
            )
            return redirect("inventory:item_detail", pk=item.pk)
        messages.success(request, f"Item '{item.name}' removed from inventory.")
        return super().post(request, *args, **kwargs)


# ==============================================================================
# STOCK TRANSACTIONS & MOVEMENTS (PURCHASE, ISSUE, ADJUSTMENT)
# ==============================================================================


class StockTransactionListView(LoginRequiredMixin, ListView):
    """
    Comprehensive stock movement history ledger with transaction filters,
    crop linkages, and pagination.
    """

    model = StockTransaction
    template_name = "inventory/transaction_list.html"
    context_object_name = "transactions"
    paginate_by = 25

    def get_queryset(self):
        qs = StockTransaction.objects.filter(farmer=self.request.user).select_related(
            "item", "supplier", "crop_cycle", "crop", "farm"
        ).order_by("-date", "-id")

        # Type filter
        tx_type = self.request.GET.get("type", "").strip()
        if tx_type:
            qs = qs.filter(transaction_type=tx_type)

        # Item filter
        item_id = self.request.GET.get("item", "").strip()
        if item_id:
            qs = qs.filter(item_id=item_id)

        # Date range
        start_date = self.request.GET.get("start_date", "").strip()
        end_date = self.request.GET.get("end_date", "").strip()
        if start_date:
            qs = qs.filter(date__gte=start_date)
        if end_date:
            qs = qs.filter(date__lte=end_date)

        # Search
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(item__name__icontains=q)
                | Q(invoice_number__icontains=q)
                | Q(batch_number__icontains=q)
                | Q(purpose__icontains=q)
                | Q(notes__icontains=q)
            )

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["items"] = InventoryItem.objects.filter(farmer=self.request.user).order_by("name")
        ctx["current_type"] = self.request.GET.get("type", "")
        ctx["current_item"] = self.request.GET.get("item", "")
        ctx["start_date"] = self.request.GET.get("start_date", "")
        ctx["end_date"] = self.request.GET.get("end_date", "")
        ctx["current_q"] = self.request.GET.get("q", "")
        ctx["types"] = StockTransaction.TRANSACTION_CHOICES
        return ctx


class StockPurchaseCreateView(LoginRequiredMixin, View):
    """
    Records an inward purchase receipt. Uses the atomic service to enforce
    row locking and automatic expense synchronization.
    """

    template_name = "inventory/purchase_form.html"

    def get(self, request):
        item_id = request.GET.get("item")
        form = StockPurchaseForm(farmer=request.user, item_id=item_id)
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = StockPurchaseForm(request.POST, farmer=request.user)
        if form.is_valid():
            try:
                st = record_stock_transaction(
                    farmer=request.user,
                    item=form.cleaned_data["item"],
                    transaction_type="purchase",
                    quantity=form.cleaned_data["quantity"],
                    unit_price=form.cleaned_data["unit_price"],
                    date_val=form.cleaned_data["date"],
                    batch_number=form.cleaned_data["batch_number"],
                    expiry_date=form.cleaned_data["expiry_date"],
                    supplier=form.cleaned_data["supplier"],
                    invoice_number=form.cleaned_data["invoice_number"],
                    crop=form.cleaned_data["crop"],
                    crop_cycle=form.cleaned_data["crop_cycle"],
                    purpose=form.cleaned_data["purpose"],
                    notes=form.cleaned_data["notes"],
                    auto_record_expense=form.cleaned_data["auto_record_expense"],
                    created_by=request.user,
                )
                messages.success(
                    request,
                    f"Stock purchase recorded: +{st.quantity} {st.item.unit} of '{st.item.name}' added to inventory."
                )
                return redirect("inventory:item_detail", pk=st.item.pk)
            except ValidationError as e:
                for field, errs in e.message_dict.items():
                    for err in errs:
                        form.add_error(field if field in form.fields else None, err)
            except Exception as e:
                messages.error(request, f"Error recording purchase: {str(e)}")

        return render(request, self.template_name, {"form": form})


class StockIssueCreateView(LoginRequiredMixin, View):
    """
    Issues stock for field/crop cycle consumption with atomic validation
    and negative stock prevention.
    """

    template_name = "inventory/issue_form.html"

    def get(self, request):
        item_id = request.GET.get("item")
        cycle_id = request.GET.get("cycle")
        form = StockIssueForm(farmer=request.user, item_id=item_id)
        if cycle_id:
            try:
                cycle = CropCycle.objects.get(id=cycle_id, farmer=request.user)
                form.initial["crop_cycle"] = cycle.id
                form.initial["crop"] = cycle.crop.id
                form.initial["farm"] = cycle.farm.id
            except CropCycle.DoesNotExist:
                pass
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = StockIssueForm(request.POST, farmer=request.user)
        if form.is_valid():
            try:
                st = record_stock_transaction(
                    farmer=request.user,
                    item=form.cleaned_data["item"],
                    transaction_type="issue",
                    quantity=form.cleaned_data["quantity"],
                    date_val=form.cleaned_data["date"],
                    farm=form.cleaned_data["farm"],
                    crop=form.cleaned_data["crop"],
                    crop_cycle=form.cleaned_data["crop_cycle"],
                    purpose=form.cleaned_data["purpose"],
                    notes=form.cleaned_data["notes"],
                    created_by=request.user,
                )
                messages.success(
                    request,
                    f"Stock issued: -{st.quantity} {st.item.unit} of '{st.item.name}' issued for field usage."
                )
                return redirect("inventory:item_detail", pk=st.item.pk)
            except ValidationError as e:
                for field, errs in e.message_dict.items():
                    for err in errs:
                        form.add_error(field if field in form.fields else None, err)
            except Exception as e:
                messages.error(request, f"Error issuing stock: {str(e)}")

        return render(request, self.template_name, {"form": form})


class StockAdjustmentCreateView(LoginRequiredMixin, View):
    """
    Records damage, spoilage, return, or audit count adjustments.
    """

    template_name = "inventory/adjustment_form.html"

    def get(self, request):
        item_id = request.GET.get("item")
        form = StockAdjustmentForm(farmer=request.user, item_id=item_id)
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = StockAdjustmentForm(request.POST, farmer=request.user)
        if form.is_valid():
            try:
                st = record_stock_transaction(
                    farmer=request.user,
                    item=form.cleaned_data["item"],
                    transaction_type=form.cleaned_data["transaction_type"],
                    quantity=form.cleaned_data["quantity"],
                    date_val=form.cleaned_data["date"],
                    batch_number=form.cleaned_data["batch_number"],
                    purpose=form.cleaned_data["purpose"],
                    notes=form.cleaned_data["notes"],
                    created_by=request.user,
                )
                sign = "+" if st.is_inward else "-"
                messages.success(
                    request,
                    f"Adjustment recorded: {sign}{st.quantity} {st.item.unit} ({st.get_transaction_type_display()}) on '{st.item.name}'."
                )
                return redirect("inventory:item_detail", pk=st.item.pk)
            except ValidationError as e:
                for field, errs in e.message_dict.items():
                    for err in errs:
                        form.add_error(field if field in form.fields else None, err)
            except Exception as e:
                messages.error(request, f"Error recording adjustment: {str(e)}")

        return render(request, self.template_name, {"form": form})


# ==============================================================================
# SUPPLIER MANAGEMENT VIEWS
# ==============================================================================


class SupplierListView(LoginRequiredMixin, ListView):
    """Directory of suppliers and input dealers."""

    model = Supplier
    template_name = "inventory/supplier_list.html"
    context_object_name = "suppliers"
    paginate_by = 20

    def get_queryset(self):
        qs = Supplier.objects.filter(
            Q(farmer=self.request.user) | Q(farmer__isnull=True)
        ).order_by("name")

        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(name__icontains=q)
                | Q(contact_person__icontains=q)
                | Q(phone__icontains=q)
                | Q(license_number__icontains=q)
            )

        cat = self.request.GET.get("category", "").strip()
        if cat:
            qs = qs.filter(category=cat)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Supplier.CATEGORY_CHOICES
        ctx["current_q"] = self.request.GET.get("q", "")
        ctx["current_cat"] = self.request.GET.get("category", "")
        return ctx


class SupplierDetailView(LoginRequiredMixin, DetailView):
    """Supplier profile, supplied products catalog, and purchase history."""

    model = Supplier
    template_name = "inventory/supplier_detail.html"
    context_object_name = "supplier"

    def get_queryset(self):
        return Supplier.objects.filter(
            Q(farmer=self.request.user) | Q(farmer__isnull=True)
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        supplier = self.object
        ctx["supplied_items"] = InventoryItem.objects.filter(
            farmer=self.request.user, preferred_supplier=supplier
        )
        ctx["recent_purchases"] = StockTransaction.objects.filter(
            farmer=self.request.user, supplier=supplier, transaction_type="purchase"
        ).order_by("-date")[:15]
        return ctx


class SupplierCreateView(LoginRequiredMixin, CreateView):
    model = Supplier
    form_class = SupplierForm
    template_name = "inventory/supplier_form.html"
    success_url = reverse_lazy("inventory:supplier_list")

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        messages.success(self.request, f"Supplier '{form.instance.name}' added successfully.")
        return super().form_valid(form)


class SupplierUpdateView(LoginRequiredMixin, UpdateView):
    model = Supplier
    form_class = SupplierForm
    template_name = "inventory/supplier_form.html"

    def get_queryset(self):
        return Supplier.objects.filter(farmer=self.request.user)

    def get_success_url(self):
        return reverse("inventory:supplier_detail", kwargs={"pk": self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, f"Supplier '{form.instance.name}' updated successfully.")
        return super().form_valid(form)


class SupplierDeleteView(LoginRequiredMixin, DeleteView):
    model = Supplier
    template_name = "inventory/supplier_confirm_delete.html"
    success_url = reverse_lazy("inventory:supplier_list")

    def get_queryset(self):
        return Supplier.objects.filter(farmer=self.request.user)

    def post(self, request, *args, **kwargs):
        supplier = self.get_object()
        if supplier.transactions.exists():
            messages.error(
                request,
                f"Cannot delete supplier '{supplier.name}' because purchase transactions are linked to it."
            )
            return redirect("inventory:supplier_detail", pk=supplier.pk)
        messages.success(request, f"Supplier '{supplier.name}' removed.")
        return super().post(request, *args, **kwargs)


# ==============================================================================
# ALERTS, EXPIRY & EXPORTS
# ==============================================================================


class LowStockAlertListView(LoginRequiredMixin, ListView):
    """Quick view of all inventory items that have breached minimum safety thresholds."""

    model = InventoryItem
    template_name = "inventory/low_stock_list.html"
    context_object_name = "low_stock_items"

    def get_queryset(self):
        farmer_items = InventoryItem.objects.filter(farmer=self.request.user).select_related(
            "preferred_supplier", "crop"
        )
        # Select items that have low or out-of-stock condition
        result = []
        for item in farmer_items:
            if item.is_low_stock or item.is_out_of_stock:
                result.append(item)
        return result

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["metrics"] = get_inventory_dashboard_metrics(self.request.user)
        return ctx


class ExpiryTrackingListView(LoginRequiredMixin, ListView):
    """
    Auditing dashboard for perishable seeds, agrochemicals, and batches
    that are expired or approaching expiry in the next 30/60 days.
    """

    model = StockTransaction
    template_name = "inventory/expiry_tracking.html"
    context_object_name = "batches"

    def get_queryset(self):
        days_ahead = int(self.request.GET.get("days", 60))
        cutoff = date.today() + timedelta(days=days_ahead)
        return StockTransaction.objects.filter(
            farmer=self.request.user,
            transaction_type="purchase",
            expiry_date__isnull=False,
            expiry_date__lte=cutoff,
        ).select_related("item", "supplier").order_by("expiry_date")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        today = date.today()
        ctx["today"] = today
        ctx["days_filter"] = self.request.GET.get("days", "60")
        ctx["metrics"] = get_inventory_dashboard_metrics(self.request.user)
        return ctx


class InventoryExportCSVView(LoginRequiredMixin, View):
    """Streams inventory items and valuations as a CSV file."""

    def get(self, request):
        items = InventoryItem.objects.filter(farmer=request.user).order_by("category", "name")
        csv_data = generate_inventory_csv_export(request.user, items)
        response = HttpResponse(csv_data, content_type="text/csv")
        filename = f"farm_inventory_{request.user.username}_{date.today().isoformat()}.csv"
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response
