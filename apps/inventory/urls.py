from django.urls import path
from . import views

app_name = "inventory"

urlpatterns = [
    # Inventory Items Catalog
    path("", views.InventoryItemListView.as_view(), name="item_list"),
    path("items/create/", views.InventoryItemCreateView.as_view(), name="item_create"),
    path("items/<int:pk>/", views.InventoryItemDetailView.as_view(), name="item_detail"),
    path("items/<int:pk>/edit/", views.InventoryItemUpdateView.as_view(), name="item_edit"),
    path("items/<int:pk>/delete/", views.InventoryItemDeleteView.as_view(), name="item_delete"),

    # Stock Transactions (Inward & Outward Movements)
    path("purchases/create/", views.StockPurchaseCreateView.as_view(), name="purchase_create"),
    path("issues/create/", views.StockIssueCreateView.as_view(), name="issue_create"),
    path("adjustments/create/", views.StockAdjustmentCreateView.as_view(), name="adjustment_create"),
    path("transactions/", views.StockTransactionListView.as_view(), name="transaction_list"),

    # Suppliers
    path("suppliers/", views.SupplierListView.as_view(), name="supplier_list"),
    path("suppliers/create/", views.SupplierCreateView.as_view(), name="supplier_create"),
    path("suppliers/<int:pk>/", views.SupplierDetailView.as_view(), name="supplier_detail"),
    path("suppliers/<int:pk>/edit/", views.SupplierUpdateView.as_view(), name="supplier_edit"),
    path("suppliers/<int:pk>/delete/", views.SupplierDeleteView.as_view(), name="supplier_delete"),

    # Alerts & Audits
    path("low-stock/", views.LowStockAlertListView.as_view(), name="low_stock_list"),
    path("expiry/", views.ExpiryTrackingListView.as_view(), name="expiry_tracking"),
    path("export/csv/", views.InventoryExportCSVView.as_view(), name="export_csv"),
]
