from django.db import models

class CustomUser(models.Model):

    ROLE_CHOICES = (
        ("admin","Admin"),
        ("manager","Manager"),
        ("staff","Staff")
    )

    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    gender = models.CharField(max_length=10)
    dob = models.DateField()
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    is_approved = models.BooleanField(default=False)   # NEW FIELD

    def __str__(self):
        return self.username