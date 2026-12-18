#!/usr/bin/env python
import os
import sys

# Configurar Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sistema.settings')

import django
django.setup()

from turismo.models import RolesColaboradores, EstadosColaboradores, TiposDocs

print("=== VERIFICACIÓN DE DATOS ===")

print("\n1. Roles de Colaboradores:")
roles = RolesColaboradores.objects.all()
if roles:
    for rol in roles:
        print(f"  - ID: {rol.idroles}, Nombre: {rol.nomroles}")
else:
    print("  ⚠️ No hay roles registrados")

print("\n2. Estados de Colaboradores:")
estados = EstadosColaboradores.objects.all()
if estados:
    for estado in estados:
        print(f"  - ID: {estado.idestados_colaboradores}, Nombre: {estado.nomtipo}")
else:
    print("  ⚠️ No hay estados registrados")

print("\n3. Tipos de Documentos:")
tipos_docs = TiposDocs.objects.all()
if tipos_docs:
    for tipo in tipos_docs:
        print(f"  - ID: {tipo.idtipos_docs}, Nombre: {tipo.nombre_doc}")
else:
    print("  ⚠️ No hay tipos de documentos registrados")

print("\n=== FIN DE VERIFICACIÓN ===")
