from django import forms
from .models import Cliente

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nombre_completo', 'email', 'telefono', 'direccion', 'tipo_documento']

    def clean_email(self):
        email = self.cleaned_data['email']
        if Cliente.objects.filter(email=email).exists():
            raise forms.ValidationError("Este correo ya está registrado.")
        return email
    
def clean_numero_documento(self):
    numero = self.cleaned_data.get('numero_documento')
    if not numero:
        raise forms.ValidationError("Debe agregar un documento de identidad.")
    return numero