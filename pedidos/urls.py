from . import views
from .views import crear_pedido
from django.urls import path
from .views import crear_pedido, mis_pedidos

urlpatterns = [
    path('crear/', crear_pedido, name='pedidos_crear'),
    path('mis/', mis_pedidos, name='pedidos_mis'),
    path('cliente/', views.pedidos_cliente, name='pedidos_cliente'),

]