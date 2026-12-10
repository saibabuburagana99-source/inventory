from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Sum
from django.db.models.functions import TruncDate
from django.utils.timezone import now
from datetime import timedelta

from django.http import HttpResponse
import openpyxl

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

from inventory.models import Product
from .models import Sale
from .forms import SaleForm


# -----------------------------
# SALE LIST + ANALYTICS
# -----------------------------
def sale_list(request):

    role = request.session.get("role")
    user_id = request.session.get("user_id")

    if role not in ["admin", "manager", "staff"]:
        return redirect("login")

    # role-based filtering
    if role in ["admin", "manager"]:
        sales = Sale.objects.all()
    else:
        sales = Sale.objects.filter(sold_by_id=user_id)

    chart_sales = sales

    filter_type = request.GET.get("filter", "daily")

    today = now().date()

    if filter_type == "daily":
        start_date = today
    elif filter_type == "weekly":
        start_date = today - timedelta(days=7)
    elif filter_type == "monthly":
        start_date = today - timedelta(days=30)
    else:
        start_date = today

    analytics = (
        chart_sales
        .filter(sale_date__date__gte=start_date)
        .annotate(day=TruncDate("sale_date"))
        .values("day")
        .annotate(total=Sum("quantity_sold"))
        .order_by("day")
    )

    labels = []
    data = []

    for item in analytics:
        labels.append(item["day"].strftime("%d %b"))
        data.append(item["total"])

    context = {
        "sales": sales,
        "labels": labels,
        "data": data,
        "filter": filter_type
    }

    return render(request, "sale_list.html", context)


# -----------------------------
# ADD SALE
# -----------------------------
def add_sale(request):

    role = request.session.get("role")
    user_id = request.session.get("user_id")

    if role != "staff":
        return redirect("login")

    if request.method == "POST":

        form = SaleForm(request.POST)

        if form.is_valid():

            sale = form.save(commit=False)
            product = sale.product

            quantity = request.POST.get("quantity_sold")
            price = request.POST.get("price")

            # Convert safely
            try:
                quantity = int(quantity)
                price = float(price)
            except:
                return render(request, "add_sale.html", {
                    "form": form,
                    "error": "Invalid input values!"
                })

            # Quantity check
            if quantity <= 0:
                return render(request, "add_sale.html", {
                    "form": form,
                    "error": "Quantity must be greater than 0!"
                })

            # Price check
            if price <= 0:
                return render(request, "add_sale.html", {
                    "form": form,
                    "error": "Price must be greater than 0!"
                })

            # stock validation
            '''
            if sale.quantity_sold > product.quantity:
                messages.error(request, "Not enough stock available!")
                return redirect("add_sale")
            '''
            if sale.quantity_sold > product.quantity:
                return render(request, "add_sale.html", {
                        "form": form,
                         "error": "Not enough stock available!"
                })

            # reduce stock
            product.quantity -= sale.quantity_sold
            product.save()

            # assign seller
            sale.sold_by_id = user_id

            sale.save()

            messages.success(request, "Sale completed successfully")

            return redirect("staff_dashboard")

    else:
        form = SaleForm()

    return render(request, "add_sale.html", {"form": form})


# -----------------------------
# SALES PDF DOWNLOAD
# -----------------------------
def sales_pdf(request):

    role = request.session.get("role")
    user_id = request.session.get("user_id")

    if role not in ["admin", "manager", "staff"]:
        return redirect("login")

    if role in ["admin", "manager"]:
        sales = Sale.objects.all()
    else:
        sales = Sale.objects.filter(sold_by_id=user_id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="sales_report.pdf"'

    p = canvas.Canvas(response, pagesize=letter)
    width, height = letter

    p.setFont("Helvetica-Bold", 16)
    p.drawString(200, height - 50, "Sales Report")

    p.setFont("Helvetica", 10)
    p.drawString(50, height - 80, f"Generated on: {now().strftime('%d %b %Y %H:%M')}")

    y = height - 120

    p.setFont("Helvetica-Bold", 11)
    p.drawString(50, y, "Product")
    p.drawString(150, y, "Quantity")
    p.drawString(230, y, "Customer")
    p.drawString(350, y, "Sold By")
    p.drawString(450, y, "Date")

    y -= 20
    p.setFont("Helvetica", 10)

    for sale in sales:

        p.drawString(50, y, sale.product.name)
        p.drawString(150, y, str(sale.quantity_sold))
        p.drawString(230, y, sale.customer_name)
        p.drawString(350, y, sale.sold_by.username)
        p.drawString(450, y, sale.sale_date.strftime("%d %b %Y"))

        y -= 20

        if y < 50:
            p.showPage()
            y = height - 50

    p.save()

    return response


# -----------------------------
# SALES EXCEL DOWNLOAD
# -----------------------------
def sales_excel(request):

    role = request.session.get("role")
    user_id = request.session.get("user_id")

    if role not in ["admin", "manager", "staff"]:
        return redirect("login")

    if role in ["admin", "manager"]:
        sales = Sale.objects.all()
    else:
        sales = Sale.objects.filter(sold_by_id=user_id)

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Sales Report"

    sheet["A1"] = "Sales Report"
    sheet["A2"] = f"Generated on: {now().strftime('%d %b %Y %H:%M')}"

    headers = ["Product", "Quantity", "Customer", "Sold By", "Date"]

    sheet.append([])
    sheet.append(headers)

    for sale in sales:
        sheet.append([
            sale.product.name,
            sale.quantity_sold,
            sale.customer_name,
            sale.sold_by.username,
            sale.sale_date.strftime("%d %b %Y")
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response['Content-Disposition'] = 'attachment; filename="sales_report.xlsx"'

    workbook.save(response)

    return response


def invoice(request, sale_id):

    role = request.session.get("role")

    if role not in ["admin","manager","staff"]:
        return redirect("login")

    sale = Sale.objects.get(id=sale_id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{sale.id}.pdf"'

    p = canvas.Canvas(response, pagesize=letter)

    p.setFont("Helvetica-Bold",16)
    p.drawString(200,750,"Sales Invoice")

    p.setFont("Helvetica",12)

    p.drawString(50,700,f"Product: {sale.product.name}")
    p.drawString(50,680,f"Quantity: {sale.quantity_sold}")
    p.drawString(50,660,f"Customer: {sale.customer_name}")
    p.drawString(50,640,f"Sold By: {sale.sold_by.username}")
    p.drawString(50,620,f"Date: {sale.sale_date.strftime('%d %b %Y')}")

    p.save()

    return response


def edit_sale(request, sale_id):

    role = request.session.get("role")

    if role not in ["admin","manager"]:
        return redirect("login")

    sale = Sale.objects.get(id=sale_id)

    if request.method == "POST":

        quantity = int(request.POST.get("quantity"))

        product = sale.product

        difference = quantity - sale.quantity_sold

        if product.quantity < difference:
            messages.error(request,"Not enough stock")
            return redirect("sale_list")

        product.quantity -= difference
        product.save()

        sale.quantity_sold = quantity
        sale.save()

        messages.success(request,"Sale updated successfully")

        return redirect("sale_list")

    return render(request,"edit_sale.html",{"sale":sale})


def delete_sale(request, sale_id):

    role = request.session.get("role")

    if role not in ["admin","manager"]:
        return redirect("login")

    sale = Sale.objects.get(id=sale_id)

    product = sale.product

    product.quantity += sale.quantity_sold
    product.save()

    sale.delete()

    messages.success(request,"Sale deleted and stock restored")

    return redirect("sale_list")