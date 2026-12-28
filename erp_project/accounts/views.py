from datetime import date, datetime, time, timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import F, Sum
from django.shortcuts import render, redirect
from django.utils.timezone import make_aware

from erp.models import Product, Customer, Sale
from .forms import NewUserForm
from .models import User
from .permissions import role_required


@login_required
def home(request):
    show_sales = request.user.role != "STORE"
    days, totals = [], []
    for i in range(6, -1, -1):
        day = date.today() - timedelta(days=i)
        start = make_aware(datetime.combine(day, time.min))
        total = 0
        if show_sales:
            total = Sale.objects.active().filter(
                created_at__gte=start, created_at__lt=start + timedelta(days=1)
            ).aggregate(t=Sum("total"))["t"] or 0
        days.append(day.strftime("%a"))
        totals.append(float(total))

    products = Product.objects.active()
    top = products.order_by("-quantity")[:6]
    cards = [
        ("Products", products.count(), "box", "primary"),
        ("Low stock", products.filter(quantity__lte=F("reorder_level")).count(),
         "exclamation-triangle", "warning"),
        ("Customers", Customer.objects.active().count(), "people", "success"),
    ]
    if show_sales:
        cards.insert(0, ("Today's sales", f"Rs {totals[-1]:,.2f}", "cash-stack", "info"))
    return render(request, "home.html", {
        "cards": cards, "show_sales": show_sales,
        "chart": {"days": days, "totals": totals,
                  "names": [p.name for p in top], "qty": [p.quantity for p in top]},
    })


@role_required()  # Admin only
def users(request):
    form = NewUserForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("users")
    return render(request, "users.html", {"form": form, "users": User.objects.order_by("username")})
