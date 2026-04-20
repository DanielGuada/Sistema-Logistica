from django.contrib import admin
from .models import Pedido
from .models import DetallePedido


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('pedido_id', 'cliente', 'estado', 'fecha_pedido')
    search_fields = ('pedido_id', 'cliente__nombre_completo')


@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):
    list_display = ('detalle_id', 'pedido', 'producto', 'cantidad', 'subtotal')