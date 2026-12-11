from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView

from apps.alerts.models import notify
from apps.farmers.models import log_activity
from apps.farmers.permissions import get_client_ip
from .forms import HarvestListingForm, BuyerOrderForm
from .models import HarvestListing, BuyerOrder


class MarketplaceHomeView(LoginRequiredMixin, ListView):
    model = HarvestListing
    template_name = "marketplace/listing_list.html"
    context_object_name = "listings"

    def get_queryset(self):
        qs = HarvestListing.objects.filter(status="open", available_quantity_kg__gt=0).select_related("crop", "farmer", "farm")
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(crop__name__icontains=q) | Q(location__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ctx.update({
            "my_listings": HarvestListing.objects.filter(farmer=user).select_related("crop")[:15],
            "incoming_orders": BuyerOrder.objects.filter(listing__farmer=user).select_related("listing", "listing__crop")[:15],
            "placed_orders": BuyerOrder.objects.filter(buyer_user=user).select_related("listing", "listing__crop")[:15],
            "status_choices": BuyerOrder.STATUS_CHOICES,
            "current_q": self.request.GET.get("q", ""),
        })
        return ctx


class HarvestListingCreateView(LoginRequiredMixin, CreateView):
    model = HarvestListing
    form_class = HarvestListingForm
    template_name = "marketplace/listing_form.html"
    success_url = reverse_lazy("marketplace:list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.farmer = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "HarvestListing", self.object.pk, self.object.title, ip_address=get_client_ip(self.request))
        messages.success(self.request, f"Harvest batch '{self.object.title}' published to Marketplace.")
        return resp


class PlaceOrderView(LoginRequiredMixin, CreateView):
    model = BuyerOrder
    form_class = BuyerOrderForm
    template_name = "marketplace/order_form.html"
    success_url = reverse_lazy("marketplace:list")

    def dispatch(self, request, *args, **kwargs):
        self.listing = get_object_or_404(HarvestListing, pk=kwargs["pk"], status="open")
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["listing"] = self.listing
        return kwargs

    def get_initial(self):
        user = self.request.user
        return {
            "buyer_name": user.get_full_name() or user.username,
            "buyer_phone": user.phone_number or "",
            "offered_price_per_kg": self.listing.price_per_kg,
        }

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["listing"] = self.listing
        return ctx

    def form_valid(self, form):
        form.instance.listing = self.listing
        form.instance.buyer_user = self.request.user
        resp = super().form_valid(form)
        log_activity(self.request.user, "CREATE", "BuyerOrder", self.object.pk, self.listing.title, ip_address=get_client_ip(self.request))
        notify(
            farmer=self.listing.farmer,
            notification_type="market",
            title=f"New Buyer Order for {self.listing.crop.name}",
            message=f"{self.object.buyer_name} requested {self.object.quantity_kg} kg @ ₹{self.object.offered_price_per_kg}/kg.",
            severity="info",
        )
        messages.success(self.request, "Order inquiry sent to the farmer!")
        return resp


class OrderStatusUpdateView(LoginRequiredMixin, View):
    @transaction.atomic
    def post(self, request, pk):
        order = get_object_or_404(BuyerOrder.objects.select_related("listing", "listing__farmer"), pk=pk)
        user = request.user
        if order.listing.farmer_id != user.pk and not getattr(user, "is_admin_user", False):
            raise PermissionDenied("Only the seller or an administrator can update this order.")

        new_status = request.POST.get("status", "").strip()
        valid_statuses = {c[0] for c in BuyerOrder.STATUS_CHOICES}
        if new_status not in valid_statuses:
            messages.error(request, "Invalid order status.")
            return redirect("marketplace:list")

        old_status = order.status
        if old_status == "pending" and new_status == "accepted":
            listing = HarvestListing.objects.select_for_update().get(pk=order.listing_id)
            if order.quantity_kg > listing.available_quantity_kg:
                messages.error(request, "Insufficient stock remaining on listing to accept this order.")
                return redirect("marketplace:list")
            listing.available_quantity_kg -= order.quantity_kg
            if listing.available_quantity_kg <= 0:
                listing.available_quantity_kg = 0
                listing.status = "sold_out"
            listing.save(update_fields=["available_quantity_kg", "status"])

        order.status = new_status
        order.save(update_fields=["status"])
        log_activity(user, "UPDATE", "BuyerOrder", order.pk, order.listing.title, details=f"{old_status} -> {new_status}", ip_address=get_client_ip(request))
        if order.buyer_user:
            notify(
                farmer=order.buyer_user,
                notification_type="market",
                title=f"Order #{order.pk} Update: {order.get_status_display()}",
                message=f"Your order for {order.listing.title} is now '{order.get_status_display()}'.",
                severity="info",
            )
        messages.success(request, f"Order #{order.pk} marked as {order.get_status_display()}.")
        return redirect("marketplace:list")
