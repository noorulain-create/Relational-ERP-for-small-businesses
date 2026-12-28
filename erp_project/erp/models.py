from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

def money(**kw):
    return models.DecimalField(max_digits=12, decimal_places=2, default=0,
                               validators=[MinValueValidator(0)], **kw)

class SoftQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)
    def delete(self):
        return self.update(is_active=False)

class SoftDelete(models.Model):
    is_active = models.BooleanField(default=True)
    objects = SoftQuerySet.as_manager()
    class Meta:
        abstract = True
    def delete(self, *args, **kwargs):
        self.is_active = False
        self.save(update_fields=["is_active"])

class Party(SoftDelete):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    class Meta:
        abstract = True
    def __str__(self):
        return self.name

class Customer(Party): pass
class Supplier(Party): pass

class Product(SoftDelete):
    sku = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)
    cost_price = money()
    sale_price = money()
    quantity = models.PositiveIntegerField(default=0, editable=False)
    reorder_level = models.PositiveIntegerField(default=5)
    class Meta:
        constraints = [models.CheckConstraint(
            condition=models.Q(quantity__gte=0), name="stock_not_negative")]
    def __str__(self):
        return self.name

class Document(SoftDelete):
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    class Meta:
        abstract = True

class Line(models.Model):
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = money()
    class Meta:
        abstract = True

class PurchaseOrder(Document):
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)
    status = models.CharField(max_length=10, default="ORDERED",
        choices=[("ORDERED", "Ordered"), ("RECEIVED", "Received"), ("CANCELLED", "Cancelled")])
    total = money()

class PurchaseItem(Line):
    order = models.ForeignKey(PurchaseOrder, on_delete=models.PROTECT, related_name="items")

class Sale(Document):
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    subtotal = money()
    tax = money()
    total = money()

class SaleItem(Line):
    sale = models.ForeignKey(Sale, on_delete=models.PROTECT, related_name="items")

class Payment(Document):
    sale = models.ForeignKey(Sale, on_delete=models.PROTECT, related_name="payments")
    amount = money()
    method = models.CharField(max_length=4, choices=[("CASH", "Cash"), ("CARD", "Card")])

class SaleReturn(Document):
    sale = models.ForeignKey(Sale, on_delete=models.PROTECT, related_name="returns")
    total = money()

class ReturnItem(models.Model):
    sale_return = models.ForeignKey(SaleReturn, on_delete=models.PROTECT, related_name="items")
    sale_item = models.ForeignKey(SaleItem, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

class StockMovement(models.Model):
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    change = models.IntegerField()
    reason = models.CharField(max_length=100)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)