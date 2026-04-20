from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView, LogoutView
from authapp.views import register_view
from django.conf import settings
from django.conf.urls.static import static
from facturas.views import factura_pdf
from logistica.views import cifrado_demo
from logistica.views import (
    public_home,
    redirect_user,
    admin_dashboard,
    cliente_dashboard,
    repartidor_dashboard,
    reporte_clientes,
    entregas_por_mes,
    ranking_repartidores,
)

urlpatterns = [
    
    path('admin/', admin.site.urls),

    path('', public_home, name='public_home'),
    path('accounts/register/', register_view, name='register'),

    path('accounts/login/',  LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),

    path('redirect/', redirect_user, name='redirect'),

    path('dashboard/admin/',      admin_dashboard,      name='dashboard_admin'),
    path('dashboard/cliente/',    cliente_dashboard,    name='dashboard_cliente'),
    path('dashboard/repartidor/', repartidor_dashboard, name='dashboard_repartidor'),

    path('reportes/clientes/',     reporte_clientes,     name='reporte_clientes'),
    path('reportes/entregas-mes/', entregas_por_mes,     name='reporte_entregas_mes'),
    path('reportes/ranking/',      ranking_repartidores, name='reporte_ranking'),
    path("facturas/", include("facturas.urls")),

    path('clientes/',  include('clientes.urls')),
    path('pedidos/',   include('pedidos.urls')),
    path('entregas/',  include('entregas.urls')),
    path('pagos/',     include('pagos.urls')),
    path('facturas/<int:pedido_id>/pdf/', factura_pdf, name='factura_pdf'),
    path('seguridad/cifrado/', cifrado_demo, name='cifrado_demo'),

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)