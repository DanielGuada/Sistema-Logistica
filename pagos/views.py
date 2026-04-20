from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import connection, transaction
from cuentas.models import Perfil

@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def pagos_lista(request):
    q      = request.GET.get('q', '').strip()
    desde  = request.GET.get('desde', '').strip()
    hasta  = request.GET.get('hasta', '').strip()

    where = []
    params = []

    if q:
        where.append("p.pedido_id = %s")
        params.append(q)

    if desde:
        where.append("p.fecha_pago >= %s")
        params.append(desde)

    if hasta:
        where.append("p.fecha_pago <= %s")
        params.append(hasta)

    where_sql = ("WHERE " + " AND ".join(where)) if where else ""

    sql = f"""
        SELECT TOP 50 
            p.pago_id, p.pedido_id, p.metodo_pago, p.monto, p.fecha_pago
        FROM Pagos p
        {where_sql}
        ORDER BY p.pago_id DESC
    """

    with connection.cursor() as c:
        c.execute(sql, params)
        pagos = c.fetchall()

    ctx = {"pagos": pagos, "q": q, "desde": desde, "hasta": hasta}
    return render(request, "pagos/lista.html", ctx)


@login_required
def mis_pagos(request):
    perfil, _ = Perfil.objects.get_or_create(user=request.user)
    if not getattr(perfil, 'cliente', None):
        messages.warning(
            request,
            "Tu usuario no está vinculado a un Cliente. Pide al admin que te vincule en /admin → Perfiles."
        )
        return render(request, "pagos/mis.html", {"pagos": []})

    cli_id = perfil.cliente.cliente_id

    with connection.cursor() as c:
        c.execute("""
            SELECT TOP 50 
                pg.pago_id,
                pg.pedido_id,
                pg.metodo_pago,
                pg.monto,
                pg.fecha_pago
            FROM Pagos pg
            INNER JOIN Pedidos ped ON ped.pedido_id = pg.pedido_id
            WHERE ped.cliente_id = %s
            ORDER BY pg.pago_id DESC
        """, [cli_id])
        pagos = c.fetchall()

    return render(request, "pagos/mis.html", {"pagos": pagos})

@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def registrar_pago(request):
    if request.method == 'POST':
        pedido_id  = request.POST.get('pedido_id')
        metodo     = request.POST.get('metodo_pago')
        monto      = request.POST.get('monto')
        referencia = request.POST.get('referencia')

        try:
            with transaction.atomic():
                with connection.cursor() as c:
                    c.execute("OPEN SYMMETRIC KEY SK_Logistica DECRYPTION BY CERTIFICATE CertLogistica;")
                    c.execute("""
                        INSERT INTO Pagos (pago_id, pedido_id, metodo_pago, monto, referencia_pago)
                        VALUES (NEXT VALUE FOR seq_pagos, %s, %s, %s, EncryptByKey(Key_GUID('SK_Logistica'), %s))
                    """, [pedido_id, metodo, monto, referencia])
                    c.execute("CLOSE SYMMETRIC KEY SK_Logistica;")
            messages.success(request, "Pago registrado (cifrado) correctamente.")
            return redirect('dashboard_admin')
        except Exception as e:
            messages.error(request, f"Error al registrar el pago: {e}")

    with connection.cursor() as c:
        c.execute("SELECT pedido_id FROM Pedidos WHERE estado='Entregado' ORDER BY pedido_id DESC;")
        pedidos = c.fetchall()
    return render(request, "pagos/registrar_pago.html", {"pedidos": pedidos})