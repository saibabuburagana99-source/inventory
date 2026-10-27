from django.urls import path
from . import views
from accounts.views import user_list

urlpatterns = [

    # DASHBOARDS
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    path('manager/', views.manager_dashboard, name='manager_dashboard'),

    # ADMIN + MANAGER SHARED REPORTS
    path('reports/stock/', views.stock_report, name='stock_report'),
    path('reports/sales/', views.sales_report, name='sales_report'),
    path('reports/purchases/', views.purchase_report, name='purchase_report'),
    path('reports/low-stock/', views.low_stock_report, name='low_stock_report'),
    path('reports/expiry/', views.expiry_report, name='expiry_report'),

    # MANAGER-SPECIFIC ENTRY (IMPORTANT)
    path('manager/reports/stock/', views.stock_report),
    path('manager/reports/sales/', views.sales_report),
    path('manager/reports/purchases/', views.purchase_report),
    path('manager/reports/low-stock/', views.low_stock_report),
    path('manager/reports/expiry/', views.expiry_report),

    path("users/", user_list, name="user_list"),
    path("demand-analysis/", views.demand_analysis, name="demand_analysis"),
]