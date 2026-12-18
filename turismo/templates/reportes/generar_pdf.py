from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from django.http import FileResponse
from datetime import datetime

def generar_pdf_reporte_ventas(ventas, filtro_descripcion):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elementos = []

    # Estilos
    estilos = getSampleStyleSheet()
    titulo = Paragraph("Wiracocha Perú Travel & Expeditions S.R.L. - Huaraz 2025", estilos["Title"])
    subtitulo = Paragraph(f"Reporte de Ventas Totales - {filtro_descripcion}", estilos["Heading2"])

    elementos.append(titulo)
    elementos.append(subtitulo)
    elementos.append(Spacer(1, 12))

    # Encabezados de tabla
    data = [
        ["Código", "Cliente", "Fecha", "Total", "Descuento", "Restante", "Comprado"]
    ]

    total_general = 0

    for venta in ventas:
        cliente = venta.idreservas.idclientes
        nombre = cliente.idpersonas.nombres if cliente.idpersonas else cliente.idempresas.nomenpresa
        servicios = ", ".join([d.idservicios.nombre for d in venta.detallesventas.all()])
        data.append([
            venta.codigo_venta,
            nombre,
            venta.fechaventa.strftime("%Y-%m-%d"),
            f"S/ {venta.pagofinal:.2f}",
            f"S/ {venta.descuento:.2f}",
            f"S/ {venta.restantepago:.2f}",
            servicios
        ])
        total_general += venta.pagofinal

    # Fila de total
    data.append(["", "", "", f"Total: S/ {total_general:.2f}", "", "", ""])

    # Tabla
    tabla = Table(data, colWidths=[60, 100, 70, 70, 70, 80, 140])
    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (3, 1), (5, -1), 'RIGHT'),
    ]))

    elementos.append(tabla)
    doc.build(elementos)

    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename='reporte_ventas.pdf')
