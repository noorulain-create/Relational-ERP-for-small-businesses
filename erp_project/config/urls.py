from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from accounts.views import home, users

admin.site.site_header = "DigLedger Administration"
admin.site.site_title = "DigLedger"
admin.site.index_title = "Dashboard"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("users/", users, name="users"),
    path("", home, name="home"),
    path("", include("erp.urls")),
]
