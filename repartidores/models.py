from django.db import models

class Repartidor(models.Model):
    repartidor_id = models.IntegerField(primary_key=True)
    nombre_completo = models.CharField(max_length=100)
    licencia_conducir = models.BinaryField(null=True, blank=True)
    telefono = models.CharField(max_length=20, null=True, blank=True)
    usuario = models.CharField(max_length=50, null=True, blank=True)
    contrasena = models.BinaryField(null=True, blank=True)
    estado = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'Repartidores'

    def __str__(self):
        return self.nombre_completo