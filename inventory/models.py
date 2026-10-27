from django.db import models


class Category(models.Model):

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Product(models.Model):

    name = models.CharField(max_length=100)

    # Link product to category
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    brand = models.CharField(max_length=100)

    barcode = models.CharField(max_length=100, unique=True)

    quantity = models.IntegerField()

    batch_number = models.CharField(max_length=100)

    expiry_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Supplier(models.Model):

    name = models.CharField(max_length=100)

    phone = models.CharField(max_length=15)

    email = models.EmailField()

    address = models.TextField()

    def __str__(self):
        return self.name


class Purchase(models.Model):

    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)

    quantity = models.IntegerField()

    purchase_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Purchase - {self.product.name}"


class StockAdjustment(models.Model):

    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    adjustment = models.IntegerField()

    reason = models.CharField(max_length=200)

    adjusted_by = models.CharField(max_length=100)

    adjusted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} ({self.adjustment})"