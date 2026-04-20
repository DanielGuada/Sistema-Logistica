from django.contrib import admin
from .models import Auditoria, Error

@admin.register(Auditoria)
class AuditoriaAdmin(admin.ModelAdmin):
    list_display = ('audit_id', 'tabla', 'accion', 'registro_id', 'fecha')
    search_fields = ('tabla', 'accion', 'usuario_bd')

@admin.register(Error)
class ErrorAdmin(admin.ModelAdmin):
    list_display = ('error_id', 'mensaje', 'fecha')