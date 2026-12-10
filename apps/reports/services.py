import csv
import io
from datetime import date
from decimal import Decimal
from django.db.models import Sum, Count, Q

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
)

from apps.farmers.models import Farmer, Farm, AuditLog
from apps.crops.models import CropCycle
from apps.sales.models import Sale
from apps.inventory.models import InventoryItem
from apps.disease.models import DiseaseScan


def generate_farm_operations_pdf(farmer):
    """
    Generates a formal, comprehensive Farm Operations Master PDF Report.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#1b5e20"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#555555"),
        spaceAfter=12,
    )
    section_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#2e7d32"),
        spaceBefore=14,
        spaceAfter=6,
    )
    cell_style = ParagraphStyle("Cell", parent=styles["Normal"], fontSize=8, leading=10)
    header_cell_style = ParagraphStyle(
        "HeaderCell", parent=styles["Normal"], fontSize=8, leading=10, fontName="Helvetica-Bold", textColor=colors.white
    )

    story = []

    # Title Banner
    story.append(Paragraph("SMART AGRICULTURE MANAGEMENT SYSTEM", title_style))
    story.append(Paragraph("Comprehensive Farm Operations & Production Master Report", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#2e7d32"), spaceAfter=10))

    # Farmer Profile Block
    farms_count = farmer.farms.count()
    total_area = sum(f.area_in_acres for f in farmer.farms.all()) or Decimal("0.00")
    profile_data = [
        [
            Paragraph("<b>Farmer Name:</b> " + (farmer.get_full_name() or farmer.username), cell_style),
            Paragraph("<b>Report Date:</b> " + date.today().strftime("%d %B %Y"), cell_style),
        ],
        [
            Paragraph(f"<b>District & State:</b> {farmer.district or 'N/A'}, {farmer.state or 'N/A'}", cell_style),
            Paragraph(f"<b>Contact:</b> {farmer.phone_number or farmer.email or 'N/A'}", cell_style),
        ],
        [
            Paragraph(f"<b>Total Registered Land:</b> {total_area} Acres across {farms_count} Farm(s)", cell_style),
            Paragraph(f"<b>User Role:</b> {farmer.role_label}", cell_style),
        ],
    ]
    profile_table = Table(profile_data, colWidths=[270, 250])
    profile_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f1f8e9")),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#c8e6c9")),
    ]))
    story.append(profile_table)
    story.append(Spacer(1, 10))

    # 1. Land Holdings
    story.append(Paragraph("1. Land Holdings & Farm Infrastructure", section_heading))
    farms = Farm.objects.filter(farmer=farmer).order_by("name")
    if farms.exists():
        farm_table_data = [[
            Paragraph("Farm Name", header_cell_style),
            Paragraph("Area (Acres)", header_cell_style),
            Paragraph("Soil Type", header_cell_style),
            Paragraph("Irrigated", header_cell_style),
            Paragraph("Village / Location", header_cell_style),
        ]]
        for f in farms:
            farm_table_data.append([
                Paragraph(f.name, cell_style),
                Paragraph(str(f.area_in_acres), cell_style),
                Paragraph(f.get_soil_type_display(), cell_style),
                Paragraph("Yes" if f.is_irrigated else "No", cell_style),
                Paragraph(f.village or f.district or "-", cell_style),
            ])
        ft = Table(farm_table_data, colWidths=[130, 80, 100, 70, 140])
        ft.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2e7d32")),
            ("PADDING", (0, 0), (-1, -1), 4),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e0e0e0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fafafa")]),
        ]))
        story.append(ft)
    else:
        story.append(Paragraph("<i>No farms registered currently.</i>", cell_style))

    # 2. Crop Production & Active Cycles
    story.append(Paragraph("2. Crop Cultivation Cycles & Yield Track", section_heading))
    cycles = CropCycle.objects.filter(farmer=farmer).select_related("crop", "farm").order_by("-planned_sowing_date")[:15]
    if cycles.exists():
        cycle_table_data = [[
            Paragraph("Crop", header_cell_style),
            Paragraph("Farm", header_cell_style),
            Paragraph("Planted", header_cell_style),
            Paragraph("Sown Date", header_cell_style),
            Paragraph("Harvest Date", header_cell_style),
            Paragraph("Status", header_cell_style),
            Paragraph("Yield (kg)", header_cell_style),
        ]]
        for c in cycles:
            cycle_table_data.append([
                Paragraph(c.crop.name, cell_style),
                Paragraph(c.farm.name, cell_style),
                Paragraph(f"{c.area_planted_acres} ac", cell_style),
                Paragraph(str(c.effective_sowing_date), cell_style),
                Paragraph(str(c.actual_harvest_date or c.expected_harvest_date or "-"), cell_style),
                Paragraph(c.get_status_display(), cell_style),
                Paragraph(str(c.yield_quantity_kg or "-"), cell_style),
            ])
        ct = Table(cycle_table_data, colWidths=[100, 90, 60, 70, 70, 60, 70])
        ct.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2e7d32")),
            ("PADDING", (0, 0), (-1, -1), 4),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e0e0e0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fafafa")]),
        ]))
        story.append(ct)
    else:
        story.append(Paragraph("<i>No crop cycles recorded.</i>", cell_style))

    # 3. Inventory Stock Valuation Summary
    story.append(Paragraph("3. Inputs & Supplies Inventory Status", section_heading))
    items = InventoryItem.objects.filter(farmer=farmer).order_by("category", "name")[:12]
    if items.exists():
        inv_data = [[
            Paragraph("Item Name", header_cell_style),
            Paragraph("Category", header_cell_style),
            Paragraph("Available Stock", header_cell_style),
            Paragraph("Min Safety Level", header_cell_style),
            Paragraph("Status", header_cell_style),
            Paragraph("Valuation (₹)", header_cell_style),
        ]]
        total_inv_val = Decimal("0.00")
        for itm in items:
            stock = itm.current_stock
            val = itm.stock_valuation
            total_inv_val += val
            inv_data.append([
                Paragraph(itm.name, cell_style),
                Paragraph(itm.get_category_display(), cell_style),
                Paragraph(f"{stock} {itm.unit}", cell_style),
                Paragraph(f"{itm.minimum_threshold} {itm.unit}", cell_style),
                Paragraph(itm.stock_status.replace("_", " ").title(), cell_style),
                Paragraph(f"₹{val:,.2f}", cell_style),
            ])
        it = Table(inv_data, colWidths=[120, 100, 80, 80, 70, 70])
        it.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2e7d32")),
            ("PADDING", (0, 0), (-1, -1), 4),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e0e0e0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fafafa")]),
        ]))
        story.append(it)
    else:
        story.append(Paragraph("<i>No inventory items logged.</i>", cell_style))

    # 4. Harvest Sales Summary
    story.append(Paragraph("4. Harvest Sales & Revenue Realization", section_heading))
    sales = Sale.objects.filter(farmer=farmer).select_related("crop", "buyer").order_by("-sale_date")[:10]
    if sales.exists():
        total_sales_rev = sum(s.total_amount for s in sales) or Decimal("0.00")
        total_paid_rev = sum(s.amount_paid for s in sales) or Decimal("0.00")
        total_balance = sum(s.balance_due for s in sales) or Decimal("0.00")
        sales_data = [[
            Paragraph("Date", header_cell_style),
            Paragraph("Crop", header_cell_style),
            Paragraph("Buyer / Trader", header_cell_style),
            Paragraph("Quantity", header_cell_style),
            Paragraph("Rate / Unit", header_cell_style),
            Paragraph("Total (₹)", header_cell_style),
            Paragraph("Payment Status", header_cell_style),
        ]]
        for s in sales:
            sales_data.append([
                Paragraph(str(s.sale_date), cell_style),
                Paragraph(s.crop.name, cell_style),
                Paragraph(s.buyer.name, cell_style),
                Paragraph(f"{s.quantity_kg} kg", cell_style),
                Paragraph(f"₹{s.price_per_kg}", cell_style),
                Paragraph(f"₹{s.total_amount:,.2f}", cell_style),
                Paragraph(s.get_payment_status_display(), cell_style),
            ])
        st = Table(sales_data, colWidths=[70, 80, 100, 60, 60, 70, 80])
        st.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2e7d32")),
            ("PADDING", (0, 0), (-1, -1), 4),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e0e0e0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fafafa")]),
        ]))
        story.append(st)
        story.append(Spacer(1, 4))
        story.append(Paragraph(
            f"<b>Total Logged Sales:</b> ₹{total_sales_rev:,.2f} &nbsp;|&nbsp; "
            f"<b>Collected:</b> ₹{total_paid_rev:,.2f} &nbsp;|&nbsp; "
            f"<b>Outstanding Balance:</b> ₹{total_balance:,.2f}",
            cell_style,
        ))
    else:
        story.append(Paragraph("<i>No sales transactions logged.</i>", cell_style))

    # Signature & Authorization Block
    story.append(Spacer(1, 20))
    sig_data = [
        [
            Paragraph("<b>Farmer / Field Manager Signature:</b><br/><br/><br/>____________________________", cell_style),
            Paragraph("<b>Agriculture Extension Officer Attestation:</b><br/><br/><br/>____________________________", cell_style),
        ]
    ]
    sig_table = Table(sig_data, colWidths=[260, 260])
    sig_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(KeepTogether(sig_table))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def generate_comprehensive_csv_export(farmer):
    """
    Exports a comprehensive multi-section CSV ledger of all farmer operations.
    """
    output = io.StringIO()
    writer = csv.writer(output)

    # 1. Profile
    writer.writerow(["FARM MANAGEMENT SYSTEM - FULL OPERATIONAL AUDIT"])
    writer.writerow(["Farmer", farmer.get_full_name() or farmer.username, "District", farmer.district, "State", farmer.state])
    writer.writerow(["Generated Date", date.today().isoformat()])
    writer.writerow([])

    # 2. Farms
    writer.writerow(["=== REGISTERED FARMS ==="])
    writer.writerow(["Farm Name", "Area (Acres)", "Soil Type", "Irrigated", "Village", "District"])
    for f in Farm.objects.filter(farmer=farmer):
        writer.writerow([f.name, f.area_in_acres, f.get_soil_type_display(), "Yes" if f.is_irrigated else "No", f.village, f.district])
    writer.writerow([])

    # 3. Crop Cycles
    writer.writerow(["=== CROP CULTIVATION CYCLES ==="])
    writer.writerow(["Crop", "Farm", "Planted Acres", "Planned Sowing", "Actual Sowing", "Harvest Date", "Status", "Yield (kg)"])
    for c in CropCycle.objects.filter(farmer=farmer).select_related("crop", "farm"):
        writer.writerow([
            c.crop.name, c.farm.name, c.area_planted_acres, c.planned_sowing_date,
            c.actual_sowing_date or "", c.actual_harvest_date or c.expected_harvest_date or "",
            c.status, c.yield_quantity_kg or ""
        ])
    writer.writerow([])

    # 4. Sales
    writer.writerow(["=== HARVEST SALES & REVENUE ==="])
    writer.writerow(["Date", "Crop", "Buyer", "Quantity (kg)", "Price/kg", "Subtotal", "Discount", "Total Amount", "Paid", "Balance Due", "Status"])
    for s in Sale.objects.filter(farmer=farmer).select_related("crop", "buyer"):
        writer.writerow([
            s.sale_date, s.crop.name, s.buyer.name, s.quantity_kg, s.price_per_kg,
            s.subtotal, s.discount_amount, s.total_amount, s.amount_paid, s.balance_due, s.payment_status
        ])
    writer.writerow([])

    # 5. Inventory
    writer.writerow(["=== INPUT SUPPLIES & INVENTORY ==="])
    writer.writerow(["Item Name", "Category", "Current Stock", "Unit", "Min Threshold", "Status", "Unit Cost", "Stock Valuation"])
    for i in InventoryItem.objects.filter(farmer=farmer):
        writer.writerow([
            i.name, i.get_category_display(), f"{i.current_stock:.2f}", i.unit,
            f"{i.minimum_threshold:.2f}", i.stock_status, f"{i.unit_cost_estimate:.2f}", f"{i.stock_valuation:.2f}"
        ])

    return output.getvalue().encode("utf-8")


def generate_audit_logs_csv_export():
    """
    Exports system activity and security audit trail for Administrators and Officers.
    """
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["Timestamp", "Action", "User", "Model", "Object ID", "Object Representation", "Details", "IP Address"])
    for log in AuditLog.objects.select_related("user").order_by("-timestamp")[:500]:
        username = log.user.username if log.user else "System"
        writer.writerow([
            log.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            log.action,
            username,
            log.model_name,
            log.object_id,
            log.object_repr,
            log.details,
            log.ip_address or "127.0.0.1",
        ])

    return output.getvalue().encode("utf-8")
