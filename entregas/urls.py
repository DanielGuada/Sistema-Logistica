from django.urls import path
from .views import asignar_entrega, mis_entregas, completar_entrega, detalle_entrega, subir_evidencia

urlpatterns = [
    path('asignar/', asignar_entrega, name='entregas_asignar'),
    path('mis/', mis_entregas, name='entregas_mis'),
    path('completar/<int:entrega_id>/', completar_entrega, name='entregas_completar'),
    path('detalle/<int:entrega_id>/', detalle_entrega, name='entregas_detalle'),
    path('evidencia/<int:entrega_id>/', subir_evidencia, name='entregas_evidencia'),
]