from django import forms
from .models import Entrega

class EntregaForm(forms.ModelForm):
    class Meta:
        model = Entrega
        fields = ['pedido', 'repartidor', 'vehiculo']
        labels = {
            'pedido': 'Pedido (Pendiente)',
            'repartidor': 'Repartidor (Activo)',
            'vehiculo': 'Vehículo (Disponible)',
        }
        widgets = {
            'pedido': forms.Select(attrs={'class': 'form-select'}),
            'repartidor': forms.Select(attrs={'class': 'form-select'}),
            'vehiculo': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from pedidos.models import Pedido
        from repartidores.models import Repartidor
        from vehiculos.models import Vehiculo

        self.fields['pedido'].queryset = Pedido.objects.filter(estado='Pendiente')
        self.fields['repartidor'].queryset = Repartidor.objects.filter(estado='Activo')
        self.fields['vehiculo'].queryset = Vehiculo.objects.filter(estado='Disponible')

    def clean_repartidor(self):
        repartidor = self.cleaned_data['repartidor']
        if repartidor.estado != "Activo":
            raise forms.ValidationError("Este repartidor NO está disponible.")
        return repartidor

    def clean_vehiculo(self):
        vehiculo = self.cleaned_data['vehiculo']
        if vehiculo.estado != "Disponible":
            raise forms.ValidationError("Este vehículo NO está disponible.")
        return vehiculo