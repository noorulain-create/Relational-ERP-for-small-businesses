from django import forms
from .models import *

def style(form):
    for f in form.fields.values():
        f.widget.attrs["class"] = "form-control"

class Styled(forms.ModelForm):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        style(self)

def model_form(m, names):
    return forms.modelform_factory(m, form=Styled, fields=names)

MASTERS = {
    "products": (Product, ["sku", "name", "cost_price", "sale_price", "reorder_level"], ("MANAGER", "STORE")),
    "customers": (Customer, ["name", "phone", "address"], ("MANAGER", "SALES")),
    "suppliers": (Supplier, ["name", "phone", "address"], ("MANAGER", "STORE")),
}

class LineForm(forms.Form):
    product = forms.ModelChoiceField(Product.objects.filter(is_active=True))
    quantity = forms.IntegerField(min_value=1)
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        style(self)

Lines = forms.formset_factory(LineForm, extra=5)

class PurchaseForm(Styled):
    supplier = forms.ModelChoiceField(Supplier.objects.filter(is_active=True))
    class Meta:
        model = PurchaseOrder
        fields = ["supplier"]

class SaleForm(Styled):
    customer = forms.ModelChoiceField(Customer.objects.filter(is_active=True))
    tax_rate = forms.DecimalField(min_value=0, max_value=100, initial=18, label="Tax %")
    class Meta:
        model = Sale
        fields = ["customer"]

class PaymentForm(Styled):
    class Meta:
        model = Payment
        fields = ["amount", "method"]