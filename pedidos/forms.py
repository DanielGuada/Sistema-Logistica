from django import forms
from .models import Pedido

def clean_direccion_entrega(self):
    direccion = self.cleaned_data.get("direccion_entrega")
    if len(direccion) < 10:
        raise forms.ValidationError("La dirección es demasiado corta.")
    return direccion

class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ['cliente', 'direccion_entrega', 'total']

    def clean_total(self):
        total = self.cleaned_data['total']
        if total <= 0:
            raise forms.ValidationError("El total debe ser mayor a 0.")
        return total

    def clean_direccion_entrega(self):
        direccion = self.cleaned_data['direccion_entrega']
        if len(direccion) < 10:
            raise forms.ValidationError("La dirección es demasiado corta.")
        return direccion