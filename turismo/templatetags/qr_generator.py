# turismo/templatetags/qr_generator.py
from django import template
import qrcode
import base64
from io import BytesIO

register = template.Library()

@register.simple_tag
def generar_qr(data):
    qr = qrcode.make(data)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"
