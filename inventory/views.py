from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import Product, Supplier, Purchase
from .forms import ProductForm, SupplierForm, PurchaseForm


# -----------------------------
# ROLE VALIDATION
# -----------------------------
def check_access(request):

    role = request.session.get("role")

    if role not in ["admin", "manager"]:
        return False

    return True


# -----------------------------
# PRODUCT LIST
# -----------------------------
def product_list(request):

    if not check_access(request):
        return redirect("login")

    products = Product.objects.all()

    return render(request, "product_list.html", {"products": products})


# -----------------------------
# ADD PRODUCT
# -----------------------------
def add_product(request):

    if not check_access(request):
        return redirect("login")

    if request.method == "POST":

        form = ProductForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Product added successfully")
            return redirect("product_list")

    else:
        form = ProductForm()

    return render(request, "add_product.html", {"form": form})


# -----------------------------
# EDIT PRODUCT
# -----------------------------
def edit_product(request, pk):

    if not check_access(request):
        return redirect("login")

    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":

        form = ProductForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully")
            return redirect("product_list")

    else:
        form = ProductForm(instance=product)

    return render(request, "add_product.html", {"form": form})


# -----------------------------
# DELETE PRODUCT
# -----------------------------
def delete_product(request, pk):

    if not check_access(request):
        return redirect("login")

    product = get_object_or_404(Product, pk=pk)
    product.delete()

    messages.success(request, "Product deleted successfully")

    return redirect("product_list")


# -----------------------------
# SUPPLIER LIST
# -----------------------------
def supplier_list(request):

    if not check_access(request):
        return redirect("login")

    suppliers = Supplier.objects.all()

    return render(request, "supplier_list.html", {"suppliers": suppliers})


# -----------------------------
# ADD SUPPLIER
# -----------------------------
def add_supplier(request):

    if not check_access(request):
        return redirect("login")

    if request.method == "POST":

        form = SupplierForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Supplier added successfully")
            return redirect("supplier_list")

    else:
        form = SupplierForm()

    return render(request, "add_supplier.html", {"form": form})


# -----------------------------
# EDIT SUPPLIER
# -----------------------------
def edit_supplier(request, pk):

    if not check_access(request):
        return redirect("login")

    supplier = get_object_or_404(Supplier, pk=pk)

    if request.method == "POST":

        form = SupplierForm(request.POST, instance=supplier)

        if form.is_valid():
            form.save()
            messages.success(request, "Supplier updated successfully")
            return redirect("supplier_list")

    else:
        form = SupplierForm(instance=supplier)

    return render(request, "add_supplier.html", {"form": form})


# -----------------------------
# DELETE SUPPLIER
# -----------------------------
def delete_supplier(request, pk):

    if not check_access(request):
        return redirect("login")

    supplier = get_object_or_404(Supplier, pk=pk)
    supplier.delete()

    messages.success(request, "Supplier deleted successfully")

    return redirect("supplier_list")


# -----------------------------
# PURCHASE LIST
# -----------------------------
def purchase_list(request):

    if not check_access(request):
        return redirect("login")

    purchases = Purchase.objects.all()

    return render(request, "purchase_list.html", {"purchases": purchases})


# -----------------------------
# ADD PURCHASE
# -----------------------------
def add_purchase(request):

    if not check_access(request):
        return redirect("login")

    if request.method == "POST":

        form = PurchaseForm(request.POST)

        if form.is_valid():

            purchase = form.save()

            # Increase stock automatically
            product = purchase.product
            product.quantity += purchase.quantity
            product.save()

            messages.success(request, "Purchase added and stock updated")

            return redirect("purchase_list")

    else:
        form = PurchaseForm()

    return render(request, "add_purchase.html", {"form": form})


from .models import Category


def category_list(request):

    if not check_access(request):
        return redirect("login")

    categories = Category.objects.all()

    return render(request,"category_list.html",{"categories":categories})


def add_category(request):

    if not check_access(request):
        return redirect("login")

    if request.method == "POST":

        name = request.POST.get("name")

        Category.objects.create(name=name)

        messages.success(request,"Category added successfully")

        return redirect("category_list")

    return render(request,"add_category.html")


from .models import StockAdjustment


def stock_adjustment(request):

    if not check_access(request):
        return redirect("login")

    products = Product.objects.all()

    if request.method == "POST":

        product_id = request.POST.get("product")
        adjustment = int(request.POST.get("adjustment"))
        reason = request.POST.get("reason")

        product = Product.objects.get(id=product_id)

        product.quantity += adjustment
        product.save()

        StockAdjustment.objects.create(
            product=product,
            adjustment=adjustment,
            reason=reason,
            adjusted_by=request.session.get("username")
        )

        messages.success(request,"Stock adjusted successfully")

        return redirect("product_list")

    return render(request,"stock_adjustment.html",{"products":products})



from sales.models import Sale


def product_movement(request, product_id):

    if not check_access(request):
        return redirect("login")

    product = Product.objects.get(id=product_id)

    purchases = Purchase.objects.filter(product=product)

    sales = Sale.objects.filter(product=product)

    return render(
        request,
        "product_movement.html",
        {
            "product": product,
            "purchases": purchases,
            "sales": sales
        }
    )


def product_search(request):

    if request.session.get("role") not in ["admin","manager","staff"]:
        return redirect("login")

    query = request.GET.get("q")

    products = Product.objects.all()

    if query:
        products = Product.objects.filter(
            name__icontains=query
        ) | Product.objects.filter(
            barcode__icontains=query
        ) | Product.objects.filter(
            brand__icontains=query
        )

    return render(
        request,
        "product_search.html",
        {
            "products": products,
            "query": query
        }
    )


from django.shortcuts import render, redirect, get_object_or_404
from .models import Category

def edit_category(request, id):
    category = get_object_or_404(Category, id=id)

    if request.method == "POST":
        name = request.POST.get("name")

        if name:
            category.name = name
            category.save()
            return redirect("category_list")  # redirect after update

    return render(request, "edit_category.html", {"category": category})


from django.shortcuts import redirect, get_object_or_404

def delete_category(request, id):
    category = get_object_or_404(Category, id=id)

    category.delete()

    return redirect("category_list")