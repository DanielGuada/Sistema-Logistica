from django.contrib import admin
from .models import Cliente

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('cliente_id', 'nombre_completo', 'email', 'telefono')
    search_fields = ('nombre_completo', 'email')

