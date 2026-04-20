from django.db import models

class Cliente(models.Model):
    cliente_id = models.IntegerField(primary_key=True)
    nombre_completo = models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20, null=True, blank=True)
    direccion = models.CharField(max_length=150, null=True, blank=True)
    tipo_documento = models.CharField(max_length=20, null=True, blank=True)
    numero_documento = models.BinaryField(null=True, blank=True)
    fecha_registro = models.DateField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'Clientes'

    def __str__(self):
        return self.nombre_completo