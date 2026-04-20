from django.db import models
from django.contrib.auth.models import User
from clientes.models import Cliente
from repartidores.models import Repartidor

class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    cliente = models.ForeignKey(Cliente, null=True, blank=True, on_delete=models.SET_NULL)
    repartidor = models.ForeignKey(Repartidor, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.user.username