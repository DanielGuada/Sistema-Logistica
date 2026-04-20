from django.urls import path
from .views import factura_pdf

urlpatterns = [
    path("<int:pedido_id>/pdf/", factura_pdf, name="factura_pdf"),
]