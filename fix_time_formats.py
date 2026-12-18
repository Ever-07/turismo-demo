"""
Script para corregir formatos de tiempo incorrectos en la base de datos
Ejecutar con: python manage.py shell < fix_time_formats.py
"""

import os
import django
import re

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sistema.settings')
django.setup()

from turismo.models import Itinerarios
from django.db import transaction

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

def fix_time_formats():
    """
    Corrige los formatos de tiempo incorrectos en la base de datos
    """
    print("🔍 Buscando itinerarios con formatos de tiempo incorrectos...")
    
    # Obtener todos los itinerarios usando consulta raw para evitar errores de formato
    from django.db import connection
    
    with connection.cursor() as cursor:
        cursor.execute("SELECT iditinerarios, numdia, horaini, horafin, actividades, ptencuentro, destino FROM itinerarios")
        rows = cursor.fetchall()
    
    problemas_encontrados = []
    
    for row in rows:
        iditinerarios, numdia, horaini, horafin, actividades, ptencuentro, destino = row
        
        # Verificar si los campos de tiempo necesitan corrección
        horaini_corregida = convert_time_format(horaini)
        horafin_corregida = convert_time_format(horafin)
        
        if horaini_corregida and horaini_corregida != str(horaini):
            problemas_encontrados.append({
                'id': iditinerarios,
                'numdia': numdia,
                'horaini_original': horaini,
                'horaini_corregida': horaini_corregida,
                'horafin_original': horafin,
                'horafin_corregida': horafin_corregida,
                'actividades': actividades,
                'ptencuentro': ptencuentro,
                'destino': destino
            })
        elif horafin_corregida and horafin_corregida != str(horafin):
            problemas_encontrados.append({
                'id': iditinerarios,
                'numdia': numdia,
                'horaini_original': horaini,
                'horaini_corregida': horaini_corregida or horaini,
                'horafin_original': horafin,
                'horafin_corregida': horafin_corregida,
                'actividades': actividades,
                'ptencuentro': ptencuentro,
                'destino': destino
            })
    
    print(f"❌ Se encontraron {len(problemas_encontrados)} itinerarios con problemas de formato")
    
    if problemas_encontrados:
        print("\n📝 Itinerarios que necesitan corrección:")
        for problema in problemas_encontrados:
            print(f"- ID {problema['id']}, Día {problema['numdia']}: {problema['horaini_original']} -> {problema['horaini_corregida']}, {problema['horafin_original']} -> {problema['horafin_corregida']}")
        
        respuesta = input("\n❓ ¿Desea proceder con la corrección? (s/N): ")
        
        if respuesta.lower() in ['s', 'si', 'sí', 'y', 'yes']:
            print("🔧 Aplicando correcciones...")
            
            with transaction.atomic():
                for problema in problemas_encontrados:
                    with connection.cursor() as cursor:
                        cursor.execute("""
                            UPDATE itinerarios 
                            SET horaini = %s, horafin = %s 
                            WHERE iditinerarios = %s
                        """, [
                            problema['horaini_corregida'],
                            problema['horafin_corregida'],
                            problema['id']
                        ])
            
            print("✅ Correcciones aplicadas exitosamente")
        else:
            print("❌ Corrección cancelada")
    else:
        print("✅ No se encontraron problemas de formato de tiempo")

if __name__ == "__main__":
    fix_time_formats()
