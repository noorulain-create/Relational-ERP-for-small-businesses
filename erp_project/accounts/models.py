from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        MANAGER = "MANAGER", "Manager"
        SALES = "SALES", "Sales Staff"
        STORE = "STORE", "Store Keeper"
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.SALES)

    def save(self, *args, **kwargs):
        # createsuperuser accounts are Admins; only Admins get /admin/
        if self._state.adding and self.is_superuser:
            self.role = self.Role.ADMIN
        self.is_superuser = self.is_staff = self.role == self.Role.ADMIN
        super().save(*args, **kwargs)