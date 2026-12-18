#!/usr/bin/env python
import os
import sys

# Configurar Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sistema.settings')

import django
django.setup()

from turismo.forms import personaForm, colaboradorForm, contratoForm
from turismo.models import TiposDocs, RolesColaboradores, EstadosColaboradores

print("=== PRUEBA DE FORMULARIOS ===")

# Datos de prueba
datos_persona = {
    'nombres': 'Juan',
    'apellido1': 'Pérez',
    'apellido2': 'García',
    'telefono': '987654321',
    'correo': 'juan@email.com',
    'idtipos_docs': '1',  # DNI
    'nrodoc': '12345678'
}

datos_colaborador = {
    'direccion': 'Av. Test 123',
    'idroles': '1',  # Administrador
    'idestados_colaboradores': '1'  # Activo
}

datos_contrato = {
    'fechain': '2024-01-01',
    'fechafin': '2024-12-31',
    'sueldo': '3000.00',
    'condiciones': 'Contrato de prueba'
}

print("\n1. Probando formulario de persona:")
form_persona = personaForm(datos_persona)
print(f"   Válido: {form_persona.is_valid()}")
if not form_persona.is_valid():
    print(f"   Errores: {form_persona.errors}")

print("\n2. Probando formulario de colaborador:")
form_colaborador = colaboradorForm(datos_colaborador)
print(f"   Válido: {form_colaborador.is_valid()}")
if not form_colaborador.is_valid():
    print(f"   Errores: {form_colaborador.errors}")

print("\n3. Probando formulario de contrato:")
form_contrato = contratoForm(datos_contrato)
print(f"   Válido: {form_contrato.is_valid()}")
if not form_contrato.is_valid():
    print(f"   Errores: {form_contrato.errors}")

print("\n=== FIN DE PRUEBA ===")
