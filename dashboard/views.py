from django.shortcuts import render, redirect
from django.utils.timezone import now
from datetime import timedelta
from django.http import HttpResponse
from django.db.models import Sum

from reportlab.pdfgen import canvas
import openpyxl

from inventory.models import Product, Supplier, Purchase
from sales.models import Sale
from accounts.models import CustomUser


# -----------------------------
# ADMIN DASHBOARD
# -----------------------------
def admin_dashboard(request):

    if request.session.get("role") != "admin":
        return redirect("admin_login")

    today = now().date()

    total_products = Product.objects.count()
    total_suppliers = Supplier.objects.count()
    total_purchases = Purchase.objects.count()
    total_sales = Sale.objects.count()

    today_sales = Sale.objects.filter(sale_date__date=today).count()

    low_stock_products = Product.objects.filter(quantity__lt=5)
    expired_products = Product.objects.filter(expiry_date__lt=today)

    # Notifications
    pending_users = CustomUser.objects.filter(is_approved=False).count()
    low_stock_count = low_stock_products.count()
    expired_count = expired_products.count()

    # Top selling products
    top_products = (
        Sale.objects.values("product__name")
        .annotate(total_sold=Sum("quantity_sold"))
        .order_by("-total_sold")[:5]
    )

    context = {
        "total_products": total_products,
        "total_suppliers": total_suppliers,
        "total_purchases": total_purchases,
        "total_sales": total_sales,
        "today_sales": today_sales,
        "low_stock_products": low_stock_products,
        "expired_products": expired_products,
        "top_products": top_products,
        "pending_users": pending_users,
        "low_stock_count": low_stock_count,
        "expired_count": expired_count,
    }

    return render(request, "admin_dashboard.html", context)


# -----------------------------
# STAFF DASHBOARD
# -----------------------------
from django.db.models import Sum, F
from django.utils.timezone import now
from datetime import timedelta

def staff_dashboard(request):

    user_id = request.session.get("user_id")

    if request.session.get("role") != "staff":
        return redirect("login")

    today = now().date()

    sales = Sale.objects.filter(sold_by_id=user_id)

    # TODAY SALES COUNT
    today_sales = sales.filter(sale_date__date=today).count()

    # TOTAL REVENUE
    total_revenue = sales.aggregate(
        total=Sum(F('quantity_sold') * F('price'))
    )['total'] or 0

    # Today's revenue
    daily_revenue = sales.filter(
        sale_date__date=today
    ).aggregate(
        total=Sum(F('quantity_sold') * F('price'))
    )['total'] or 0

    # Weekly revenue (last 7 days)
    week_start = today - timedelta(days=7)

    weekly_revenue = sales.filter(
        sale_date__date__gte=week_start
    ).aggregate(
        total=Sum(F('quantity_sold') * F('price'))
    )['total'] or 0

    # Monthly revenue
    monthly_revenue = sales.filter(
        sale_date__month=today.month,
        sale_date__year=today.year
    ).aggregate(
        total=Sum(F('quantity_sold') * F('price'))
    )['total'] or 0

    return render(request, "staff_dashboard.html", {
        "sales": sales,
        "today_sales": today_sales,
        "total_revenue": total_revenue,
        "daily_revenue": daily_revenue,
        "weekly_revenue": weekly_revenue,
        "monthly_revenue": monthly_revenue,
    })

# -----------------------------
# MANAGER DASHBOARD
# -----------------------------
def manager_dashboard(request):

    if request.session.get("role") != "manager":
        return redirect("login")

    # =============================
    # EXISTING DATA
    # =============================
    low_stock = Product.objects.filter(quantity__lt=5)

    total_products = Product.objects.count()
    total_suppliers = Supplier.objects.count()
    total_purchases = Purchase.objects.count()

    # =============================
    # SALES DATA
    # =============================
    sales = Sale.objects.all()
    today = now().date()

    # ✅ TOTAL REVENUE
    total_revenue = sales.aggregate(
        total=Sum(F('quantity_sold') * F('price'))
    )['total'] or 0

    # ✅ DAILY REVENUE
    daily_revenue = sales.filter(
        sale_date__date=today
    ).aggregate(
        total=Sum(F('quantity_sold') * F('price'))
    )['total'] or 0

    # ✅ WEEKLY REVENUE
    week_start = today - timedelta(days=7)

    weekly_revenue = sales.filter(
        sale_date__date__gte=week_start
    ).aggregate(
        total=Sum(F('quantity_sold') * F('price'))
    )['total'] or 0

    # ✅ MONTHLY REVENUE
    monthly_revenue = sales.filter(
        sale_date__month=today.month,
        sale_date__year=today.year
    ).aggregate(
        total=Sum(F('quantity_sold') * F('price'))
    )['total'] or 0

    # =============================
    # STAFF-WISE REVENUE
    # =============================
    staff_revenue = (
        sales.values('sold_by__username')
        .annotate(total=Sum(F('quantity_sold') * F('price')))
        .order_by('-total')
    )

    staff_labels = [item['sold_by__username'] for item in staff_revenue]
    staff_data = [float(item['total'] or 0) for item in staff_revenue]

    return render(
        request,
        "manager_dashboard.html",
        {
            # existing
            "low_stock": low_stock,
            "total_products": total_products,
            "total_suppliers": total_suppliers,
            "total_purchases": total_purchases,

            # revenue
            "total_revenue": total_revenue,
            "daily_revenue": daily_revenue,
            "weekly_revenue": weekly_revenue,
            "monthly_revenue": monthly_revenue,

            # charts
            "staff_labels": staff_labels,
            "staff_data": staff_data,
        },
    )

# -----------------------------
# STOCK REPORT
# -----------------------------
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.utils.timezone import now

import openpyxl

# PDF
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet


def stock_report(request):

    role = request.session.get("role")

    if role not in ["admin", "manager"]:
        return redirect("login")

    today = now().strftime('%d %b %Y')
    products = Product.objects.all()

    download = request.GET.get("download")

    # ---------------- PDF DOWNLOAD (TABLE FORMAT) ----------------
    if download == "pdf":

        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="stock_report.pdf"'

        doc = SimpleDocTemplate(response, pagesize=letter)

        elements = []
        styles = getSampleStyleSheet()

        elements.append(Paragraph("Stock Report", styles['Title']))
        elements.append(Paragraph(f"Generated: {today}", styles['Normal']))
        elements.append(Spacer(1, 20))

        # Table Data
        data = [["Product", "Category", "Brand", "Quantity"]]

        for p in products:
            data.append([
                p.name,
                p.category.name if p.category else "",   # ✅ FIX
                p.brand,
                p.quantity
            ])

        table = Table(data)

        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.grey),
            ('TEXTCOLOR',(0,0),(-1,0),colors.white),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('ALIGN', (0,0), (-1,-1), 'CENTER')
        ]))

        elements.append(table)

        doc.build(elements)

        return response

    # ---------------- EXCEL DOWNLOAD ----------------
    if download == "excel":

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = 'attachment; filename="stock_report.xlsx"'

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Stock Report"

        # Header
        ws.append(["Stock Report"])
        ws.append([f"Generated: {today}"])
        ws.append([])

        ws.append(["Product", "Category", "Brand", "Quantity"])

        for p in products:
            ws.append([
                p.name,
                p.category.name if p.category else "",   # ✅ FIX
                p.brand,
                p.quantity
            ])

        wb.save(response)
        return response

    # ---------------- NORMAL PAGE ----------------
    labels = [product.name for product in products]
    data = [product.quantity for product in products]

    return render(
        request,
        "stock_report.html",
        {
            "products": products,
            "labels": labels,
            "data": data,
        },
    )


# -----------------------------
# SALES REPORT
# -----------------------------
def sales_report(request):

    role = request.session.get("role")
    user_id = request.session.get("user_id")

    if role not in ["admin", "manager", "staff"]:
        return redirect("login")

    today = now().date()

    if role == "staff":
        sales = Sale.objects.filter(sold_by_id=user_id)
    else:
        sales = Sale.objects.all()

    filter_type = request.GET.get("filter")

    if filter_type == "daily":
        sales = sales.filter(sale_date__date=today)

    elif filter_type == "weekly":
        week_ago = today - timedelta(days=7)
        sales = sales.filter(sale_date__date__gte=week_ago)

    elif filter_type == "monthly":
        sales = sales.filter(
            sale_date__month=today.month,
            sale_date__year=today.year,
        )

    labels = [sale.product.name for sale in sales]
    data = [sale.quantity_sold for sale in sales]

    return render(
        request,
        "sales_report.html",
        {
            "sales": sales,
            "labels": labels,
            "data": data,
        },
    )


# -----------------------------
# PURCHASE REPORT
# -----------------------------
from django.http import HttpResponse
from django.shortcuts import render, redirect
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
import openpyxl

from inventory.models import Purchase


def purchase_report(request):

    role = request.session.get("role")

    if role not in ["admin", "manager"]:
        return redirect("login")

    purchases = Purchase.objects.select_related("product", "supplier")

    download = request.GET.get("download")

    # ---------------- PDF ----------------
    if download == "pdf":

        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="purchase_report.pdf"'

        doc = SimpleDocTemplate(response, pagesize=letter)

        data = [["Product", "Supplier", "Quantity", "Date"]]

        for p in purchases:
            data.append([
                p.product.name,
                p.supplier.name,
                p.quantity,
                p.purchase_date.strftime("%d-%m-%Y")
            ])

        table = Table(data)

        table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.grey),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white),
            ("GRID",(0,0),(-1,-1),1,colors.black),
        ]))

        doc.build([table])
        return response


    # ---------------- EXCEL ----------------
    if download == "excel":

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response['Content-Disposition'] = 'attachment; filename="purchase_report.xlsx"'

        wb = openpyxl.Workbook()
        ws = wb.active

        ws.append(["Product", "Supplier", "Quantity", "Date"])

        for p in purchases:
            ws.append([
                p.product.name,
                p.supplier.name,
                p.quantity,
                p.purchase_date.strftime("%d-%m-%Y")
            ])

        wb.save(response)
        return response


    # ---------------- NORMAL PAGE ----------------
    labels = [p.product.name for p in purchases]
    data = [p.quantity for p in purchases]

    return render(
        request,
        "purchase_report.html",
        {
            "purchases": purchases,
            "labels": labels,
            "data": data,
        },
    )

# -----------------------------
# LOW STOCK REPORT
# -----------------------------
def low_stock_report(request):

    role = request.session.get("role")

    if role not in ["admin", "manager"]:
        return redirect("login")

    products = Product.objects.filter(quantity__lt=5)

    labels = [product.name for product in products]
    data = [product.quantity for product in products]

    return render(
        request,
        "low_stock_report.html",
        {
            "products": products,
            "labels": labels,
            "data": data,
        },
    )


# -----------------------------
# EXPIRY REPORT
# -----------------------------
def expiry_report(request):

    role = request.session.get("role")

    if role not in ["admin", "manager"]:
        return redirect("login")

    today = now().date()

    products = Product.objects.filter(expiry_date__lt=today)

    labels = [product.name for product in products]
    data = [1 for _ in products]

    return render(
        request,
        "expiry_report.html",
        {
            "products": products,
            "labels": labels,
            "data": data,
        },
    )


# -----------------------------
# DEMAND ANALYSIS
# -----------------------------
def demand_analysis(request):

    if request.session.get("role") not in ["admin", "manager"]:
        return redirect("login")

    demand = (
        Sale.objects.values("product__name")
        .annotate(total=Sum("quantity_sold"))
        .order_by("-total")
    )

    labels = [item["product__name"] for item in demand]
    data = [item["total"] for item in demand]

    return render(
        request,
        "demand_analysis.html",
        {
            "demand": demand,
            "labels": labels,
            "data": data,
        },
    )