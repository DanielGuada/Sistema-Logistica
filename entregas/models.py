from django.db import models
from pedidos.models import Pedido
from repartidores.models import Repartidor
from vehiculos.models import Vehiculo

class Entrega(models.Model):
    entrega_id = models.IntegerField(primary_key=True)
    pedido = models.ForeignKey(Pedido, on_delete=models.DO_NOTHING, db_column='pedido_id')
    repartidor = models.ForeignKey(Repartidor, on_delete=models.DO_NOTHING, db_column='repartidor_id')
    vehiculo = models.ForeignKey(Vehiculo, on_delete=models.DO_NOTHING, db_column='vehiculo_id')
    fecha_salida = models.DateTimeField()
    fecha_entrega = models.DateTimeField(null=True, blank=True)
    estado = models.CharField(max_length=20)
    evidencia_entrega = models.BinaryField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'Entregas'

    def __str__(self):
        return f"Entrega {self.entrega_id}"