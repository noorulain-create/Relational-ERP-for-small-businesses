from datetime import datetime, time, timedelta

from django.contrib import messages
from django.core.exceptions import ValidationError, PermissionDenied
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.dateparse import parse_date
from django.utils.timezone import localdate, make_aware
from django.views.decorators.http import require_POST

from openpyxl import Workbook
from reportlab.platypus import SimpleDocTemplate, Table

from accounts.permissions import role_required

from .forms import (
    MASTERS,
    Lines,
    PurchaseForm,
    SaleForm,
    PaymentForm,
    model_form
)

from .models import (
    Product,
    PurchaseOrder,
    Sale
)

from . import services
BUY, SELL = ("MANAGER", "STORE"), ("MANAGER", "SALES")
ALL = ("MANAGER", "SALES", "STORE")

def table(request, title, headers, rows, **extra):
    return render(request, "list.html", {"title": title, "headers": headers, "rows": rows, **extra})

def attempt(request, action, *args):
    try:
        action(*args)
        messages.success(request, "Saved")
        return True
    except ValidationError as e:
        messages.error(request, e.messages[0])

def master(request, kind):
    model, names, roles = MASTERS[kind]
    return model, names, request.user.role in ("ADMIN", *roles)

@role_required(*ALL)
def masters(request, kind):
    model, names, can = master(request, kind)
    if kind != "products" and not can:
        raise PermissionDenied
    stock = ["stock"] if kind == "products" else []
    rows = []
    for o in model.objects.active():
        cells = [getattr(o, n) for n in names] + ([o.quantity] if stock else [])
        links = [("Edit", f"/{kind}/{o.pk}/", False), ("Delete", f"/{kind}/{o.pk}/delete/", True)]
        rows.append((cells, links if can else []))
    return table(request, kind.title(), names + stock, rows, add=f"/{kind}/new/" if can else None)

@role_required(*ALL)
def master_edit(request, kind, pk=None):
    model, names, can = master(request, kind)
    if not can:
        raise PermissionDenied
    obj = get_object_or_404(model, pk=pk, is_active=True) if pk else None
    form = model_form(model, names)(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        return redirect(f"/{kind}/")
    return render(request, "form.html", {"title": kind.title(), "form": form})

@require_POST
@role_required(*ALL)
def master_delete(request, kind, pk):
    model, names, can = master(request, kind)
    if not can:
        raise PermissionDenied
    get_object_or_404(model, pk=pk).delete()
    return redirect(f"/{kind}/")

def lines_of(lines):
    return [f.cleaned_data for f in lines if f.cleaned_data]

def warn_if_empty(request, lines):
    if request.method == "POST" and lines.is_valid() and not lines_of(lines):
        messages.error(request, "Add at least one item")

@role_required(*BUY)
def purchases(request):
    rows = []
    for o in PurchaseOrder.objects.active().order_by("-pk"):
        links = [("Receive", f"/purchases/{o.pk}/RECEIVED/", True),
                 ("Cancel", f"/purchases/{o.pk}/CANCELLED/", True)] if o.status == "ORDERED" else []
        rows.append(([o.pk, o.supplier, o.total, o.status], links))
    return table(request, "Purchase orders", ["no", "supplier", "total", "status"], rows, add="/purchases/new/")

@require_POST
@role_required(*BUY)
def purchase_close(request, pk, status):
    if status not in ("RECEIVED", "CANCELLED"):
        raise Http404
    get_object_or_404(PurchaseOrder, pk=pk, is_active=True)
    attempt(request, services.close_purchase, pk, status, request.user)
    return redirect("/purchases/")

@role_required(*BUY)
def purchase_new(request):
    form, lines = PurchaseForm(request.POST or None), Lines(request.POST or None)
    if form.is_valid() and lines.is_valid() and lines_of(lines):
        services.create_purchase(form.save(commit=False), lines_of(lines), request.user)
        return redirect("/purchases/")
    warn_if_empty(request, lines)
    return render(request, "form.html", {"title": "New purchase", "form": form, "lines": lines})

@role_required(*SELL)
def sales(request):
    rows = [([s.pk, s.customer, s.total, services.balance(s)], [("Open", f"/sales/{s.pk}/", False)])
            for s in Sale.objects.active().order_by("-pk")]
    return table(request, "Sales", ["invoice", "customer", "total", "balance"], rows, add="/sales/new/")

@role_required(*SELL)
def sale_new(request):
    form, lines = SaleForm(request.POST or None), Lines(request.POST or None)
    if form.is_valid() and lines.is_valid() and lines_of(lines):
        if attempt(request, services.create_sale, form.save(commit=False),
                   lines_of(lines), form.cleaned_data["tax_rate"], request.user):
            return redirect("/sales/")
    warn_if_empty(request, lines)
    return render(request, "form.html", {"title": "New sale", "form": form, "lines": lines})

@role_required(*SELL)
def sale_detail(request, pk):
    sale = get_object_or_404(Sale, pk=pk, is_active=True)
    form = PaymentForm()
    if request.method == "POST":
        if "pay" in request.POST:
            form = PaymentForm(request.POST)
            if form.is_valid():
                attempt(request, services.add_payment, pk, form.save(commit=False), request.user)
            else:
                messages.error(request, "Enter a valid amount and choose a payment method")
        else:
            attempt(request, services.create_return, pk, request.POST, request.user)
        return redirect(f"/sales/{pk}/")
    return render(request, "sale.html", {"sale": sale, "form": form, "balance": services.balance(sale)})

def export(kind, title, data):
    response = HttpResponse(content_type="application/pdf" if kind == "pdf" else
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = f'attachment; filename="{title}.{kind}"'
    if kind == "pdf":
        SimpleDocTemplate(response).build([Table(data, style=[("GRID", (0, 0), (-1, -1), .5, "grey")])])
    else:
        book = Workbook()
        for row in data:
            book.active.append(row)
        for row in book.active:
            for c in row:
                if isinstance(c.value, str):
                    c.data_type = "s"  # never run text as a formula
        book.save(response)
    return response

@role_required("MANAGER")
def reports(request, name="sales"):
    if name == "stock":
        headers = ["sku", "product", "stock", "reorder level"]
        data = [[p.sku, p.name, p.quantity, p.reorder_level] for p in Product.objects.active()]
    else:
        qs = Sale.objects.active()
        # Compare full datetimes: __date lookups return nothing on MySQL
        # unless its time zone tables have been loaded.
        for key, lookup, offset in (("from", "created_at__gte", 0), ("to", "created_at__lt", 1)):
            try:
                day = parse_date(request.GET.get(key, ""))
            except ValueError:  # e.g. 2026-02-30
                day = None
            if day:
                edge = datetime.combine(day + timedelta(days=offset), time.min)
                qs = qs.filter(**{lookup: make_aware(edge)})
        headers = ["invoice", "date", "customer", "total", "balance"]
        data = [[s.pk, localdate(s.created_at).isoformat(), s.customer.name, s.total, services.balance(s)] for s in qs]
    fmt = request.GET.get("export")
    if fmt in ("pdf", "xlsx"):
        return export(fmt, name, [headers] + data)
    return table(request, f"{name.title()} report", headers, [(r, []) for r in data], report=name)