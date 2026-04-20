from django.db import models
from pedidos.models import Pedido

class Pago(models.Model):
    pago_id = models.IntegerField(primary_key=True)
    pedido = models.ForeignKey(Pedido, on_delete=models.DO_NOTHING, db_column='pedido_id')
    fecha_pago = models.DateField()
    metodo_pago = models.CharField(max_length=30)
    referencia_pago = models.BinaryField(null=True, blank=True)
    monto = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'Pagos'

    def __str__(self):
        return f"Pago {self.pago_id}"