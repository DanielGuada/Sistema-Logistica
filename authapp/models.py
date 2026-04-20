from django.db import models

class Auditoria(models.Model):
    audit_id = models.AutoField(primary_key=True)
    tabla = models.CharField(max_length=50)
    accion = models.CharField(max_length=20)
    registro_id = models.IntegerField()
    fecha = models.DateTimeField()
    usuario_bd = models.CharField(max_length=50)
    detalle = models.TextField()

    class Meta:
        managed = False
        db_table = 'Auditoria'

class Error(models.Model):
    error_id = models.AutoField(primary_key=True)
    mensaje = models.TextField()
    fecha = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'Errores'