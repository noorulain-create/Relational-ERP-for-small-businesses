from django.urls import path, re_path
from . import views

K = r"^(?P<kind>products|customers|suppliers)/"

urlpatterns = [
    re_path(K + r"$", views.masters),
    re_path(K + r"new/$", views.master_edit),
    re_path(K + r"(?P<pk>\d+)/$", views.master_edit),
    re_path(K + r"(?P<pk>\d+)/delete/$", views.master_delete),
    path("purchases/", views.purchases),
    path("purchases/new/", views.purchase_new),
    path("purchases/<int:pk>/<str:status>/", views.purchase_close),
    path("sales/", views.sales),
    path("sales/new/", views.sale_new),
    path("sales/<int:pk>/", views.sale_detail),
    path("reports/", views.reports),
    path("reports/<str:name>/", views.reports),
]
