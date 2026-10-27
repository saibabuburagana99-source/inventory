from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_sale, name='add_sale'),
    path('list/', views.sale_list, name='sale_list'),
    path("pdf/", views.sales_pdf, name="sales_pdf"),
    path("excel/", views.sales_excel, name="sales_excel"),

    path("invoice/<int:sale_id>/",views.invoice,name="invoice"),
]