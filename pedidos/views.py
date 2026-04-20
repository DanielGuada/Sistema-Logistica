from django.shortcuts import render, redirect
from django.db import connection, transaction
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test

from .forms import PedidoForm
from cuentas.models import Perfil

try:
    from cuentas.decorators import rol_cliente, rol_admin
except Exception:
    def rol_cliente(view_func):
        def _wrap(request, *args, **kwargs):
            u = request.user
            if u.is_authenticated and u.groups.filter(name='Cliente').exists():
                return view_func(request, *args, **kwargs)
            return redirect('/accounts/login/')
        return _wrap

    def rol_admin(view_func):
        def _wrap(request, *args, **kwargs):
            u = request.user
            if u.is_authenticated and (u.is_staff or u.is_superuser):
                return view_func(request, *args, **kwargs)
            return redirect('/accounts/login/')
        return _wrap


@login_required
@rol_admin
def crear_pedido(request):
    if request.method == "POST":
        form = PedidoForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            cliente_id = getattr(d['cliente'], 'cliente_id', d['cliente'])
            direccion  = d['direccion_entrega']
            total      = d['total']

            try:
                with transaction.atomic():
                    with connection.cursor() as cursor:
                        cursor.execute("""
                            SET NOCOUNT ON;
                            EXEC dbo.sp_generar_pedido
                                 @cliente_id = %s,
                                 @direccion  = %s,
                                 @total      = %s;
                        """, [cliente_id, direccion, total])

                messages.success(request, "Pedido creado correctamente.")
                return redirect('dashboard_admin')
            except Exception as e:
                form.add_error(None, f"Error al crear el pedido: {e}")
    else:
        form = PedidoForm()

    return render(request, "pedidos/crear.html", {"form": form})


@login_required
def pedidos_cliente(request):
    perfil, _ = Perfil.objects.get_or_create(user=request.user)
    if not getattr(perfil, 'cliente', None):
        messages.warning(request, "Tu usuario no está vinculado a un Cliente. Pide al admin que te vincule en /admin → Perfiles.")
        return render(request, "pedidos/mis_pedidos.html", {"pedidos": []})

    cliente_id = perfil.cliente.cliente_id

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT pedido_id, fecha_pedido, estado, total
            FROM Pedidos
            WHERE cliente_id = %s
            ORDER BY fecha_pedido DESC
        """, [cliente_id])
        pedidos = cursor.fetchall()

    return render(request, "pedidos/mis_pedidos.html", {"pedidos": pedidos})


@login_required
@rol_cliente
def mis_pedidos(request):
    perfil, _ = Perfil.objects.get_or_create(user=request.user)
    if not getattr(perfil, 'cliente', None):
        messages.warning(request, "Tu usuario no está vinculado a un Cliente. Pide al admin que te vincule en /admin → Perfiles.")
        return render(request, "pedidos/mis_pedidos.html", {"pedidos": []})

    cliente_id = perfil.cliente.cliente_id

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT pedido_id, fecha_pedido, estado, total
            FROM Pedidos
            WHERE cliente_id = %s
            ORDER BY fecha_pedido DESC
        """, [cliente_id])
        pedidos = cursor.fetchall()

    return render(request, "pedidos/mis_pedidos.html", {"pedidos": pedidos})