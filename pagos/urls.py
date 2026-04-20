from django.urls import path
from .views import registrar_pago, mis_pagos, pagos_lista

urlpatterns = [
    path('registrar/', registrar_pago, name='pagos_registrar'),
    path('mis/',       mis_pagos,      name='pagos_mis'),
    path('',           pagos_lista,   name='pagos_lista'),
]