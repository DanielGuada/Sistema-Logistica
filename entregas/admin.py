from django.contrib import admin
from .models import Entrega

@admin.register(Entrega)
class EntregaAdmin(admin.ModelAdmin):
    list_display = ('entrega_id', 'pedido', 'repartidor', 'estado', 'fecha_salida')
