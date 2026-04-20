from django.contrib import admin, messages
from django import forms
from django.db import connection, transaction
from .models import Repartidor


class RepartidorAdminForm(forms.ModelForm):
    licencia_texto = forms.CharField(
        required=False,
        label="Numero de Licencia",
        help_text="Se cifrará y se guardará"
    )
    token_texto = forms.CharField(
        required=False,
        label="Contraseña para evidencia",
        help_text="Se cifrará y se guardará"
    )

    class Meta:
        model = Repartidor
        fields = "__all__"


@admin.register(Repartidor)
class RepartidorAdmin(admin.ModelAdmin):
    form = RepartidorAdminForm

    list_display = (
        "repartidor_id",
        "nombre_completo",
        "telefono",
        "usuario",
        "estado",
        "licencia_status",
        "contrasena_status",
    )

    search_fields = ("nombre_completo", "usuario", "telefono")
    list_filter = ("estado",)

    readonly_fields = ("licencia_status", "contrasena_status", "licencia_bytes", "contrasena_bytes")

    fields = (
        "repartidor_id",
        "nombre_completo",
        "telefono",
        "usuario",
        "estado",
        "licencia_texto",
        "token_texto",
        "licencia_status",
        "licencia_bytes",
        "contrasena_status",
        "contrasena_bytes",
    )

    def licencia_status(self, obj):
        return "Sí" if obj.licencia_conducir else "No (NULL)"
    licencia_status.short_description = "Licencia"

    def contrasena_status(self, obj):
        return "Sí" if obj.contrasena else "No (NULL)"
    contrasena_status.short_description = "Token/Contraseña"

    def licencia_bytes(self, obj):
        return len(obj.licencia_conducir) if obj.licencia_conducir else 0
    licencia_bytes.short_description = "Licencia (bytes)"

    def contrasena_bytes(self, obj):
        return len(obj.contrasena) if obj.contrasena else 0
    contrasena_bytes.short_description = "Token/Contraseña (bytes)"

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        licencia_texto = (form.cleaned_data.get("licencia_texto") or "").strip()
        token_texto = (form.cleaned_data.get("token_texto") or "").strip()

        if not licencia_texto and not token_texto:
            return

        try:
            with transaction.atomic():
                with connection.cursor() as c:
                    c.execute("OPEN SYMMETRIC KEY SK_Logistica DECRYPTION BY CERTIFICATE CertLogistica;")

                    if licencia_texto:
                        c.execute("""
                            UPDATE Repartidores
                            SET licencia_conducir = EncryptByKey(Key_GUID('SK_Logistica'), %s)
                            WHERE repartidor_id = %s
                        """, [licencia_texto, obj.repartidor_id])

                    if token_texto:
                        c.execute("""
                            UPDATE Repartidores
                            SET contrasena = EncryptByKey(Key_GUID('SK_Logistica'), %s)
                            WHERE repartidor_id = %s
                        """, [token_texto, obj.repartidor_id])

                    c.execute("CLOSE SYMMETRIC KEY SK_Logistica;")

            messages.success(request, "Datos guardados correctamente.")
        except Exception as e:
            messages.error(request, f"No se pudo guardar en BD: {e}")
