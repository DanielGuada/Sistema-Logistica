from django import forms
from .models import Pago

class PagoForm(forms.ModelForm):
    class Meta:
        model = Pago
        fields = ['pedido', 'metodo_pago', 'monto']

def clean_monto(self):
    monto = self.cleaned_data['monto']
    if monto <= 0:
        raise forms.ValidationError("El monto debe ser mayor a 0.")
    return monto