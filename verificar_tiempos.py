"""
Script para verificar y corregir los formatos de tiempo en la base de datos
Ejecutar este script desde el shell de Django: python manage.py shell
"""

from turismo.models import Itinerarios
import re
from datetime import time

def verificar_y_corregir_tiempos():
    """
    Verifica y corrige los formatos de tiempo incorrectos en la base de datos
    """
    print("Verificando formatos de tiempo en la base de datos...")
    
    itinerarios = Itinerarios.objects.all()
    problemas_encontrados = []
    
    for itinerario in itinerarios:
        try:
            # Intentar acceder a los campos de tiempo
            horaini = itinerario.horaini
            horafin = itinerario.horafin
            
            # Si llegamos aquí, los formatos son correctos
            print(f"✅ Itinerario {itinerario.iditinerarios} - Día {itinerario.numdia}: Formato correcto")
            
        except Exception as e:
            print(f"❌ Error en itinerario {itinerario.iditinerarios}: {str(e)}")
            problemas_encontrados.append(itinerario)
    
    print(f"\nResumen: {len(problemas_encontrados)} itinerarios con problemas encontrados")
    
    if problemas_encontrados:
        print("\nItinerarios con problemas:")
        for itinerario in problemas_encontrados:
            print(f"- ID: {itinerario.iditinerarios}, Día: {itinerario.numdia}")
    
    return problemas_encontrados

def convertir_formato_tiempo(texto_tiempo):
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
                return converter(match)
            except:
                continue
    
    # Si no coincide con ningún patrón, intentar usar el valor original
    if ':' in texto and len(texto.split(':')) == 2:
        parts = texto.split(':')
        try:
            hora = int(parts[0])
            minuto = int(parts[1])
            if 0 <= hora <= 23 and 0 <= minuto <= 59:
                return f"{hora:02d}:{minuto:02d}"
        except:
            pass
    
    return None

# Ejecutar la verificación
if __name__ == "__main__":
    verificar_y_corregir_tiempos()
