from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import connection


def public_home(request):
    if request.user.is_authenticated:
        return redirect('redirect')
    return render(request, 'public/home.html')


@login_required
def redirect_user(request):
    u = request.user
    if u.is_staff or u.is_superuser:
        return redirect('/dashboard/admin/')
    if u.groups.filter(name='Cliente').exists():
        return redirect('/dashboard/cliente/')
    if u.groups.filter(name='Repartidor').exists():
        return redirect('/dashboard/repartidor/')
    return redirect('/')


@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def admin_dashboard(request):
    with connection.cursor() as c:
        c.execute("SELECT COUNT(*) FROM Clientes")
        total_clientes = c.fetchone()[0]

        c.execute("SELECT COUNT(*) FROM Pedidos")
        total_pedidos = c.fetchone()[0]

        c.execute("SELECT COUNT(*) FROM Entregas")
        total_entregas = c.fetchone()[0]

        c.execute("""
            SELECT COUNT(*)
            FROM Pedidos
            WHERE estado IN ('Pendiente','En ruta','En tránsito')
        """)
        pedidos_pendientes = c.fetchone()[0]

        c.execute("""
            SELECT COUNT(*)
            FROM Entregas
            WHERE estado IS NULL OR estado <> 'Entregado'
        """)
        entregas_pendientes = c.fetchone()[0]

        c.execute("""
            SELECT TOP 10 
                p.pedido_id,
                cte.nombre_completo AS cliente,
                p.fecha_pedido,
                p.direccion_entrega,
                p.estado,
                p.total
            FROM Pedidos p
            INNER JOIN Clientes cte ON cte.cliente_id = p.cliente_id
            ORDER BY p.fecha_pedido DESC
        """)
        pedidos_recientes = c.fetchall()

        c.execute("""
            SELECT TOP 5 
                e.entrega_id,
                p.pedido_id,
                r.nombre_completo AS repartidor,
                v.placa,
                e.fecha_salida
            FROM Entregas e
            INNER JOIN Pedidos p      ON p.pedido_id = e.pedido_id
            INNER JOIN Repartidores r ON r.repartidor_id = e.repartidor_id
            INNER JOIN Vehiculos v    ON v.vehiculo_id = e.vehiculo_id
            WHERE e.estado IN ('En tránsito','En ruta')
            ORDER BY e.fecha_salida DESC
        """)
        entregas_transito = c.fetchall()

        c.execute("""
            SELECT TOP 5 pago_id, pedido_id, metodo_pago, monto, fecha_pago
            FROM Pagos
            ORDER BY fecha_pago DESC
        """)
        pagos_recientes = c.fetchall()

    ctx = {
        'clientes': total_clientes,
        'pedidos': pedidos_pendientes,
        'entregas': entregas_pendientes,

        'total_pedidos': total_pedidos,
        'total_entregas': total_entregas,

        'pedidos_recientes': pedidos_recientes,
        'entregas_transito': entregas_transito,
        'pagos_recientes': pagos_recientes,
    }
    return render(request, 'dashboard/admin.html', ctx)


@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def cifrado_demo(request):
    """
    Demostración de cifrado AES-256 (EncryptByKey/DecryptByKey) en el FRONT.
    SOLO LECTURA. No modifica la DB.
    """
    clientes = []
    pagos = []
    repartidores = []
    entregas = []

    with connection.cursor() as c:
        c.execute("OPEN SYMMETRIC KEY SK_Logistica DECRYPTION BY CERTIFICATE CertLogistica;")
        try:
            c.execute("""
                SELECT TOP 10
                    cliente_id,
                    nombre_completo,
                    email,
                    DATALENGTH(numero_documento) AS bytes_cifrados,
                    CONVERT(VARCHAR(200), DecryptByKey(numero_documento)) AS doc_descifrado
                FROM Clientes
                ORDER BY cliente_id DESC;
            """)
            clientes = c.fetchall()

            c.execute("""
                SELECT TOP 10
                    pago_id,
                    pedido_id,
                    metodo_pago,
                    monto,
                    DATALENGTH(referencia_pago) AS bytes_cifrados,
                    CONVERT(VARCHAR(200), DecryptByKey(referencia_pago)) AS ref_descifrada
                FROM Pagos
                ORDER BY pago_id DESC;
            """)
            pagos = c.fetchall()

            c.execute("""
                SELECT TOP 10
                    repartidor_id,
                    nombre_completo,
                    DATALENGTH(licencia_conducir) AS bytes_licencia,
                    CONVERT(VARCHAR(200), DecryptByKey(licencia_conducir)) AS licencia_descifrada
                FROM Repartidores
                ORDER BY repartidor_id DESC;
            """)
            repartidores = c.fetchall()

            c.execute("""
                SELECT TOP 10
                    entrega_id,
                    pedido_id,
                    estado,
                    DATALENGTH(evidencia_entrega) AS bytes_evidencia,
                    CONVERT(NVARCHAR(300), DecryptByKey(evidencia_entrega)) AS evidencia_descifrada
                FROM Entregas
                ORDER BY entrega_id DESC;
            """)
            entregas = c.fetchall()

        finally:
            c.execute("CLOSE SYMMETRIC KEY SK_Logistica;")

    def mask(s, show_last=4):
        if not s:
            return ""
        s = str(s)
        if len(s) <= show_last:
            return "*" * len(s)
        return ("*" * (len(s) - show_last)) + s[-show_last:]

    clientes_mask = [(cid, nom, email, b, mask(doc, 4)) for (cid, nom, email, b, doc) in clientes]
    pagos_mask = [(pid, pedido, metodo, monto, b, mask(ref, 4)) for (pid, pedido, metodo, monto, b, ref) in pagos]
    repartidores_mask = [(rid, nom, b, mask(lic, 3)) for (rid, nom, b, lic) in repartidores]

    entregas_mask = [(eid, ped, est, b, (ev or "")) for (eid, ped, est, b, ev) in entregas]

    return render(request, "reportes/cifrado_demo.html", {
        "clientes": clientes_mask,
        "pagos": pagos_mask,
        "repartidores": repartidores_mask,
        "entregas": entregas_mask,
    })

@login_required
def cliente_dashboard(request):
    if not request.user.groups.filter(name='Cliente').exists():
        return redirect('redirect')

    try:
        from cuentas.models import Perfil
        from clientes.models import Cliente
        perfil, _ = Perfil.objects.get_or_create(user=request.user)

        if perfil.cliente is None:
            if request.user.email:
                cli = Cliente.objects.filter(email=request.user.email).first()
                if cli:
                    perfil.cliente = cli
                    perfil.save()

            if perfil.cliente is None:
                messages.warning(
                    request,
                    "Tu usuario no está vinculado a un Cliente. Pide al admin que te vincule en /admin → Perfiles."
                )
                return render(request, 'dashboard/cliente.html', {
                    'k_pedidos_totales': 0,
                    'k_en_curso': 0,
                    'pedidos_recientes': [],
                    'sin_vinculo': True,
                })

        cli_id = perfil.cliente.cliente_id
        with connection.cursor() as c:
            c.execute("SELECT COUNT(*) FROM Pedidos WHERE cliente_id=%s", [cli_id])
            k_pedidos_totales = c.fetchone()[0]

            c.execute("""
                SELECT COUNT(*) FROM Pedidos 
                WHERE cliente_id=%s AND estado IN ('Pendiente','En ruta','En tránsito')
            """, [cli_id])
            k_en_curso = c.fetchone()[0]

            c.execute("""
                SELECT TOP 10 pedido_id, direccion_entrega, estado, total, fecha_pedido
                FROM Pedidos
                WHERE cliente_id=%s
                ORDER BY fecha_pedido DESC
            """, [cli_id])
            pedidos_recientes = c.fetchall()

        return render(request, 'dashboard/cliente.html', {
            'k_pedidos_totales': k_pedidos_totales,
            'k_en_curso': k_en_curso,
            'pedidos_recientes': pedidos_recientes,
            'sin_vinculo': False,
        })

    except Exception as e:
        messages.error(request, f"Ocurrió un problema al cargar tu panel: {e}")
        return redirect('public_home')


@login_required
def repartidor_dashboard(request):
    if not request.user.groups.filter(name='Repartidor').exists():
        return redirect('/redirect/')

    from cuentas.models import Perfil
    from repartidores.models import Repartidor

    perfil, _ = Perfil.objects.get_or_create(user=request.user)
    if perfil.repartidor is None:
        rep = Repartidor.objects.filter(usuario=request.user.username).first()
        if rep:
            perfil.repartidor = rep
            perfil.save()
        if perfil.repartidor is None:
            messages.warning(request, "Tu usuario no está vinculado a un Repartidor. Pide al admin que te vincule en /admin → Perfiles.")
            return render(request, 'dashboard/repartidor.html', {
                'k_asignadas_hoy': 0,
                'k_en_transito': 0,
                'k_entregadas_mes': 0,
                'pendientes': [],
                'sin_vinculo': True,
            })

    rep_id = perfil.repartidor.repartidor_id
    with connection.cursor() as c:
        c.execute("""
            SELECT COUNT(*) FROM Entregas
            WHERE repartidor_id=%s AND CAST(fecha_salida AS DATE)=CAST(GETDATE() AS DATE)
        """, [rep_id]); k_asignadas_hoy = c.fetchone()[0]

        c.execute("""
            SELECT COUNT(*) FROM Entregas
            WHERE repartidor_id=%s AND estado='En tránsito'
        """, [rep_id]); k_en_transito = c.fetchone()[0]

        c.execute("""
            SELECT COUNT(*) FROM Entregas
            WHERE repartidor_id=%s AND estado='Entregado'
              AND MONTH(fecha_entrega)=MONTH(GETDATE())
              AND YEAR(fecha_entrega)=YEAR(GETDATE())
        """, [rep_id]); k_entregadas_mes = c.fetchone()[0]

        c.execute("""
            SELECT entrega_id, pedido_id, estado, fecha_salida, fecha_entrega
            FROM Entregas
            WHERE repartidor_id=%s AND (estado IS NULL OR estado <> 'Entregado')
            ORDER BY fecha_salida DESC
        """, [rep_id]); pendientes = c.fetchall()

    return render(request, 'dashboard/repartidor.html', {
        'k_asignadas_hoy': k_asignadas_hoy,
        'k_en_transito': k_en_transito,
        'k_entregadas_mes': k_entregadas_mes,
        'pendientes': pendientes,
        'sin_vinculo': False,
    })




@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def reporte_clientes(request):
    """
    CASE: Clasificación de clientes por frecuencia de pedidos.
    """
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                c.cliente_id,
                c.nombre_completo,
                COUNT(p.pedido_id) AS total_pedidos,
                CASE 
                    WHEN COUNT(p.pedido_id) >= 20 THEN 'VIP'
                    WHEN COUNT(p.pedido_id) >= 10 THEN 'Frecuente'
                    WHEN COUNT(p.pedido_id) >= 1  THEN 'Ocasional'
                    ELSE 'Sin pedidos'
                END AS categoria
            FROM Clientes c
            LEFT JOIN Pedidos p ON p.cliente_id = c.cliente_id
            GROUP BY c.cliente_id, c.nombre_completo
            ORDER BY total_pedidos DESC;
        """)
        rows = cursor.fetchall()

    return render(request, "reportes/clientes_frecuentes.html", {"clientes": rows})


@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def ranking_repartidores(request):
    """
    RANK: Repartidores con más entregas (ranking descendente).
    """
    with connection.cursor() as cursor:
        cursor.execute("""
            WITH t AS (
                SELECT 
                    r.repartidor_id,
                    r.nombre_completo,
                    COUNT(e.entrega_id) AS total_entregas
                FROM Repartidores r
                LEFT JOIN Entregas e ON e.repartidor_id = r.repartidor_id
                GROUP BY r.repartidor_id, r.nombre_completo
            )
            SELECT repartidor_id, nombre_completo, total_entregas,
                   RANK() OVER (ORDER BY total_entregas DESC) AS posicion
            FROM t
            ORDER BY total_entregas DESC, nombre_completo ASC;
        """)
        rows = cursor.fetchall()

    return render(request, "reportes/ranking_repartidores.html", {"ranking": rows})


@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def entregas_por_mes(request):
    """
    PIVOT: Cantidad de entregas por mes usando la VIEW en DB:
    dbo.vw_Pivot_Entregas_Por_Mes (basada en fecha_entrega).
    """
    meses = ["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                nombre_completo,
                Ene, Feb, Mar, Abr, May, Jun, Jul, Ago, Sep, Oct, Nov, Dic
            FROM dbo.vw_Pivot_Entregas_Por_Mes
            ORDER BY nombre_completo;
        """)
        data = cursor.fetchall()

    rows = []
    totales_por_mes = [0] * 12

    for r in data:
        nombre = r[0]
        vals = [int(x or 0) for x in r[1:13]]
        rows.append([nombre] + vals)
        for i in range(12):
            totales_por_mes[i] += vals[i]

    return render(request, "reportes/entregas_mes.html", {
        "rows": rows,
        "meses": meses,
        "totales_por_mes": totales_por_mes
    })