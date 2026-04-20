from django import forms

TIPOS_DOC = (
    ('INE', 'INE'),
    ('PASAPORTE', 'Pasaporte'),
    ('RFC', 'RFC'),
)

class RegistroClienteForm(forms.Form):
    nombre_completo   = forms.CharField(max_length=100)
    email             = forms.EmailField(max_length=100)
    telefono          = forms.CharField(max_length=20, required=False)
    direccion         = forms.CharField(max_length=150, required=False)
    tipo_documento    = forms.ChoiceField(choices=TIPOS_DOC)
    numero_documento  = forms.CharField(max_length=200)
    password1         = forms.CharField(widget=forms.PasswordInput, label='Contraseña')
    password2         = forms.CharField(widget=forms.PasswordInput, label='Confirmar contraseña')
    def clean(self):
        data = super().clean()
        if data.get('password1') != data.get('password2'):
            self.add_error('password2', 'Las contraseñas no coinciden.')
        return data
