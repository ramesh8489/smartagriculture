"""
Farm Business Management & Financial Calculation Services.

Calculates:
- Gross Revenue, Realized Cash Flow & Outstanding Receivables.
- Direct Production Costs (Seeds, Fertilizer, Pesticide, Labor, Irrigation).
- Operating Overheads (Transport, Machinery, Other).
- Gross Profit = Gross Revenue - Direct Production Costs.
- Net Profit = Gross Revenue - Total All Costs.
- Crop-wise performance breakdown.
- PDF Invoice & Financial Reports generation via ReportLab.
- Excel/CSV export generation.
"""

from decimal import Decimal
from typing import Dict, Any, List, Optional
from datetime import date
import io
import csv

from django.db.models import Sum, F, Q
from apps.sales.models import Sale, Buyer, Invoice
from apps.analytics.models import Expense
from apps.crops.models import Crop


def get_farm_financial_summary(
    farmer,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    crop_id: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Computes rigorous farm business financial metrics for a farmer.
    Handles empty records, zero-division, and filters by date range and crop.
    """
    sales_qs = Sale.objects.filter(farmer=farmer).select_related("crop", "buyer")
    expenses_qs = Expense.objects.filter(
        Q(farmer=farmer) | Q(crop_cycle__farmer=farmer)
    ).select_related("crop", "crop_cycle")

    if crop_id:
        sales_qs = sales_qs.filter(crop_id=crop_id)
        expenses_qs = expenses_qs.filter(
            Q(crop_id=crop_id) | Q(crop_cycle__crop_id=crop_id)
        )

    if start_date:
        sales_qs = sales_qs.filter(sale_date__gte=start_date)
        expenses_qs = expenses_qs.filter(date__gte=start_date)

    if end_date:
        sales_qs = sales_qs.filter(sale_date__lte=end_date)
        expenses_qs = expenses_qs.filter(date__lte=end_date)

    sales_list = list(sales_qs)
    expenses_list = list(expenses_qs)

    # 1. Revenue calculations
    total_gross_revenue = Decimal("0.00")
    total_amount_paid = Decimal("0.00")
    total_quantity_kg = Decimal("0.00")

    for s in sales_list:
        total_gross_revenue += s.total_amount
        total_amount_paid += s.amount_paid or Decimal("0.00")
        total_quantity_kg += s.quantity_kg or Decimal("0.00")

    total_receivables = max(Decimal("0.00"), total_gross_revenue - total_amount_paid)

    # 2. Expense breakdown by category
    direct_categories = Expense.DIRECT_COST_CATEGORIES
    cost_breakdown: Dict[str, Decimal] = {
        "seeds": Decimal("0.00"),
        "fertilizer": Decimal("0.00"),
        "pesticide": Decimal("0.00"),
        "labor": Decimal("0.00"),
        "irrigation": Decimal("0.00"),
        "transport": Decimal("0.00"),
        "equipment": Decimal("0.00"),
        "other": Decimal("0.00"),
    }

    direct_expenses = Decimal("0.00")
    operating_expenses = Decimal("0.00")

    for e in expenses_list:
        cat = e.category if e.category in cost_breakdown else "other"
        cost_breakdown[cat] += e.amount
        if cat in direct_categories:
            direct_expenses += e.amount
        else:
            operating_expenses += e.amount

    total_expenses = direct_expenses + operating_expenses

    # 3. Profitability calculations
    gross_profit = total_gross_revenue - direct_expenses
    gross_profit_margin_pct = (
        round(float((gross_profit / total_gross_revenue) * 100), 2)
        if total_gross_revenue > Decimal("0.00")
        else 0.0
    )

    net_profit = total_gross_revenue - total_expenses
    net_profit_margin_pct = (
        round(float((net_profit / total_gross_revenue) * 100), 2)
        if total_gross_revenue > Decimal("0.00")
        else 0.0
    )

    # 4. Crop-wise Performance Breakdown
    crop_stats: Dict[int, Dict[str, Any]] = {}

    for s in sales_list:
        cid = s.crop_id
        if cid not in crop_stats:
            crop_stats[cid] = {
                "crop": s.crop,
                "revenue": Decimal("0.00"),
                "quantity_kg": Decimal("0.00"),
                "direct_expenses": Decimal("0.00"),
                "operating_expenses": Decimal("0.00"),
                "total_expenses": Decimal("0.00"),
                "sales_count": 0,
            }
        crop_stats[cid]["revenue"] += s.total_amount
        crop_stats[cid]["quantity_kg"] += s.quantity_kg
        crop_stats[cid]["sales_count"] += 1

    for e in expenses_list:
        cid = e.crop_id or (e.crop_cycle.crop_id if e.crop_cycle else None)
        if cid:
            if cid not in crop_stats:
                crop_stats[cid] = {
                    "crop": e.crop or e.crop_cycle.crop,
                    "revenue": Decimal("0.00"),
                    "quantity_kg": Decimal("0.00"),
                    "direct_expenses": Decimal("0.00"),
                    "operating_expenses": Decimal("0.00"),
                    "total_expenses": Decimal("0.00"),
                    "sales_count": 0,
                }
            if e.category in direct_categories:
                crop_stats[cid]["direct_expenses"] += e.amount
            else:
                crop_stats[cid]["operating_expenses"] += e.amount
            crop_stats[cid]["total_expenses"] += e.amount

    crop_performance_list = []
    for cid, data in crop_stats.items():
        rev = data["revenue"]
        tot_exp = data["total_expenses"]
        dir_exp = data["direct_expenses"]
        gp = rev - dir_exp
        np = rev - tot_exp
        net_pct = round(float((np / rev) * 100), 1) if rev > Decimal("0.00") else 0.0
        avg_price = (
            round(rev / data["quantity_kg"], 2)
            if data["quantity_kg"] > Decimal("0.00")
            else Decimal("0.00")
        )

        crop_performance_list.append({
            "crop": data["crop"],
            "revenue": rev,
            "quantity_kg": data["quantity_kg"],
            "avg_price_per_kg": avg_price,
            "direct_expenses": dir_exp,
            "operating_expenses": data["operating_expenses"],
            "total_expenses": tot_exp,
            "gross_profit": gp,
            "net_profit": np,
            "net_margin_pct": net_pct,
            "sales_count": data["sales_count"],
        })

    crop_performance_list.sort(key=lambda x: x["revenue"], reverse=True)

    return {
        "sales_count": len(sales_list),
        "expenses_count": len(expenses_list),
        "total_gross_revenue": total_gross_revenue,
        "total_amount_paid": total_amount_paid,
        "total_receivables": total_receivables,
        "total_quantity_kg": total_quantity_kg,
        "direct_expenses": direct_expenses,
        "operating_expenses": operating_expenses,
        "total_expenses": total_expenses,
        "cost_breakdown": cost_breakdown,
        "gross_profit": gross_profit,
        "gross_profit_margin_pct": gross_profit_margin_pct,
        "net_profit": net_profit,
        "net_profit_margin_pct": net_profit_margin_pct,
        "crop_performance": crop_performance_list,
        "sales": sales_list,
        "expenses": expenses_list,
    }


def generate_invoice_pdf(invoice: Invoice) -> bytes:
    """
    Renders an elegant, professional A4 PDF invoice using ReportLab.
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    sale = invoice.sale
    farmer = sale.farmer
    buyer = sale.buyer

    # Top Brand / Header
    p.setFillColor(colors.HexColor("#198754"))
    p.rect(0, 780, 595, 62, fill=True, stroke=False)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 20)
    p.drawString(40, 805, "AGRICULTURAL HARVEST INVOICE")

    # Invoice Metadata
    p.setFillColor(colors.HexColor("#212529"))
    p.setFont("Helvetica-Bold", 11)
    p.drawRightString(555, 750, f"Invoice #: {invoice.invoice_number}")
    p.setFont("Helvetica", 10)
    p.drawRightString(555, 735, f"Date: {sale.sale_date.strftime('%d %B %Y')}")
    p.drawRightString(555, 720, f"Payment Status: {sale.get_payment_status_display().upper()}")

    # Farmer / Seller Details
    p.setFont("Helvetica-Bold", 12)
    p.drawString(40, 750, "SELLER / PRODUCER")
    p.setFont("Helvetica", 10)
    farmer_name = farmer.get_full_name() or farmer.username
    p.drawString(40, 735, farmer_name)
    if farmer.phone_number:
        p.drawString(40, 720, f"Phone: {farmer.phone_number}")
    if getattr(farmer, "district", "") or getattr(farmer, "state", ""):
        p.drawString(40, 705, f"Region: {farmer.district}, {farmer.state}")

    # Buyer / Customer Details
    p.setFont("Helvetica-Bold", 12)
    p.drawString(40, 675, "BUYER / CUSTOMER")
    p.setFont("Helvetica", 10)
    p.drawString(40, 660, buyer.name)
    if buyer.company_name:
        p.drawString(40, 645, f"Firm: {buyer.company_name}")
    if buyer.gst_number:
        p.drawString(40, 630, f"GSTIN: {buyer.gst_number}")
    if buyer.phone_number:
        p.drawString(40, 615, f"Phone: {buyer.phone_number}")
    if buyer.address:
        p.drawString(40, 600, f"Address: {buyer.address[:60]}")

    # Table Header
    y = 560
    p.setFillColor(colors.HexColor("#f8f9fa"))
    p.rect(40, y, 515, 24, fill=True, stroke=False)
    p.setFillColor(colors.HexColor("#212529"))
    p.setFont("Helvetica-Bold", 10)
    p.drawString(50, y + 7, "Commodity / Crop")
    p.drawString(230, y + 7, "Quantity")
    p.drawRightString(400, y + 7, "Price / Unit")
    p.drawRightString(545, y + 7, "Subtotal (INR)")

    # Table Row
    y -= 30
    p.setFont("Helvetica", 10)
    p.drawString(50, y, f"{sale.crop.name} ({sale.crop.get_category_display()})")
    p.drawString(230, y, f"{sale.quantity_kg:,.2f} kg ({sale.quantity_quintals:,.2f} qtl)")
    p.drawRightString(400, y, f"₹{sale.price_per_kg:,.2f} / kg")
    p.drawRightString(545, y, f"₹{sale.subtotal:,.2f}")

    # Divider line
    y -= 15
    p.setStrokeColor(colors.HexColor("#dee2e6"))
    p.line(40, y, 555, y)

    # Totals Section
    y -= 25
    p.setFont("Helvetica", 10)
    p.drawRightString(420, y, "Subtotal:")
    p.drawRightString(545, y, f"₹{sale.subtotal:,.2f}")

    if sale.discount_amount > Decimal("0.00"):
        y -= 18
        p.drawRightString(420, y, "Discount:")
        p.drawRightString(545, y, f"-₹{sale.discount_amount:,.2f}")

    y -= 22
    p.setFont("Helvetica-Bold", 12)
    p.drawRightString(420, y, "Total Amount Due:")
    p.drawRightString(545, y, f"₹{sale.total_amount:,.2f}")

    y -= 20
    p.setFont("Helvetica", 10)
    p.drawRightString(420, y, "Amount Paid:")
    p.drawRightString(545, y, f"₹{sale.amount_paid:,.2f}")

    y -= 18
    p.setFont("Helvetica-Bold", 10)
    p.setFillColor(colors.HexColor("#dc3545") if sale.balance_due > 0 else colors.HexColor("#198754"))
    p.drawRightString(420, y, "Balance Due:")
    p.drawRightString(545, y, f"₹{sale.balance_due:,.2f}")

    # Notes & Signature footer
    y -= 60
    if sale.notes:
        p.setFillColor(colors.HexColor("#6c757d"))
        p.setFont("Helvetica-Oblique", 9)
        p.drawString(40, y, f"Notes: {sale.notes}")

    # Signature lines
    y = 120
    p.setStrokeColor(colors.HexColor("#adb5bd"))
    p.line(40, y, 200, y)
    p.line(395, y, 555, y)
    p.setFillColor(colors.HexColor("#495057"))
    p.setFont("Helvetica", 9)
    p.drawString(40, y - 14, "Buyer's Acknowledgment")
    p.drawRightString(555, y - 14, "Authorized Farm Signatory")

    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer.getvalue()


def generate_financial_pdf_report(farmer, summary: Dict[str, Any]) -> bytes:
    """
    Renders an official Farm Profit & Loss Statement PDF.
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)

    # Header
    p.setFillColor(colors.HexColor("#198754"))
    p.rect(0, 780, 595, 62, fill=True, stroke=False)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 18)
    p.drawString(40, 805, "FARM BUSINESS FINANCIAL REPORT (P&L)")

    # Metadata
    p.setFillColor(colors.HexColor("#212529"))
    p.setFont("Helvetica", 10)
    p.drawString(40, 755, f"Farmer: {farmer.get_full_name() or farmer.username}")
    p.drawRightString(555, 755, f"Generated: {date.today().strftime('%d %B %Y')}")

    # Revenue Section
    y = 720
    p.setFont("Helvetica-Bold", 12)
    p.drawString(40, y, "1. REVENUE (GROSS SALES)")
    y -= 18
    p.setFont("Helvetica", 10)
    p.drawString(60, y, f"Gross Sales Revenue ({summary['sales_count']} transactions):")
    p.drawRightString(555, y, f"₹{summary['total_gross_revenue']:,.2f}")
    y -= 15
    p.drawString(60, y, "Cash Collected:")
    p.drawRightString(555, y, f"₹{summary['total_amount_paid']:,.2f}")
    y -= 15
    p.drawString(60, y, "Outstanding Receivables:")
    p.drawRightString(555, y, f"₹{summary['total_receivables']:,.2f}")

    # Direct Costs Section
    y -= 30
    p.setFont("Helvetica-Bold", 12)
    p.drawString(40, y, "2. DIRECT PRODUCTION EXPENSES (COGS)")
    for cat in ["seeds", "fertilizer", "pesticide", "labor", "irrigation"]:
        y -= 15
        p.setFont("Helvetica", 10)
        p.drawString(60, y, f"{cat.capitalize()}:")
        p.drawRightString(555, y, f"₹{summary['cost_breakdown'].get(cat, Decimal('0.00')):,.2f}")

    y -= 18
    p.setFont("Helvetica-Bold", 10)
    p.drawString(60, y, "Total Direct Production Expenses:")
    p.drawRightString(555, y, f"₹{summary['direct_expenses']:,.2f}")

    # Gross Profit
    y -= 25
    p.setFillColor(colors.HexColor("#e8f5e9"))
    p.rect(40, y - 5, 515, 22, fill=True, stroke=False)
    p.setFillColor(colors.HexColor("#1b5e20"))
    p.setFont("Helvetica-Bold", 11)
    p.drawString(50, y, "GROSS PROFIT:")
    p.drawRightString(545, y, f"₹{summary['gross_profit']:,.2f}  ({summary['gross_profit_margin_pct']}%)")

    # Operating Overheads
    y -= 35
    p.setFillColor(colors.HexColor("#212529"))
    p.setFont("Helvetica-Bold", 12)
    p.drawString(40, y, "3. OPERATING OVERHEADS")
    for cat in ["transport", "equipment", "other"]:
        y -= 15
        p.setFont("Helvetica", 10)
        p.drawString(60, y, f"{cat.capitalize()}:")
        p.drawRightString(555, y, f"₹{summary['cost_breakdown'].get(cat, Decimal('0.00')):,.2f}")

    y -= 18
    p.setFont("Helvetica-Bold", 10)
    p.drawString(60, y, "Total Operating Overheads:")
    p.drawRightString(555, y, f"₹{summary['operating_expenses']:,.2f}")

    # Net Profit
    y -= 25
    net_col = colors.HexColor("#1b5e20") if summary["net_profit"] >= 0 else colors.HexColor("#b71c1c")
    p.setFillColor(colors.HexColor("#f1f8e9") if summary["net_profit"] >= 0 else colors.HexColor("#ffebee"))
    p.rect(40, y - 5, 515, 24, fill=True, stroke=False)
    p.setFillColor(net_col)
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, y, "NET PROFIT / (LOSS):")
    p.drawRightString(545, y, f"₹{summary['net_profit']:,.2f}  ({summary['net_profit_margin_pct']}%)")

    # Crop Breakdown Table
    y -= 40
    p.setFillColor(colors.HexColor("#212529"))
    p.setFont("Helvetica-Bold", 12)
    p.drawString(40, y, "4. CROP-WISE PROFITABILITY BREAKDOWN")

    y -= 20
    p.setFillColor(colors.HexColor("#f8f9fa"))
    p.rect(40, y, 515, 18, fill=True, stroke=False)
    p.setFillColor(colors.HexColor("#212529"))
    p.setFont("Helvetica-Bold", 9)
    p.drawString(50, y + 5, "Crop")
    p.drawRightString(200, y + 5, "Revenue")
    p.drawRightString(320, y + 5, "Expenses")
    p.drawRightString(440, y + 5, "Net Profit")
    p.drawRightString(545, y + 5, "Margin %")

    for cp in summary["crop_performance"][:8]:
        y -= 16
        p.setFont("Helvetica", 9)
        p.drawString(50, y, cp["crop"].name)
        p.drawRightString(200, y, f"₹{cp['revenue']:,.2f}")
        p.drawRightString(320, y, f"₹{cp['total_expenses']:,.2f}")
        p.drawRightString(440, y, f"₹{cp['net_profit']:,.2f}")
        p.drawRightString(545, y, f"{cp['net_margin_pct']}%")

    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer.getvalue()


def generate_financial_excel_csv(farmer, summary: Dict[str, Any]) -> str:
    """
    Exports a clean CSV/Excel-compatible farm business report.
    """
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["FARM BUSINESS FINANCIAL REPORT"])
    writer.writerow(["Farmer", farmer.get_full_name() or farmer.username])
    writer.writerow(["Generated Date", date.today().strftime("%Y-%m-%d")])
    writer.writerow([])

    # Financial Summary
    writer.writerow(["=== FINANCIAL OVERVIEW ==="])
    writer.writerow(["Metric", "Amount (INR)"])
    writer.writerow(["Total Gross Revenue", f"{summary['total_gross_revenue']:.2f}"])
    writer.writerow(["Collected Revenue", f"{summary['total_amount_paid']:.2f}"])
    writer.writerow(["Outstanding Receivables", f"{summary['total_receivables']:.2f}"])
    writer.writerow(["Direct Production Expenses", f"{summary['direct_expenses']:.2f}"])
    writer.writerow(["Gross Profit", f"{summary['gross_profit']:.2f}"])
    writer.writerow(["Gross Profit Margin (%)", f"{summary['gross_profit_margin_pct']:.2f}%"])
    writer.writerow(["Operating Overheads", f"{summary['operating_expenses']:.2f}"])
    writer.writerow(["Total Expenses", f"{summary['total_expenses']:.2f}"])
    writer.writerow(["Net Profit", f"{summary['net_profit']:.2f}"])
    writer.writerow(["Net Profit Margin (%)", f"{summary['net_profit_margin_pct']:.2f}%"])
    writer.writerow([])

    # Crop Performance
    writer.writerow(["=== CROP-WISE PERFORMANCE ==="])
    writer.writerow(["Crop", "Sales Count", "Quantity (kg)", "Revenue (INR)", "Expenses (INR)", "Net Profit (INR)", "Margin (%)"])
    for cp in summary["crop_performance"]:
        writer.writerow([
            cp["crop"].name,
            cp["sales_count"],
            f"{cp['quantity_kg']:.2f}",
            f"{cp['revenue']:.2f}",
            f"{cp['total_expenses']:.2f}",
            f"{cp['net_profit']:.2f}",
            f"{cp['net_margin_pct']:.1f}%",
        ])
    writer.writerow([])

    # Sales Transactions Ledger
    writer.writerow(["=== SALES TRANSACTIONS ==="])
    writer.writerow(["Date", "Crop", "Buyer", "Quantity (kg)", "Price/kg (INR)", "Discount (INR)", "Total (INR)", "Paid (INR)", "Balance (INR)", "Status"])
    for s in summary["sales"]:
        writer.writerow([
            s.sale_date.strftime("%Y-%m-%d"),
            s.crop.name,
            s.buyer.name,
            f"{s.quantity_kg:.2f}",
            f"{s.price_per_kg:.2f}",
            f"{s.discount_amount:.2f}",
            f"{s.total_amount:.2f}",
            f"{s.amount_paid:.2f}",
            f"{s.balance_due:.2f}",
            s.get_payment_status_display(),
        ])
    writer.writerow([])

    # Expenses Ledger
    writer.writerow(["=== EXPENSES RECORD ==="])
    writer.writerow(["Date", "Category", "Crop", "Amount (INR)", "Type", "Notes"])
    for e in summary["expenses"]:
        writer.writerow([
            e.date.strftime("%Y-%m-%d"),
            e.get_category_display(),
            e.crop.name if e.crop else "General Farm",
            f"{e.amount:.2f}",
            "Direct" if e.is_direct_cost else "Operating",
            e.notes,
        ])

    return output.getvalue()
