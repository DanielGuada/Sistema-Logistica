from django.db import models
from clientes.models import Cliente


class Pedido(models.Model):
    pedido_id = models.IntegerField(primary_key=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.DO_NOTHING, db_column='cliente_id')
    fecha_pedido = models.DateTimeField(null=True, blank=True)
    direccion_entrega = models.CharField(max_length=150)
    estado = models.CharField(max_length=20)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'Pedidos'

    def __str__(self):
        return f"Pedido #{self.pedido_id}"
    

class DetallePedido(models.Model):
    detalle_id = models.IntegerField(primary_key=True)
    pedido = models.ForeignKey(Pedido, on_delete=models.DO_NOTHING, db_column='pedido_id')
    producto = models.CharField(max_length=100)
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'Detalle_Pedidos'

    def __str__(self):
        return self.producto