from django.contrib import admin
from .models import Pago

@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ('pago_id', 'pedido', 'metodo_pago', 'monto', 'fecha_pago')
    search_fields = ('pago_id',)