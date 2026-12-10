from django.urls import path
from . import views

app_name = "sales"

urlpatterns = [
    # Customers / Buyers
    path("buyers/", views.BuyerListView.as_view(), name="buyer_list"),
    path("buyers/add/", views.BuyerCreateView.as_view(), name="buyer_add"),
    path("buyers/<int:pk>/edit/", views.BuyerUpdateView.as_view(), name="buyer_edit"),
    path("buyers/<int:pk>/delete/", views.BuyerDeleteView.as_view(), name="buyer_delete"),

    # Sales Transactions
    path("", views.SaleListView.as_view(), name="sale_list"),
    path("add/", views.SaleCreateView.as_view(), name="sale_add"),
    path("<int:pk>/", views.SaleDetailView.as_view(), name="sale_detail"),
    path("<int:pk>/edit/", views.SaleUpdateView.as_view(), name="sale_edit"),
    path("<int:pk>/delete/", views.SaleDeleteView.as_view(), name="sale_delete"),
    path("<int:sale_id>/invoice/", views.InvoiceGenerateView.as_view(), name="invoice"),

    # Farm Business Expenses (Seeds, Fertilizer, Labour, Transport)
    path("expenses/", views.FarmExpenseListView.as_view(), name="expense_list"),
    path("expenses/add/", views.FarmExpenseCreateView.as_view(), name="expense_add"),
    path("expenses/<int:pk>/delete/", views.FarmExpenseDeleteView.as_view(), name="expense_delete"),

    # Business Intelligence & Financial P&L
    path("financial-summary/", views.FinancialSummaryView.as_view(), name="financial_summary"),
    path("report/pdf/", views.FinancialReportPDFView.as_view(), name="report_pdf"),
    path("report/excel/", views.FinancialReportExcelView.as_view(), name="report_excel"),
]
