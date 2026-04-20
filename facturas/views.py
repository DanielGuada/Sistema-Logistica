from django.http import HttpResponse, Http404
from django.contrib.auth.decorators import login_required
from django.db import connection
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.lib import colors

@login_required
def factura_pdf(request, pedido_id: int):
    """
    Factura interna (PDF) del pedido.
    - Admin/Staff: puede ver cualquier pedido.
    - Cliente: solo puede ver pedidos propios.
    """
    es_admin = request.user.is_staff or request.user.is_superuser

    if not es_admin:
        
        from cuentas.models import Perfil
        perfil, _ = Perfil.objects.get_or_create(user=request.user)
        if not getattr(perfil, "cliente", None):
            raise Http404("No autorizado")

        cli_id = perfil.cliente.cliente_id
        with connection.cursor() as c:
            c.execute("SELECT cliente_id FROM Pedidos WHERE pedido_id=%s", [pedido_id])
            row = c.fetchone()
        if not row or row[0] != cli_id:
            raise Http404("No autorizado")

    
    with connection.cursor() as c:
        c.execute("""
            SELECT TOP 1
                p.pedido_id, p.fecha_pedido, p.direccion_entrega, p.estado, p.total,
                cte.nombre_completo, cte.email, cte.telefono
            FROM Pedidos p
            INNER JOIN Clientes cte ON cte.cliente_id = p.cliente_id
            WHERE p.pedido_id = %s
        """, [pedido_id])
        pedido = c.fetchone()

    if not pedido:
        raise Http404("Pedido no encontrado")

    (pid, fecha_pedido, dir_entrega, estado_pedido, total,
     cliente_nombre, cliente_email, cliente_tel) = pedido

    
    with connection.cursor() as c:
        c.execute("""
            SELECT TOP 1 pago_id, fecha_pago, metodo_pago, monto
            FROM Pagos
            WHERE pedido_id = %s
            ORDER BY fecha_pago DESC
        """, [pedido_id])
        pago = c.fetchone()

    
    with connection.cursor() as c:
        c.execute("""
            SELECT TOP 1 entrega_id, estado, fecha_salida, fecha_entrega
            FROM Entregas
            WHERE pedido_id = %s
            ORDER BY fecha_salida DESC
        """, [pedido_id])
        entrega = c.fetchone()

    
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="Factura_PTP_{pedido_id}.pdf"'

    pdf = canvas.Canvas(response, pagesize=LETTER)
    width, height = LETTER

    pdf.setFillColor(colors.HexColor("#0B1220"))
    pdf.rect(0, height - 1.0*inch, width, 1.0*inch, stroke=0, fill=1)
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(0.7*inch, height - 0.65*inch, "Point to Point")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(0.7*inch, height - 0.85*inch, "Factura interna (no fiscal)")

    pdf.setFillColor(colors.black)
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(0.7*inch, height - 1.35*inch, f"Folio: PTP-{pid}")

    y = height - 1.75*inch

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(0.7*inch, y, "Cliente:")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(1.8*inch, y, cliente_nombre)
    y -= 0.22*inch
    pdf.drawString(0.7*inch, y, f"Email: {cliente_email}")
    y -= 0.22*inch
    pdf.drawString(0.7*inch, y, f"Tel: {cliente_tel or '—'}")

    y -= 0.35*inch
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(0.7*inch, y, "Pedido:")
    pdf.setFont("Helvetica", 11)
    y -= 0.22*inch
    pdf.drawString(0.7*inch, y, f"Fecha pedido: {fecha_pedido}")
    y -= 0.22*inch
    pdf.drawString(0.7*inch, y, f"Dirección entrega: {dir_entrega or '—'}")
    y -= 0.22*inch
    pdf.drawString(0.7*inch, y, f"Estado pedido: {estado_pedido}")

    y -= 0.35*inch
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(0.7*inch, y, "Entrega:")
    pdf.setFont("Helvetica", 11)
    y -= 0.22*inch
    if entrega:
        ent_id, est_ent, f_sal, f_ent = entrega
        pdf.drawString(0.7*inch, y, f"ID entrega: {ent_id} | Estado: {est_ent}")
        y -= 0.22*inch
        pdf.drawString(0.7*inch, y, f"Salida: {f_sal or '—'} | Entrega: {f_ent or '—'}")
    else:
        pdf.drawString(0.7*inch, y, "Sin entrega registrada.")

    y -= 0.35*inch
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(0.7*inch, y, "Pago:")
    pdf.setFont("Helvetica", 11)
    y -= 0.22*inch
    if pago:
        pago_id, fecha_pago, metodo_pago, monto = pago
        pdf.drawString(0.7*inch, y, f"Pago ID: {pago_id} | Fecha: {fecha_pago} | Método: {metodo_pago}")
        y -= 0.22*inch
        pdf.drawString(0.7*inch, y, f"Monto pagado: ${monto}")
    else:
        pdf.drawString(0.7*inch, y, "Sin pago registrado.")

    y -= 0.45*inch
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(0.7*inch, y, f"TOTAL: ${total}")

    pdf.setFont("Helvetica", 9)
    pdf.setFillColor(colors.gray)
    pdf.drawString(0.7*inch, 0.5*inch, "Documento interno generado por Point to Point. No sustituye un CFDI del SAT.")

    pdf.showPage()
    pdf.save()
    return response
