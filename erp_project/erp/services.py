from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum
from .models import *

CENT = Decimal("0.01")

@transaction.atomic
def change_stock(product_id, change, reason, user):
    product = Product.objects.select_for_update().get(pk=product_id)
    if product.quantity + change < 0:
        raise ValidationError(f"Not enough stock for {product.name}")
    product.quantity += change
    product.save(update_fields=["quantity"])
    StockMovement.objects.create(product=product, change=change, reason=reason, user=user)

@transaction.atomic
def create_purchase(order, lines, user):
    order.created_by = user
    order.save()
    for l in lines:
        p = l["product"]
        PurchaseItem.objects.create(order=order, product=p, quantity=l["quantity"], unit_price=p.cost_price)
        order.total += p.cost_price * l["quantity"]
    order.save()

@transaction.atomic
def close_purchase(pk, status, user):
    order = PurchaseOrder.objects.select_for_update().get(pk=pk)
    if order.status != "ORDERED":
        raise ValidationError("This order is already closed")
    if status == "RECEIVED":
        for i in order.items.order_by("product_id"):
            change_stock(i.product_id, i.quantity, f"Purchase {pk}", user)
    order.status = status
    order.save()

@transaction.atomic
def create_sale(sale, lines, rate, user):
    sale.created_by = user
    sale.save()
    for l in sorted(lines, key=lambda x: x["product"].pk):
        p, q = l["product"], l["quantity"]
        change_stock(p.pk, -q, f"Sale {sale.pk}", user)
        SaleItem.objects.create(sale=sale, product=p, quantity=q, unit_price=p.sale_price)
        sale.subtotal += p.sale_price * q
    sale.tax = (sale.subtotal * rate / 100).quantize(CENT)
    sale.total = sale.subtotal + sale.tax
    sale.save()

def balance(sale):
    paid = sale.payments.aggregate(t=Sum("amount"))["t"] or 0
    returned = sale.returns.aggregate(t=Sum("total"))["t"] or 0
    return sale.total - returned - paid

@transaction.atomic
def add_payment(pk, payment, user):
    sale = Sale.objects.select_for_update().get(pk=pk)
    if not 0 < payment.amount <= balance(sale):
        raise ValidationError("Payment must be above 0 and not more than the balance")
    payment.sale, payment.created_by = sale, user
    payment.save()

@transaction.atomic
def create_return(pk, data, user):
    sale = Sale.objects.select_for_update().get(pk=pk)
    ret, value = None, Decimal(0)
    for item in sale.items.order_by("product_id"):
        text = data.get(f"qty_{item.pk}") or "0"
        if not text.isdecimal():
            raise ValidationError("Enter whole numbers only")
        q = int(text)
        if not q:
            continue
        done = ReturnItem.objects.filter(sale_item=item).aggregate(t=Sum("quantity"))["t"] or 0
        if q > item.quantity - done:
            raise ValidationError(f"Too many returned for {item.product}")
        ret = ret or SaleReturn.objects.create(sale=sale, created_by=user)
        ReturnItem.objects.create(sale_return=ret, sale_item=item, quantity=q)
        change_stock(item.product_id, q, f"Return on sale {pk}", user)
        value += item.unit_price * q
    if not ret:
        raise ValidationError("Enter a quantity to return")
    ret.total = (value * sale.total / sale.subtotal).quantize(CENT) if sale.subtotal else 0
    ret.save()