from django.contrib import admin
from .models import Vehiculo

@admin.register(Vehiculo)
class VehiculoAdmin(admin.ModelAdmin):
    list_display = ('vehiculo_id', 'tipo', 'placa', 'estado')
    search_fields = ('placa','tipo')