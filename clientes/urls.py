from django.urls import path
from .views import registrar_cliente

urlpatterns = [
    path('registrar/', registrar_cliente),
    path('registrar/', registrar_cliente, name='clientes_registrar'),
]