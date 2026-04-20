from django.db import models

class Vehiculo(models.Model):
    vehiculo_id = models.IntegerField(primary_key=True)
    tipo = models.CharField(max_length=50)
    placa = models.CharField(max_length=20)
    capacidad = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'Vehiculos'

    def __str__(self):
        return f"{self.tipo} - {self.placa}"