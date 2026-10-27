from django.db import models
from accounts.models import CustomUser
from inventory.models import Product

class Sale(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity_sold = models.IntegerField()
    sold_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    customer_name = models.CharField(max_length=100)

    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    sale_date = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.total_price = self.quantity_sold * self.price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Sale - {self.product.name}"