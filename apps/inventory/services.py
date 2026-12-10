import csv
import io
from datetime import date, timedelta
from decimal import Decimal
from django.db import transaction
from django.core.exceptions import ValidationError
from django.db.models import Sum, Q

from apps.analytics.models import Expense
from apps.alerts.models import notify
from .models import InventoryItem, StockTransaction, Supplier


CATEGORY_TO_EXPENSE_MAP = {
    "seeds": "seeds",
    "fertilizer": "fertilizer",
    "pesticide": "pesticide",
    "supplies": "equipment",
    "feed": "other",
    "other": "other",
}


def record_stock_transaction(
    farmer,
    item,
    transaction_type,
    quantity,
    unit_price=None,
    date_val=None,
    batch_number="",
    expiry_date=None,
    supplier=None,
    invoice_number="",
    crop_cycle=None,
    crop=None,
    farm=None,
    purpose="",
    notes="",
    auto_record_expense=True,
    created_by=None,
):
    """
    Executes a stock movement with database transaction atomicity and row locking.
    Prevents negative stock, calculates totals, integrates with analytics expenses,
    and triggers automated low-stock and expiry notifications.
    """
    if quantity is None or quantity <= Decimal("0.00"):
        raise ValidationError({"quantity": "Quantity must be strictly greater than 0."})

    date_val = date_val or date.today()
    unit_price = unit_price if unit_price is not None else item.unit_cost_estimate
    total_cost = (quantity * unit_price).quantize(Decimal("0.01"))

    with transaction.atomic():
        # Acquire database row lock on the inventory item to prevent concurrent race conditions
        locked_item = InventoryItem.objects.select_for_update().get(id=item.id, farmer=farmer)

        is_outward = transaction_type in StockTransaction.OUTWARD_TYPES

        if is_outward:
            current_available = locked_item.calculate_stock()
            if quantity > current_available:
                raise ValidationError({
                    "quantity": (
                        f"Cannot issue {quantity} {locked_item.unit} of '{locked_item.name}'. "
                        f"Only {current_available} {locked_item.unit} available in inventory."
                    )
                })

        # Inherit farm and crop if crop_cycle is specified
        if crop_cycle:
            farm = farm or crop_cycle.farm
            crop = crop or crop_cycle.crop
        elif crop:
            crop = crop
        else:
            crop = locked_item.crop

        st = StockTransaction(
            farmer=farmer,
            item=locked_item,
            transaction_type=transaction_type,
            quantity=quantity,
            unit_price=unit_price,
            total_cost=total_cost,
            date=date_val,
            batch_number=batch_number.strip(),
            expiry_date=expiry_date,
            supplier=supplier,
            invoice_number=invoice_number.strip(),
            crop_cycle=crop_cycle,
            crop=crop,
            farm=farm,
            purpose=purpose.strip(),
            notes=notes.strip(),
            auto_record_expense=auto_record_expense,
            created_by=created_by or farmer,
        )

        # Mirror purchase to Analytics Expense module if enabled
        if transaction_type == "purchase" and auto_record_expense and total_cost > Decimal("0.00"):
            expense_cat = CATEGORY_TO_EXPENSE_MAP.get(locked_item.category, "other")
            invoice_tag = f" [Inv: {invoice_number}]" if invoice_number else ""
            vendor_tag = f" from {supplier.name}" if supplier else ""
            exp_notes = (
                f"Auto-recorded from Inventory Purchase: {locked_item.name} "
                f"({quantity} {locked_item.unit} @ ₹{unit_price}){vendor_tag}{invoice_tag}"
            )
            if notes:
                exp_notes += f" — {notes}"

            expense_record = Expense.objects.create(
                farmer=farmer,
                crop=crop,
                crop_cycle=crop_cycle,
                category=expense_cat,
                amount=total_cost,
                date=date_val,
                notes=exp_notes[:255],
            )
            st.expense = expense_record

        st.save()

        # Update item unit cost estimate with latest purchase price if purchase
        if transaction_type == "purchase" and unit_price > Decimal("0.00"):
            locked_item.unit_cost_estimate = unit_price
            locked_item.save(update_fields=["unit_cost_estimate", "updated_at"])

        # Check stock thresholds and trigger alerts
        new_stock = locked_item.calculate_stock()

        if locked_item.minimum_threshold > Decimal("0.00") and new_stock <= locked_item.minimum_threshold:
            severity = "critical" if new_stock == Decimal("0.00") else "warning"
            status_text = "exhausted (0 remaining)" if new_stock == Decimal("0.00") else f"low ({new_stock} {locked_item.unit} remaining)"
            notify(
                farmer=farmer,
                notification_type="inventory",
                title=f"Stock Alert: {locked_item.name}",
                message=(
                    f"Inventory for {locked_item.name} is {status_text}. "
                    f"Minimum safety threshold is {locked_item.minimum_threshold} {locked_item.unit}. "
                    f"Recommended reorder quantity: {locked_item.reorder_quantity or 10} {locked_item.unit}."
                ),
                severity=severity,
            )

        # Check expiry on incoming batch
        if expiry_date:
            today = date.today()
            if expiry_date < today:
                notify(
                    farmer=farmer,
                    notification_type="inventory",
                    title=f"Expired Item Received: {locked_item.name}",
                    message=f"Batch {batch_number or 'N/A'} for {locked_item.name} expired on {expiry_date}.",
                    severity="critical",
                )
            elif expiry_date <= today + timedelta(days=30):
                notify(
                    farmer=farmer,
                    notification_type="inventory",
                    title=f"Near Expiry: {locked_item.name}",
                    message=f"Batch {batch_number or 'N/A'} for {locked_item.name} will expire on {expiry_date}.",
                    severity="warning",
                )

        return st


def get_inventory_dashboard_metrics(farmer):
    """
    Computes comprehensive inventory metrics for the farmer's operations.
    """
    items = InventoryItem.objects.filter(farmer=farmer)
    total_items_count = items.count()

    total_valuation = Decimal("0.00")
    low_stock_count = 0
    out_of_stock_count = 0
    adequate_count = 0

    category_counts = {}
    for cat_code, cat_label in InventoryItem.CATEGORY_CHOICES:
        category_counts[cat_code] = 0

    for item in items:
        stock = item.current_stock
        val = stock * item.unit_cost_estimate
        total_valuation += val

        category_counts[item.category] = category_counts.get(item.category, 0) + 1

        if stock <= Decimal("0.00"):
            out_of_stock_count += 1
        elif item.minimum_threshold > Decimal("0.00") and stock <= item.minimum_threshold:
            low_stock_count += 1
        else:
            adequate_count += 1

    # Active batches & expiry tracking
    today = date.today()
    exp_30_days = today + timedelta(days=30)

    expiring_soon_count = StockTransaction.objects.filter(
        farmer=farmer,
        transaction_type="purchase",
        expiry_date__gte=today,
        expiry_date__lte=exp_30_days,
    ).values("item", "batch_number").distinct().count()

    expired_count = StockTransaction.objects.filter(
        farmer=farmer,
        transaction_type="purchase",
        expiry_date__lt=today,
    ).values("item", "batch_number").distinct().count()

    # Recent 30-day movement summary
    last_30_days = today - timedelta(days=30)
    purchases_30d = StockTransaction.objects.filter(
        farmer=farmer,
        transaction_type="purchase",
        date__gte=last_30_days,
    ).aggregate(
        total_spent=Sum("total_cost"),
        count=Sum("quantity")
    )
    issues_30d = StockTransaction.objects.filter(
        farmer=farmer,
        transaction_type="issue",
        date__gte=last_30_days,
    ).aggregate(
        total_cost=Sum("total_cost"),
        count=Sum("quantity")
    )

    suppliers_count = Supplier.objects.filter(Q(farmer=farmer) | Q(farmer__isnull=True), is_active=True).count()

    return {
        "total_items_count": total_items_count,
        "total_valuation": total_valuation.quantize(Decimal("0.01")),
        "low_stock_count": low_stock_count,
        "out_of_stock_count": out_of_stock_count,
        "adequate_count": adequate_count,
        "expiring_soon_count": expiring_soon_count,
        "expired_count": expired_count,
        "suppliers_count": suppliers_count,
        "category_counts": category_counts,
        "purchases_spend_30d": purchases_30d["total_spent"] or Decimal("0.00"),
        "issues_cost_30d": issues_30d["total_cost"] or Decimal("0.00"),
    }


def generate_inventory_csv_export(farmer, items_qs):
    """
    Generates a CSV export buffer of the farmer's inventory stock status.
    """
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Item Name",
        "Category",
        "SKU / Code",
        "Current Stock",
        "Unit",
        "Min Safety Threshold",
        "Reorder Quantity",
        "Stock Status",
        "Est Unit Cost (INR)",
        "Total Valuation (INR)",
        "Storage Location",
        "Preferred Supplier",
        "Dedicated Crop",
    ])

    for item in items_qs:
        stock = item.current_stock
        writer.writerow([
            item.name,
            item.get_category_display(),
            item.sku or "N/A",
            f"{stock:.2f}",
            item.get_unit_display(),
            f"{item.minimum_threshold:.2f}",
            f"{item.reorder_quantity:.2f}",
            item.stock_status.replace("_", " ").title(),
            f"{item.unit_cost_estimate:.2f}",
            f"{item.stock_valuation:.2f}",
            item.storage_location or "N/A",
            item.preferred_supplier.name if item.preferred_supplier else "N/A",
            item.crop.name if item.crop else "General / All Crops",
        ])

    return output.getvalue().encode("utf-8")
