from django.core.management.base import BaseCommand
from django.db import connection, transaction
from turismo.models import Itinerarios
import re

class Command(BaseCommand):
    help = 'Corrige formatos de tiempo incorrectos en los itinerarios'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Solo mostrar los problemas sin aplicar correcciones',
        )

    def handle(self, *args, **options):
        self.stdout.write("🔍 Buscando itinerarios con formatos de tiempo incorrectos...")
        
        # Obtener todos los itinerarios usando consulta raw para evitar errores de formato
        with connection.cursor() as cursor:
            cursor.execute("SELECT iditinerarios, numdia, horaini, horafin, actividades, ptencuentro, destino FROM itinerarios")
            rows = cursor.fetchall()
        
        problemas_encontrados = []
        
        for row in rows:
            iditinerarios, numdia, horaini, horafin, actividades, ptencuentro, destino = row
            
            # Verificar si los campos de tiempo necesitan corrección
            horaini_corregida = self.convert_time_format(horaini)
            horafin_corregida = self.convert_time_format(horafin)
            
            needs_correction = False
            
            if horaini_corregida and horaini_corregida != str(horaini):
                needs_correction = True
            if horafin_corregida and horafin_corregida != str(horafin):
                needs_correction = True
            
            if needs_correction:
                problemas_encontrados.append({
                    'id': iditinerarios,
                    'numdia': numdia,
                    'horaini_original': horaini,
                    'horaini_corregida': horaini_corregida or horaini,
                    'horafin_original': horafin,
                    'horafin_corregida': horafin_corregida or horafin,
                    'actividades': actividades,
                    'ptencuentro': ptencuentro,
                    'destino': destino
                })
        
        self.stdout.write(f"❌ Se encontraron {len(problemas_encontrados)} itinerarios con problemas de formato")
        
        if problemas_encontrados:
            self.stdout.write("\n📝 Itinerarios que necesitan corrección:")
            for problema in problemas_encontrados:
                self.stdout.write(
                    f"- ID {problema['id']}, Día {problema['numdia']}: "
                    f"{problema['horaini_original']} -> {problema['horaini_corregida']}, "
                    f"{problema['horafin_original']} -> {problema['horafin_corregida']}"
                )
            
            if options['dry_run']:
                self.stdout.write(self.style.WARNING("\n🔍 Modo dry-run: No se aplicaron correcciones"))
            else:
                self.stdout.write("\n🔧 Aplicando correcciones...")
                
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
                
                self.stdout.write(self.style.SUCCESS("✅ Correcciones aplicadas exitosamente"))
        else:
            self.stdout.write(self.style.SUCCESS("✅ No se encontraron problemas de formato de tiempo"))

    def convert_time_format(self, texto_tiempo):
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
