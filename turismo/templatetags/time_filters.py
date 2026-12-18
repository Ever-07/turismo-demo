from django import template
from datetime import time
import re

register = template.Library()

@register.filter
def safe_time_format(value, format_string="H:i"):
    """
    Filtro seguro para formatear tiempo que maneja formatos incorrectos
    """
    if not value:
        return ""
    
    # Si es un objeto time válido, formatearlo normalmente
    if isinstance(value, time):
        from django.template.defaultfilters import time as time_filter
        return time_filter(value, format_string)
    
    # Si es string, intentar convertirlo
    if isinstance(value, str):
        converted_time = convert_time_format(value)
        if converted_time:
            return converted_time
    
    # Si no se puede convertir, retornar el valor original
    return str(value)

def convert_time_format(texto_tiempo):
    """
    Convierte formatos de tiempo como "6 a.m." a "06:00"
    """
    if not texto_tiempo:
        return None
    
    texto = str(texto_tiempo).lower().strip()
    
    # Patrones comunes de tiempo
    patterns = [
        (r'(\d{1,2})\s*a\.?m\.?', lambda m: f"{int(m.group(1)):02d}:00"),
        (r'(\d{1,2})\s*p\.?m\.?', lambda m: f"{int(m.group(1)) + 12 if int(m.group(1)) != 12 else 12:02d}:00"),
        (r'(\d{1,2}):(\d{2})\s*a\.?m\.?', lambda m: f"{int(m.group(1)):02d}:{m.group(2)}"),
        (r'(\d{1,2}):(\d{2})\s*p\.?m\.?', lambda m: f"{int(m.group(1)) + 12 if int(m.group(1)) != 12 else 12:02d}:{m.group(2)}"),
        (r'(\d{1,2}):(\d{2})', lambda m: f"{int(m.group(1)):02d}:{m.group(2)}"),
    ]
    
    for pattern, converter in patterns:
        match = re.match(pattern, texto)
        if match:
            try:
                converted = converter(match)
                # Validar que el tiempo convertido sea válido
                parts = converted.split(':')
                hora = int(parts[0])
                minuto = int(parts[1])
                if 0 <= hora <= 23 and 0 <= minuto <= 59:
                    return converted
            except:
                continue
    
    return None
