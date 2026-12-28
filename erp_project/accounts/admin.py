from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class ERPUserAdmin(UserAdmin):
    list_display = ("username", "role", "is_active")
    fieldsets = UserAdmin.fieldsets + (("ERP", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("ERP", {"fields": ("role",)}),)