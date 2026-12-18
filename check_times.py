import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sistema.settings')
django.setup()

from turismo.models import Itinerarios

print('Verificando formatos de tiempo en la base de datos...')

try:
    itinerarios = Itinerarios.objects.all()
    print(f'Total de itinerarios: {itinerarios.count()}')

    for itinerario in itinerarios[:5]:  # Solo los primeros 5 para no saturar
        try:
            horaini = itinerario.horaini
            horafin = itinerario.horafin
            print(f'✅ Itinerario {itinerario.iditinerarios} - Día {itinerario.numdia}: {horaini} - {horafin}')
        except Exception as e:
            print(f'❌ Error en itinerario {itinerario.iditinerarios}: {str(e)}')
            
except Exception as e:
    print(f'Error general: {e}')
