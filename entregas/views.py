from django.shortcuts import render, redirect
from django.db import connection, transaction, DatabaseError
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import EntregaForm
from cuentas.models import Perfil
from cuentas.decorators import rol_repartidor, rol_admin
import os, time
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile



@login_required
@rol_admin
def asignar_entrega(request):
    if request.method == "POST":
        form = EntregaForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            try:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO Entregas (pedido_id, repartidor_id, vehiculo_id)
                        VALUES (%s, %s, %s)
                    """, [
                        d['pedido'].pedido_id,
                        d['repartidor'].repartidor_id,
                        d['vehiculo'].vehiculo_id
                    ])
                messages.success(request, "Entrega asignada correctamente.")
                return redirect('dashboard_admin')
            except DatabaseError as e:
                messages.error(request, f"No se pudo asignar la entrega: {e}")
    else:
        form = EntregaForm()

    return render(request, "entregas/asignar.html", {"form": form})


@login_required
@rol_repartidor
def mis_entregas(request):
    perfil, _ = Perfil.objects.get_or_create(user=request.user)
    if not getattr(perfil, 'repartidor', None):
        messages.warning(request, "Tu usuario no está vinculado a un repartidor. Pide al admin que te vincule en /admin → Perfiles.")
        return redirect('dashboard_repartidor')

    rep = perfil.repartidor

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT entrega_id, pedido_id, estado, fecha_salida, fecha_entrega
            FROM Entregas
            WHERE repartidor_id = %s
            ORDER BY fecha_salida DESC
        """, [rep.repartidor_id])
        entregas = cursor.fetchall()

    return render(request, "entregas/mis_entregas.html", {"entregas": entregas})


@login_required
@rol_repartidor
@require_POST
def completar_entrega(request, entrega_id: int):
    """
    Marca la entrega como 'Entregado' y pone fecha_entrega = GETDATE()
    SOLO si ya existe evidencia_entrega (no NULL).
    El trigger en BD actualizará el Pedido a 'Entregado' y Auditoría registrará el UPDATE.
    """
    perfil, _ = Perfil.objects.get_or_create(user=request.user)
    if not getattr(perfil, 'repartidor', None):
        messages.warning(request, "Tu usuario no está vinculado a un repartidor. Pide al admin que te vincule en /admin → Perfiles.")
        return redirect('dashboard_repartidor')

    rep_id = perfil.repartidor.repartidor_id

    
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT evidencia_entrega, estado
            FROM Entregas
            WHERE entrega_id = %s AND repartidor_id = %s
        """, [entrega_id, rep_id])
        row = cursor.fetchone()

    if not row:
        messages.warning(request, "No se encontró la entrega o no te pertenece.")
        return redirect('entregas_detalle', entrega_id=entrega_id)

    evidencia, estado_actual = row[0], row[1]

    if estado_actual == 'Entregado':
        messages.info(request, "La entrega ya estaba marcada como Entregada.")
        return redirect('entregas_detalle', entrega_id=entrega_id)

    if evidencia is None:
        messages.warning(request, "No puedes completar la entrega sin evidencia. Primero sube un archivo.")
        return redirect('entregas_detalle', entrega_id=entrega_id)

    
    with connection.cursor() as cursor:
        cursor.execute("""
            UPDATE Entregas
               SET estado = 'Entregado',
                   fecha_entrega = GETDATE()
             WHERE entrega_id = %s
               AND repartidor_id = %s
               AND (estado IS NULL OR estado <> 'Entregado');
        """, [entrega_id, rep_id])
        updated = cursor.rowcount or 0

    if updated > 0:
        messages.success(request, f"Entrega {entrega_id} marcada como Entregada.")
    else:
        messages.warning(request, "No se pudo completar (¿ya estaba entregada o no es tuya?).")

    return redirect('entregas_detalle', entrega_id=entrega_id)


@login_required
@rol_repartidor
def detalle_entrega(request, entrega_id: int):
    perfil, _ = Perfil.objects.get_or_create(user=request.user)
    if not getattr(perfil, 'repartidor', None):
        messages.warning(request, "No estás vinculado a un repartidor.")
        return redirect('dashboard_repartidor')

    rep_id = perfil.repartidor.repartidor_id

    with connection.cursor() as c:
        c.execute("""
            SELECT TOP 1
                e.entrega_id,
                e.pedido_id,
                e.estado,
                e.fecha_salida,
                e.fecha_entrega,
                p.direccion_entrega,
                p.estado AS estado_pedido,
                cli.nombre_completo AS cliente,
                cli.email,
                DATALENGTH(e.evidencia_entrega) AS evidencia_bytes
            FROM Entregas e
            INNER JOIN Pedidos p ON p.pedido_id = e.pedido_id
            INNER JOIN Clientes cli ON cli.cliente_id = p.cliente_id
            WHERE e.entrega_id = %s AND e.repartidor_id = %s
        """, [entrega_id, rep_id])
        row = c.fetchone()

    if not row:
        messages.warning(request, "No se encontró la entrega o no te pertenece.")
        return redirect('dashboard_repartidor')

    ctx = {
        'e': row,
        'puede_marcar': (row[2] != 'Entregado'),
        'evidencia_bytes': row[9],  
    }
    return render(request, "entregas/detalle.html", ctx)


@login_required
@rol_repartidor
@require_POST
def subir_evidencia(request, entrega_id: int):
    perfil, _ = Perfil.objects.get_or_create(user=request.user)
    if not getattr(perfil, 'repartidor', None):
        messages.warning(request, "No estás vinculado a un repartidor.")
        return redirect('dashboard_repartidor')

    rep_id = perfil.repartidor.repartidor_id
    f = request.FILES.get('evidencia')

    if not f:
        messages.warning(request, "No se envió archivo de evidencia.")
        return redirect('entregas_detalle', entrega_id=entrega_id)

    if f.size > 5 * 1024 * 1024:
        messages.warning(request, "El archivo supera 5 MB.")
        return redirect('entregas_detalle', entrega_id=entrega_id)

    ext = os.path.splitext(f.name)[1].lower() or ".jpg"
    filename = f"evidencias/entrega_{entrega_id}_{int(time.time())}{ext}"
    saved_path = default_storage.save(filename, ContentFile(f.read()))

    try:
        with transaction.atomic():
            with connection.cursor() as c:
                c.execute("OPEN SYMMETRIC KEY SK_Logistica DECRYPTION BY CERTIFICATE CertLogistica;")
                try:
                    c.execute("""
                        UPDATE Entregas
                           SET evidencia_entrega = EncryptByKey(
                               Key_GUID('SK_Logistica'),
                               CONVERT(VARBINARY(8000), %s)
                           )
                         WHERE entrega_id = %s
                           AND repartidor_id = %s;
                    """, [saved_path, entrega_id, rep_id])
                    updated = c.rowcount or 0
                finally:
                    c.execute("CLOSE SYMMETRIC KEY SK_Logistica;")

        if updated > 0:
            messages.success(request, "Evidencia guardada correctamente.")
        else:
            messages.warning(request, "No se pudo guardar la evidencia (¿no es tu entrega?).")

    except Exception as e:
        messages.error(request, f"No se pudo guardar la evidencia: {e}")

    return redirect('entregas_detalle', entrega_id=entrega_id)