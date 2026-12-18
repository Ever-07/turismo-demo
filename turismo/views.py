from django.db import connection, transaction
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import *
from .forms import *
from django import forms
from django.db.models import Q
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.utils import timezone
from functools import wraps
import traceback
from django.conf import settings
from reportlab.lib import colors
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Table, TableStyle
import os
from django.contrib.sites.shortcuts import get_current_site
import qrcode
from django.http import JsonResponse
from reportlab.lib import colors
from io import BytesIO
from .models import Ventas  # Asegúrate de importar tu modelo Ventas
from django.db.models import Sum
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
# Decoradores personalizados para autenticación y roles
def login_required_custom(view_func):
    """
    Decorador personalizado para verificar autenticación
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get('usuario_autenticado', False):
            messages.warning(request, "⚠️ Debes iniciar sesión para acceder a esta página.")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper

def role_required(allowed_roles):
    """
    Decorador para verificar roles específicos
    allowed_roles: lista de roles permitidos ['admin', 'empleado', etc.]
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.session.get('usuario_autenticado', False):
                messages.warning(request, "⚠️ Debes iniciar sesión para acceder a esta página.")
                return redirect('login')
            
            nombre_rol = request.session.get('nombre_rol', '').lower()
            if nombre_rol not in [role.lower() for role in allowed_roles]:
                messages.error(request, "❌ No tienes permisos para acceder a esta página.")
                return redirect('inicio')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

def generar_codigo_venta():
    """
    Genera un código único para la venta en formato: VENTA-YYYY-NNN
    donde YYYY es el año actual y NNN es un número secuencial de 3 dígitos
    """
    from datetime import datetime
    año_actual = datetime.now().year
    
    # Obtener el último código de venta del año actual
    ultimo = Ventas.objects.filter(
        codigo_venta__startswith=f"VENTA-{año_actual}-"
    ).order_by('-idventas').first()
    
    if ultimo:
        # Extraer el número secuencial del último código
        try:
            ultimo_numero = int(ultimo.codigo_venta.split('-')[-1])
            numero = ultimo_numero + 1
        except (ValueError, IndexError):
            numero = 1
    else:
        numero = 1
    
    # Generar código con formato VENTA-YYYY-NNN
    codigo = f"VENTA-{año_actual}-{str(numero).zfill(3)}"
    
    # Verificar que el código no exista (por seguridad)
    while Ventas.objects.filter(codigo_venta=codigo).exists():
        numero += 1
        codigo = f"VENTA-{año_actual}-{str(numero).zfill(3)}"
    
    return codigo


def verificar_credenciales_usuario(usuario, contrasena, rol_id=None):
    """
    Verifica las credenciales del usuario usando AES_DECRYPT y opcionalmente el rol
    """
    with connection.cursor() as cursor:
        try:
            # Consulta base para verificar usuario y contraseña desencriptada
            query = """
                SELECT u.idusuarios, u.nomusuario, u.idcolaboradores_id,
                       c.idroles_id, r.nomroles,
                       p.nombres, p.apellido1, p.apellido2,
                       AES_DECRYPT(u.contra, 'pass') AS contraseña_descifrada
                FROM usuarios u
                INNER JOIN colaboradores c ON u.idcolaboradores_id = c.idcolaboradores
                INNER JOIN roles_colaboradores r ON c.idroles_id = r.idroles
                INNER JOIN personas p ON c.idpersonas_id = p.idpersonas
                WHERE u.nomusuario = %s
            """
            
            # Si se proporciona rol_id, agregarlo a la consulta
            params = [usuario]
            if rol_id:
                query += " AND c.idroles_id = %s"
                params.append(rol_id)
            
            cursor.execute(query, params)
            filas = cursor.fetchall()

            # La contraseña se compara en Python (funciona igual en MySQL y SQLite)
            result = None
            for fila in filas:
                descifrada = fila[8]
                if isinstance(descifrada, (bytes, bytearray, memoryview)):
                    descifrada = bytes(descifrada).decode('utf-8', errors='ignore')
                if descifrada == contrasena:
                    result = fila
                    break

            if result:
                apellidos = f"{result[6]}"
                if result[7]:  # Si hay apellido2
                    apellidos += f" {result[7]}"
                
                return {
                    'id_usuario': result[0],
                    'nombre_usuario': result[1],
                    'id_colaborador': result[2],
                    'id_rol': result[3],
                    'nombre_rol': result[4],
                    'nombres': result[5],
                    'apellidos': apellidos,
                    'autenticado': True
                }
            else:
                return {'autenticado': False}
                
        except Exception as e:
            print(f"Error en verificación de credenciales: {e}")
            return {'autenticado': False}

def login(request):
    # Obtener todos los roles disponibles para el combo
    roles = RolesColaboradores.objects.all()
    
    if request.method == 'POST':
        usuario = request.POST.get('username')
        contra = request.POST.get('password')
        rol_seleccionado = request.POST.get('rol')

        # Validar que todos los campos estén presentes
        if not usuario or not contra or not rol_seleccionado:
            messages.error(request, "❌ Todos los campos son obligatorios.")
            return render(request, 'usuarios/login.html', {'roles': roles})

        # Verificar credenciales incluyendo el rol
        resultado_auth = verificar_credenciales_usuario(usuario, contra, rol_seleccionado)
        
        if resultado_auth['autenticado']:
            # Guardar datos del usuario en la sesión
            request.session['usuario_autenticado'] = True
            request.session['id_usuario'] = resultado_auth['id_usuario']
            request.session['nombre_usuario'] = resultado_auth['nombre_usuario']
            request.session['id_colaborador'] = resultado_auth['id_colaborador']
            request.session['id_rol'] = resultado_auth['id_rol']
            request.session['nombre_rol'] = resultado_auth['nombre_rol']
            request.session['nombres_completos'] = f"{resultado_auth['nombres']} {resultado_auth['apellidos']}"
            
            # Mensaje de bienvenida personalizado
            messages.success(request, f"🎉 ¡Bienvenido {resultado_auth['nombres']}! Has iniciado sesión como {resultado_auth['nombre_rol']}.")
            
            # Redirigir según el rol
            nombre_rol_lower = resultado_auth['nombre_rol'].lower()
            if 'administrador' in nombre_rol_lower or 'admin' in nombre_rol_lower:
                return redirect('inicio')  # Panel de administrador
            elif 'empleado' in nombre_rol_lower or 'colaborador' in nombre_rol_lower:
                return redirect('inicio')  # Panel de empleado
            elif 'cliente' in nombre_rol_lower or 'usuario' in nombre_rol_lower:
                return redirect('inicio')  # Panel de cliente
            else:
                return redirect('inicio')  # Panel por defecto
                
        else:
            # Error más específico dependiendo de si falló por credenciales o por rol
            messages.error(request, "❌ Usuario, contraseña o rol incorrectos. Verifica tus credenciales.")

    return render(request, 'usuarios/login.html', {
        'roles': roles
    })

def usuarios(request):
    consulta = request.GET.get('q', '')

    usuarios = Usuarios.objects.select_related(
        'idcolaboradores__idpersonas',
        'idcolaboradores__idroles',
        'idcolaboradores__idestados_colaboradores'
    )

    if consulta:
        usuarios = usuarios.filter(
            Q(nomusuario__icontains=consulta) |
            Q(idcolaboradores__idpersonas__nombres__icontains=consulta) |
            Q(idcolaboradores__idpersonas__apellido1__icontains=consulta) |
            Q(idcolaboradores__idroles__nomroles__icontains=consulta)
        )

    return render(request, 'usuarios/vistausuarios.html', {
        'usuarios': usuarios,
        'consulta': consulta
    })

def crear_usuario(request):
    if request.method == 'POST':
        form_usuario = usuarioForm(request.POST, request.FILES)
        contra = request.POST.get('contra')
        confirmar_contra = request.POST.get('confirmar_contra')
        
        # Validar contraseñas
        if contra != confirmar_contra:
            messages.error(request, "❌ Las contraseñas no coinciden.")
        elif len(contra) < 6:
            messages.error(request, "❌ La contraseña debe tener al menos 6 caracteres.")
        elif form_usuario.is_valid():
            # Verificar que el colaborador no tenga ya un usuario asignado
            colaborador_id = form_usuario.cleaned_data['idcolaboradores'].idcolaboradores
            usuario_existente = Usuarios.objects.filter(idcolaboradores_id=colaborador_id).first()
            
            if usuario_existente:
                messages.error(request, "❌ El colaborador seleccionado ya tiene un usuario asignado.")
            else:
                # Crear usuario usando consulta SQL directa con AES_ENCRYPT (como en la BD)
                
                # Obtener los datos del formulario
                nomusuario = form_usuario.cleaned_data['nomusuario']
                idcolaboradores = form_usuario.cleaned_data['idcolaboradores'].idcolaboradores
                foto = form_usuario.cleaned_data.get('foto')
                
                try:
                    with connection.cursor() as cursor:
                        # Insertar usuario con contraseña encriptada usando AES_ENCRYPT con clave 'pass'
                        if foto:
                            cursor.execute(
                                "INSERT INTO usuarios(nomusuario, contra, idcolaboradores_id, foto) VALUES (%s, AES_ENCRYPT(%s, 'pass'), %s, %s)",
                                [nomusuario, contra, idcolaboradores, foto.name]
                            )
                        else:
                            cursor.execute(
                                "INSERT INTO usuarios(nomusuario, contra, idcolaboradores_id) VALUES (%s, AES_ENCRYPT(%s, 'pass'), %s)",
                                [nomusuario, contra, idcolaboradores]
                            )
                    
                    # Si hay foto, manejarla usando Django
                    if foto:
                        # Obtener el usuario recién creado para asociar la foto
                        usuario_creado = Usuarios.objects.get(nomusuario=nomusuario)
                        usuario_creado.foto = foto
                        usuario_creado.save()
                    
                    messages.success(request, "✅ Usuario creado correctamente.")
                    return redirect('usuarios')
                    
                except Exception as e:
                    messages.error(request, f"❌ Error al crear usuario: {str(e)}")
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        form_usuario = usuarioForm()
    
    # Filtrar colaboradores activos sin usuario asignado
    colaboradores_con_usuario = Usuarios.objects.values_list('idcolaboradores', flat=True)
    colaboradores_sin_usuario = Colaboradores.objects.select_related(
        'idpersonas', 'idroles', 'idestados_colaboradores'
    ).filter(
        idestados_colaboradores__nomtipo='Activo'
    ).exclude(
        idcolaboradores__in=colaboradores_con_usuario
    )
    
    # Personalizar el queryset del campo colaborador
    form_usuario.fields['idcolaboradores'].queryset = colaboradores_sin_usuario

    return render(request, 'usuarios/crearusuario.html', {
        'form_usuario': form_usuario
    })

@login_required_custom
def editar_usuario(request, idusuarios):
    usuario = get_object_or_404(Usuarios, pk=idusuarios)
    
    if request.method == 'POST':
        form_usuario = usuarioForm(request.POST, request.FILES, instance=usuario)
        contra = request.POST.get('contra', '').strip()
        confirmar_contra = request.POST.get('confirmar_contra', '').strip()
        
        # Validar contraseñas solo si se proporcionaron
        if contra and confirmar_contra:
            if contra != confirmar_contra:
                messages.error(request, "❌ Las contraseñas no coinciden.")
                return render(request, 'usuarios/editar_usuario.html', {'form_usuario': form_usuario, 'usuario': usuario})
            elif len(contra) < 6:
                messages.error(request, "❌ La contraseña debe tener al menos 6 caracteres.")
                return render(request, 'usuarios/editar_usuario.html', {'form_usuario': form_usuario, 'usuario': usuario})
        
        if form_usuario.is_valid():
            try:
                # Actualizar usuario
                usuario_actualizado = form_usuario.save(commit=False)
                
                # Si se proporcionó nueva contraseña, actualizarla con encriptación
                if contra:
                    with connection.cursor() as cursor:
                        cursor.execute(
                            "UPDATE usuarios SET contra = AES_ENCRYPT(%s, 'pass') WHERE idusuarios = %s",
                            [contra, idusuarios]
                        )
                
                # Guardar otros cambios
                usuario_actualizado.save()
                
                messages.success(request, "✅ Usuario actualizado correctamente.")
                return redirect('usuarios')
                
            except Exception as e:
                messages.error(request, f"❌ Error al actualizar usuario: {str(e)}")
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        form_usuario = usuarioForm(instance=usuario)
    
    # Filtrar colaboradores activos
    colaboradores_activos = Colaboradores.objects.select_related(
        'idpersonas', 'idroles', 'idestados_colaboradores'
    ).filter(
        idestados_colaboradores__nomtipo='Activo'
    )
    
    # Personalizar el queryset del campo colaborador
    form_usuario.fields['idcolaboradores'].queryset = colaboradores_activos

    return render(request, 'usuarios/editar_usuario.html', {
        'form_usuario': form_usuario,
        'usuario': usuario
    })

@login_required_custom
def dar_baja_usuario(request, idusuarios):
    try:
        usuario = get_object_or_404(Usuarios, pk=idusuarios)
        colaborador = usuario.idcolaboradores
        
        # Cambiar estado del colaborador a Inactivo
        estado_inactivo = EstadosColaboradores.objects.get(nomtipo='Inactivo')
        colaborador.idestados_colaboradores = estado_inactivo
        colaborador.save()
        
        messages.success(request, "🔕 Usuario dado de baja correctamente.")
    except EstadosColaboradores.DoesNotExist:
        messages.error(request, "❌ No se encontró el estado 'Inactivo' en el sistema.")
    except Exception as e:
        messages.error(request, f"❌ Error al dar de baja al usuario: {str(e)}")
    
    return redirect('usuarios')

@login_required_custom
def miperfil(request):
    # Obtener información del usuario autenticado desde la sesión
    id_colaborador = request.session.get('id_colaborador')
    
    if not id_colaborador:
        messages.error(request, "❌ No se pudo obtener la información del perfil.")
        return redirect('login')
    
    try:
        # Obtener datos completos del colaborador
        colaborador = Colaboradores.objects.select_related(
            'idpersonas__idtipos_docs',
            'idroles',
            'idestados_colaboradores'
        ).get(idcolaboradores=id_colaborador)
        
        # Obtener usuario asociado
        usuario = Usuarios.objects.get(idcolaboradores=colaborador)
        
        # Obtener contrato actual
        contrato = Contratos.objects.filter(idcolaboradores=colaborador).order_by('-fechain').first()
        
        if request.method == 'POST':
            action = request.POST.get('action', 'editar_perfil')
            
            if action == 'cambiar_foto':
                return manejar_cambio_foto(request, usuario)
            elif action == 'cambiar_password':
                return manejar_cambio_password(request, usuario)
            elif action == 'editar_perfil':
                return manejar_editar_perfil(request, colaborador)
        
        # Contar estadísticas básicas
        ventas_realizadas = Ventas.objects.filter(idcolaboradores=colaborador).count()
        reservas_gestionadas = Reservas.objects.count()  # Se puede filtrar por colaborador si hay relación
        
        context = {
            'colaborador': colaborador,
            'usuario': usuario,
            'contrato': contrato,
            'estadisticas': {
                'ventas_realizadas': ventas_realizadas,
                'reservas_gestionadas': reservas_gestionadas,
                'experiencia_años': calcular_experiencia(contrato.fechain) if contrato else 0,
            }
        }
        
        return render(request, 'usuarios/miperfil.html', context)
        
    except (Colaboradores.DoesNotExist, Usuarios.DoesNotExist):
        messages.error(request, "❌ No se encontró información del perfil.")
        return redirect('inicio')

def manejar_cambio_foto(request, usuario):
    """Maneja el cambio de foto de perfil"""
    try:
        foto = request.FILES.get('foto')
        if foto:
            # Eliminar foto anterior si existe
            if usuario.foto:
                usuario.foto.delete()
            
            usuario.foto = foto
            usuario.save()
            messages.success(request, "✅ Foto de perfil actualizada correctamente.")
        else:
            messages.error(request, "❌ No se seleccionó ninguna foto.")
    except Exception as e:
        messages.error(request, f"❌ Error al cambiar la foto: {str(e)}")
    
    # Determinar dónde redirigir basado en el referer
    redirect_url = 'mi_perfil'
    if 'cambiar-foto' in request.META.get('HTTP_REFERER', ''):
        redirect_url = 'cambiar_foto_pagina'
    
    return redirect(redirect_url)

def manejar_cambio_password(request, usuario):
    """Maneja el cambio de contraseña"""
    try:
        password_actual = request.POST.get('password_actual')
        password_nueva = request.POST.get('password_nueva')
        password_confirmar = request.POST.get('password_confirmar')
        
        # Validaciones
        if not all([password_actual, password_nueva, password_confirmar]):
            messages.error(request, "❌ Todos los campos son obligatorios.")
            return redirect('mi_perfil')
        
        if password_nueva != password_confirmar:
            messages.error(request, "❌ Las contraseñas nuevas no coinciden.")
            return redirect('mi_perfil')
        
        if len(password_nueva) < 6:
            messages.error(request, "❌ La nueva contraseña debe tener al menos 6 caracteres.")
            return redirect('mi_perfil')
        
        # Verificar contraseña actual
        resultado = verificar_credenciales_usuario(usuario.nomusuario, password_actual)
        if not resultado['autenticado']:
            messages.error(request, "❌ La contraseña actual es incorrecta.")
            return redirect('mi_perfil')
        
        # Cambiar contraseña usando AES_ENCRYPT
        with connection.cursor() as cursor:
            cursor.execute(
                "UPDATE usuarios SET contra = AES_ENCRYPT(%s, 'pass') WHERE idusuarios = %s",
                [password_nueva, usuario.idusuarios]
            )
        
        messages.success(request, "✅ Contraseña cambiada correctamente.")
        
    except Exception as e:
        messages.error(request, f"❌ Error al cambiar la contraseña: {str(e)}")
    
    # Determinar dónde redirigir basado en el referer
    redirect_url = 'mi_perfil'
    if 'cambiar-password' in request.META.get('HTTP_REFERER', ''):
        redirect_url = 'cambiar_password_pagina'
    
    return redirect(redirect_url)

def manejar_editar_perfil(request, colaborador):
    """Maneja la edición de información personal"""
    try:
        # Obtener datos del formulario
        nombres = request.POST.get('nombres', '').strip()
        apellido1 = request.POST.get('apellido1', '').strip()
        apellido2 = request.POST.get('apellido2', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        correo = request.POST.get('correo', '').strip()
        direccion = request.POST.get('direccion', '').strip()
        
        # Validaciones básicas
        if not all([nombres, apellido1, telefono, correo, direccion]):
            messages.error(request, "❌ Los campos obligatorios no pueden estar vacíos.")
            return redirect('mi_perfil')
        
        # Actualizar información personal
        persona = colaborador.idpersonas
        persona.nombres = nombres
        persona.apellido1 = apellido1
        persona.apellido2 = apellido2 if apellido2 else None
        persona.telefono = telefono
        persona.correo = correo
        persona.save()
        
        # Actualizar dirección del colaborador
        colaborador.direccion = direccion
        colaborador.save()
        
        messages.success(request, "✅ Información personal actualizada correctamente.")
        
    except Exception as e:
        messages.error(request, f"❌ Error al actualizar la información: {str(e)}")
    
    return redirect('mi_perfil')

def calcular_experiencia(fecha_inicio):
    """Calcula años de experiencia desde la fecha de inicio"""
    from datetime import date
    if not fecha_inicio:
        return 0
    
    hoy = date.today()
    años = hoy.year - fecha_inicio.year
    
    # Ajustar si aún no ha pasado el cumpleaños de contrato este año
    if hoy.month < fecha_inicio.month or (hoy.month == fecha_inicio.month and hoy.day < fecha_inicio.day):
        años -= 1
    
    return max(0, años)

@login_required_custom
def inicio(request):
    from django.db.models import Count, Sum, Avg
    from datetime import datetime, timedelta
    
    # Obtener información del usuario autenticado para mostrar en el dashboard
    usuario_info = {
        'nombre_usuario': request.session.get('nombre_usuario', ''),
        'nombres_completos': request.session.get('nombres_completos', ''),
        'nombre_rol': request.session.get('nombre_rol', ''),
        'id_rol': request.session.get('id_rol', ''),
    }
    
    # Estadísticas generales del sistema
    total_clientes = Clientes.objects.count()
    total_paquetes = Paquetes.objects.count()
    total_colaboradores = Colaboradores.objects.count()
    total_transportes = Transportes.objects.count()
    
    # Estadísticas de reservas
    total_reservas = Reservas.objects.count()
    reservas_activas = Reservas.objects.filter(
        idestados_reservas__nomestado__in=['Confirmada', 'Pendiente']
    ).count()
    
    # Estadísticas de ventas
    total_ventas = Ventas.objects.count()
    ingresos_totales = Ventas.objects.aggregate(
        total=Sum('pagofinal')
    )['total'] or 0
    
    # Estadísticas del mes actual
    mes_actual = datetime.now().replace(day=1)
    reservas_mes = Reservas.objects.filter(
        fechareser__gte=mes_actual
    ).count()
    
    ventas_mes = Ventas.objects.filter(
        fechaventa__gte=mes_actual
    ).count()
    
    ingresos_mes = Ventas.objects.filter(
        fechaventa__gte=mes_actual
    ).aggregate(
        total=Sum('pagofinal')
    )['total'] or 0
    
    # Paquetes más populares (con más reservas)
    paquetes_populares = Paquetes.objects.annotate(
        total_reservas=Count('reservas')
    ).order_by('-total_reservas')[:5]
    
    # Estados de reservas
    estados_reservas = EstadosReservas.objects.annotate(
        total=Count('reservas')
    ).order_by('-total')
    
    # Reservas próximas (en los próximos 7 días)
    fecha_limite = datetime.now().date() + timedelta(days=7)
    reservas_proximas = Reservas.objects.filter(
        fechaviaje__lte=fecha_limite,
        fechaviaje__gte=datetime.now().date()
    ).order_by('fechaviaje')[:5]
    
    # Transportes disponibles
    transportes_disponibles = Transportes.objects.filter(
        idestados_trasportes__nomesta='Disponible'
    ).count()
    
    # Servicios con bajo stock
    servicios_bajo_stock = Servicios.objects.filter(
        stock__lt=10
    ).order_by('stock')[:5]
    
    context = {
        'usuario': usuario_info,
        'estadisticas': {
            'total_clientes': total_clientes,
            'total_paquetes': total_paquetes,
            'total_colaboradores': total_colaboradores,
            'total_transportes': total_transportes,
            'total_reservas': total_reservas,
            'reservas_activas': reservas_activas,
            'total_ventas': total_ventas,
            'ingresos_totales': ingresos_totales,
            'reservas_mes': reservas_mes,
            'ventas_mes': ventas_mes,
            'ingresos_mes': ingresos_mes,
            'transportes_disponibles': transportes_disponibles,
        },
        'paquetes_populares': paquetes_populares,
        'estados_reservas': estados_reservas,
        'reservas_proximas': reservas_proximas,
        'servicios_bajo_stock': servicios_bajo_stock,
    }
    return render(request, 'inicio.html', context)

def trabajadores(request):
    # Obtener el parámetro de búsqueda
    busqueda = request.GET.get('busqueda', '')
    
    # Filtrar colaboradores basado en la búsqueda
    colaboradores = Colaboradores.objects.select_related('idpersonas', 'idroles', 'idestados_colaboradores').all()
    
    if busqueda:
        colaboradores = colaboradores.filter(
            Q(idpersonas__nombres__icontains=busqueda) |
            Q(idpersonas__apellido1__icontains=busqueda) |
            Q(idpersonas__apellido2__icontains=busqueda) |
            Q(idpersonas__nrodoc__icontains=busqueda) |
            Q(idpersonas__correo__icontains=busqueda) |
            Q(direccion__icontains=busqueda) |
            Q(idroles__nomroles__icontains=busqueda) |
            Q(idestados_colaboradores__nomtipo__icontains=busqueda)
        )
    
    context = {
        'colaboradores': colaboradores,
        'busqueda': busqueda
    }
    return render(request, 'colaboradores/vista.html', context)

from django.contrib import messages

from django.contrib import messages

def buscar_persona_ajax(request):
    """Vista AJAX para buscar persona sin refrescar la página"""
    if request.method == 'POST':
        import json
        
        tipo_doc = request.POST.get('idtipos_docs')
        nro_doc = request.POST.get('nrodoc', '').strip()
        
        if tipo_doc and nro_doc:
            try:
                persona = Personas.objects.get(
                    idtipos_docs=tipo_doc, 
                    nrodoc=nro_doc
                )
                
                # Verificar si la persona ya es colaborador
                if Colaboradores.objects.filter(idpersonas=persona).exists():
                    return JsonResponse({
                        'encontrada': False,
                        'error': f"La persona {persona.nombres} {persona.apellido1} ya está registrada como colaborador."
                    })
                
                # Persona encontrada y no es colaborador
                return JsonResponse({
                    'encontrada': True,
                    'datos': {
                        'nombres': persona.nombres,
                        'apellido1': persona.apellido1,
                        'apellido2': persona.apellido2 or '',
                        'telefono': persona.telefono,
                        'correo': persona.correo,
                        'idtipos_docs': persona.idtipos_docs.idtipos_docs,
                        'nrodoc': persona.nrodoc
                    },
                    'mensaje': f"Persona encontrada: {persona.nombres} {persona.apellido1}"
                })
                
            except Personas.DoesNotExist:
                return JsonResponse({
                    'encontrada': False,
                    'mensaje': 'Persona no encontrada en la base de datos.'
                })
        
        return JsonResponse({
            'encontrada': False,
            'error': 'Datos incompletos para la búsqueda.'
        })
    
    return JsonResponse({'error': 'Método no permitido'}, status=405)

def crear_trabajador(request):
    persona_existente = None
    
    if request.method == 'POST':
        # Procesamiento normal del formulario (guardar colaborador)
        tipo_doc = request.POST.get('idtipos_docs')
        nro_doc = request.POST.get('nrodoc', '').strip()
        persona = None
        
        if not tipo_doc or not nro_doc:
            messages.error(request, "❌ Debe seleccionar el tipo de documento e ingresar el número.")
            form_persona = personaForm(request.POST)
            form_colaborador = colaboradorForm(request.POST)
            form_contrato = contratoForm(request.POST)
        else:
            # Verificar si la persona ya existe
            persona_existente_check = Personas.objects.filter(
                idtipos_docs=tipo_doc, 
                nrodoc=nro_doc
            ).first()
            
            if persona_existente_check:
                # Verificar si ya es colaborador
                if Colaboradores.objects.filter(idpersonas=persona_existente_check).exists():
                    messages.error(request, f"❌ La persona con documento {nro_doc} ya está registrada como colaborador.")
                    form_persona = personaForm(request.POST)
                    form_persona.add_error('nrodoc', 'Esta persona ya está registrada como colaborador.')
                    form_colaborador = colaboradorForm(request.POST)
                    form_contrato = contratoForm(request.POST)
                    persona = None
                else:
                    # Usar la persona existente - NO validar formulario de persona
                    persona = persona_existente_check
                    form_persona = personaForm(instance=persona)
                    form_colaborador = colaboradorForm(request.POST)
                    form_contrato = contratoForm(request.POST)
                    messages.info(request, f"ℹ️ Usando datos de persona existente: {persona.nombres} {persona.apellido1}")
            else:
                # Crear nueva persona - validar formulario
                form_persona = personaForm(request.POST)
                form_colaborador = colaboradorForm(request.POST)
                form_contrato = contratoForm(request.POST)
                
                if form_persona.is_valid():
                    try:
                        persona = form_persona.save()
                        messages.info(request, "ℹ️ Nueva persona registrada correctamente.")
                    except Exception as e:
                        persona = None
                        messages.error(request, f"❌ Error al guardar persona: {str(e)}")
                else:
                    persona = None
                    # Mostrar errores específicos del formulario de persona
                    messages.error(request, "❌ Errores en el formulario de persona:")
                    for field, errors in form_persona.errors.items():
                        for error in errors:
                            messages.error(request, f"   • {field}: {error}")
            
            # Solo continuar si tenemos una persona válida
            if persona:
                # Validar formulario de colaborador
                if form_colaborador.is_valid():
                    try:
                        # Crear colaborador
                        colaborador = form_colaborador.save(commit=False)
                        colaborador.idpersonas = persona
                        colaborador.save()

                        # Validar y crear contrato
                        if form_contrato.is_valid():
                            try:
                                contrato = form_contrato.save(commit=False)
                                contrato.idcolaboradores = colaborador
                                contrato.save()
                                
                                messages.success(request, f"✅ Colaborador {persona.nombres} {persona.apellido1} registrado correctamente.")
                                return redirect('trabajadores')
                            except Exception as e:
                                # Si falla el contrato, eliminar el colaborador creado
                                colaborador.delete()
                                messages.error(request, f"❌ Error al guardar contrato: {str(e)}")
                        else:
                            # Si falla el contrato, eliminar el colaborador creado
                            colaborador.delete()
                            # Mostrar errores específicos del formulario de contrato
                            messages.error(request, "❌ Errores en el formulario de contrato:")
                            for field, errors in form_contrato.errors.items():
                                for error in errors:
                                    messages.error(request, f"   • {field}: {error}")
                    except Exception as e:
                        messages.error(request, f"❌ Error al guardar colaborador: {str(e)}")
                else:
                    # Mostrar errores específicos del formulario de colaborador
                    messages.error(request, "❌ Errores en el formulario de colaborador:")
                    for field, errors in form_colaborador.errors.items():
                        for error in errors:
                            messages.error(request, f"   • {field}: {error}")
    else:
        # GET request - formularios vacíos
        form_persona = personaForm()
        form_colaborador = colaboradorForm()
        form_contrato = contratoForm()

    # Obtener tipos de documentos para el selector
    tipos_docs = TiposDocs.objects.all()
        
    return render(request, 'colaboradores/crear.html', {
        'form_persona': form_persona,
        'form_colaborador': form_colaborador,
        'form_contrato': form_contrato,
        'tipos_docs': tipos_docs,
        'persona_existente': persona_existente,
    })

def editar_trabajador(request, idcolaboradores):
    """
    Vista para editar un colaborador existente con sus datos personales y contrato.
    """
    try:
        # Obtener objetos relacionados
        colaborador = get_object_or_404(Colaboradores.objects.select_related('idpersonas'), pk=idcolaboradores)
        persona = colaborador.idpersonas
        contrato = Contratos.objects.filter(idcolaboradores=colaborador).first()

        if request.method == 'POST':
            # Crear formularios con datos POST
            form_persona = personaForm(request.POST, instance=persona)
            form_colaborador = colaboradorForm(request.POST, instance=colaborador)
            form_contrato = contratoForm(request.POST, instance=contrato) if contrato else contratoForm(request.POST)

            # Debug: Imprimir datos recibidos
            print(f"🔍 Editando colaborador {idcolaboradores}")
            print(f"📝 Datos POST: {request.POST}")

            # Validar todos los formularios
            persona_valida = form_persona.is_valid()
            colaborador_valido = form_colaborador.is_valid()
            contrato_valido = form_contrato.is_valid()

            print(f"✅ Validaciones - Persona: {persona_valida}, Colaborador: {colaborador_valido}, Contrato: {contrato_valido}")

            # Mostrar errores específicos para debug
            if not persona_valida:
                print(f"❌ Errores persona: {form_persona.errors}")
            if not colaborador_valido:
                print(f"❌ Errores colaborador: {form_colaborador.errors}")
            if not contrato_valido:
                print(f"❌ Errores contrato: {form_contrato.errors}")

            if persona_valida and colaborador_valido and contrato_valido:
                try:
                    with transaction.atomic():
                        # Guardar persona
                        persona_actualizada = form_persona.save()
                        print(f"✅ Persona actualizada: {persona_actualizada}")
                        
                        # Guardar colaborador (la relación con persona ya existe)
                        colaborador_actualizado = form_colaborador.save(commit=False)
                        colaborador_actualizado.idpersonas = persona_actualizada
                        colaborador_actualizado.save()
                        print(f"✅ Colaborador actualizado: {colaborador_actualizado}")
                        
                        # Guardar o crear contrato
                        contrato_actualizado = form_contrato.save(commit=False)
                        contrato_actualizado.idcolaboradores = colaborador_actualizado
                        contrato_actualizado.save()
                        print(f"✅ Contrato actualizado: {contrato_actualizado}")
                        
                        messages.success(request, f"✅ Datos del colaborador {persona_actualizada.nombres} {persona_actualizada.apellido1} actualizados correctamente.")
                        return redirect('trabajadores')
                        
                except Exception as e:
                    print(f"❌ Error en transacción: {str(e)}")
                    messages.error(request, f"❌ Error al actualizar el colaborador: {str(e)}")
            else:
                # Agregar mensajes de error detallados
                error_count = 0
                
                if not persona_valida:
                    messages.error(request, "❌ Errores en datos personales:")
                    for field, errors in form_persona.errors.items():
                        for error in errors:
                            error_count += 1
                            field_label = form_persona.fields[field].label if field in form_persona.fields else field
                            messages.error(request, f"   • {field_label}: {error}")
                
                if not colaborador_valido:
                    messages.error(request, "❌ Errores en datos del colaborador:")
                    for field, errors in form_colaborador.errors.items():
                        for error in errors:
                            error_count += 1
                            field_label = form_colaborador.fields[field].label if field in form_colaborador.fields else field
                            messages.error(request, f"   • {field_label}: {error}")
                
                if not contrato_valido:
                    messages.error(request, "❌ Errores en datos del contrato:")
                    for field, errors in form_contrato.errors.items():
                        for error in errors:
                            error_count += 1
                            field_label = form_contrato.fields[field].label if field in form_contrato.fields else field
                            messages.error(request, f"   • {field_label}: {error}")
                
                messages.warning(request, f"⚠️ Se encontraron {error_count} errores en el formulario. Por favor, revise y corrija los campos marcados.")

        else:
            # GET request - formularios con datos existentes
            form_persona = personaForm(instance=persona)
            form_colaborador = colaboradorForm(instance=colaborador)
            form_contrato = contratoForm(instance=contrato) if contrato else contratoForm()

        # Contexto para el template
        context = {
            'form_persona': form_persona,
            'form_colaborador': form_colaborador,
            'form_contrato': form_contrato,
            'colaborador': colaborador,
            'persona': persona,
            'contrato': contrato,
            'is_editing': True
        }
        return render(request, 'colaboradores/editar.html', context)
        
    except Colaboradores.DoesNotExist:
        messages.error(request, "❌ El colaborador solicitado no existe.")
        return redirect('trabajadores')
    except Exception as e:
        print(f"❌ Error inesperado en editar_trabajador: {str(e)}")
        import traceback
        traceback.print_exc()
        messages.error(request, f"❌ Error inesperado al cargar el colaborador: {str(e)}")
        return redirect('trabajadores')

def dar_baja_trabajador(request, idcolaboradores):
    colaborador = Colaboradores.objects.get(pk=idcolaboradores)
    estado_baja = EstadosColaboradores.objects.get(nomtipo='Inactivo')  # o 'Retirado', según tu data
    colaborador.idestados_colaboradores = estado_baja
    colaborador.save()
    messages.success(request, "🔕 Colaborador dado de baja correctamente.")
    return redirect('trabajadores')

def clientes(request):
    consulta = request.GET.get('q', '').strip()

    clientes = Clientes.objects.select_related(
        'idpersonas',
        'idempresas',
        'idempresas__idrazonsocial',
        'idtipos_clientes'
    ).all()

    if consulta:
        clientes = clientes.filter(
            Q(idpersonas__nombres__icontains=consulta) |
            Q(idpersonas__apellido1__icontains=consulta) |
            Q(idpersonas__apellido2__icontains=consulta) |
            Q(idpersonas__nrodoc__icontains=consulta) |
            Q(idempresas__nomenpresa__icontains=consulta) |
            Q(idempresas__ruc__icontains=consulta) 
        )

    context = {
        'clientes': clientes,
        'consulta': consulta
    }
    return render(request, 'clientes/vistacliente.html', context)

def crear_cliente(request):
    tipo_url = request.GET.get('tipo', '')

    if request.method == 'POST':
        tipo_cliente = request.POST.get('tipo_cliente', 'Natural')

        # Preparar formularios según tipo
        form_persona = personaForm(request.POST) if tipo_cliente == 'Natural' else personaForm()
        form_empresa = empresaForm(request.POST) if tipo_cliente == 'Jurídico' else empresaForm()

        # Preparar data del cliente
        data_cliente = request.POST.copy()
        try:
            tipo = TiposClientes.objects.get(nombretip=tipo_cliente)
            data_cliente['idtipos_clientes'] = tipo.idtipos_clientes
        except TiposClientes.DoesNotExist:
            messages.error(request, "❌ Tipo de cliente no válido.")
            return redirect('crear_cliente')  # O manejarlo como prefieras

        form_cliente = clienteForm(data_cliente)

        # Ocultar campos que no debe editar el usuario
        for campo in ['idpersonas', 'idempresas', 'idtipos_clientes']:
            if campo in form_cliente.fields:
                form_cliente.fields[campo].widget = forms.HiddenInput()

        # Validar y guardar
        if form_cliente.is_valid():
            cliente = form_cliente.save(commit=False)

            if tipo_cliente == 'Natural' and form_persona.is_valid():
                persona = form_persona.save()
                cliente.idpersonas = persona
                cliente.save()
                messages.success(request, "✅ Cliente natural registrado correctamente.")
                return redirect('clientes')

            elif tipo_cliente == 'Jurídico' and form_empresa.is_valid():
                empresa = form_empresa.save()
                cliente.idempresas = empresa
                cliente.save()
                messages.success(request, "✅ Cliente empresa registrado correctamente.")
                return redirect('clientes')

            else:
                messages.error(request, "❌ Corrige los datos de persona o empresa.")
        else:
            messages.error(request, "❌ Corrige los datos del formulario de cliente.")
    else:
        # Inicialización para GET
        form_cliente = clienteForm()
        form_persona = personaForm()
        form_empresa = empresaForm()
        for campo in ['idpersonas', 'idempresas', 'idtipos_clientes']:
            if campo in form_cliente.fields:
                form_cliente.fields[campo].widget = forms.HiddenInput()

    # Render final
    return render(request, 'clientes/crearcliente.html', {
        'form_cliente': form_cliente,
        'form_persona': form_persona,
        'form_empresa': form_empresa,
        'tipo_url': tipo_url
    })
def editar_cliente(request, idcliente):
    cliente = get_object_or_404(Clientes, idclientes=idcliente)

    es_natural = cliente.idpersonas is not None
    tipo_cliente = "Natural" if es_natural else "Jurídica"

    form_persona = personaForm(instance=cliente.idpersonas) if es_natural else None
    form_empresa = empresaForm(instance=cliente.idempresas) if not es_natural else None
    form_cliente = clienteForm(instance=cliente)

    if request.method == 'POST':
        form_cliente = clienteForm(request.POST, instance=cliente)

        if es_natural:
            form_persona = personaForm(request.POST, instance=cliente.idpersonas)
        else:
            form_empresa = empresaForm(request.POST, instance=cliente.idempresas)

        if form_cliente.is_valid():
            if (es_natural and form_persona.is_valid()) or (not es_natural and form_empresa.is_valid()):
                if es_natural:
                    persona = form_persona.save()
                    cliente.idpersonas = persona
                    cliente.idempresas = None
                else:
                    empresa = form_empresa.save()
                    cliente.idempresas = empresa
                    cliente.idpersonas = None

                cliente = form_cliente.save()
                messages.success(request, "✅ Cliente actualizado correctamente.")
                return redirect('clientes')
            else:
                messages.error(request, "❌ Verifica los datos del formulario de persona o empresa.")
        else:
            messages.error(request, "❌ Verifica los datos del formulario de cliente.")

    # Ocultar campos clave en el formulario de cliente
    if 'idpersonas' in form_cliente.fields:
        form_cliente.fields['idpersonas'].widget = forms.HiddenInput()
    if 'idempresas' in form_cliente.fields:
        form_cliente.fields['idempresas'].widget = forms.HiddenInput()
    if 'idtipos_clientes' in form_cliente.fields:
        form_cliente.fields['idtipos_clientes'].widget = forms.HiddenInput()

    return render(request, 'clientes/editarcliente.html', {
        'form_cliente': form_cliente,
        'form_persona': form_persona,
        'form_empresa': form_empresa,
        'tipo_cliente': tipo_cliente,
    })

#de ever aprend
#primero esto para poner la logica osea en la lista recien sale esto la parte
#def transportes(request):
    #return render(request, 'transportes/vista_trans.html')

def transportes(request):
    consulta = request.GET.get('q', '')

    transportes = Transportes.objects.select_related(
        'idproveedores__idempresas',
        'idestados_trasportes'
    )

    if consulta:
        transportes = transportes.filter(
            Q(placa__icontains=consulta) |
            Q(marca__icontains=consulta) |
            Q(modelo__icontains=consulta) |
            Q(idproveedores__idempresas__nomenpresa__icontains=consulta)
        )

    return render(request, 'transportes/vista_trans.html', {
        'transportes': transportes,
        'consulta': consulta
    })

#def crear_transportes(request):
#return render(request, 'transportes/crear_trans.html')


def crear_transportes(request):
    if request.method == 'POST':
        form_trans = TransportesForm(request.POST)
        if form_trans.is_valid():
            form_trans.save()
            messages.success(request, "✅ Transporte registrado correctamente.")
            return redirect('transportes')  # Asegúrate que este nombre exista en tus URLs
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        form_trans = TransportesForm()

    return render(request, 'transportes/crear_trans.html', {
        'form_trans': form_trans
    })


def editar_transportes(request, idtransportes):
    transporte = get_object_or_404(Transportes, pk=idtransportes)

    if request.method == 'POST':
        form_transporte = TransportesForm(request.POST, instance=transporte)
        if form_transporte.is_valid():
            form_transporte.save()
            messages.success(request, "✅ Transporte actualizado correctamente.")
            return redirect('transportes')  # Este debe coincidir con name en urls.py
         
            
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        form_transporte = TransportesForm(instance=transporte)

    return render(request, 'transportes/editar_trans.html', {
        'form_transporte': form_transporte
    })

def proveedores(request):
    consulta = request.GET.get('q', '').strip()

    # Trae todos los proveedores con sus relaciones necesarias
    proveedores = Proveedores.objects.select_related(
        'idempresas',
        'idempresas__idrazonsocial',
        'idtipos_servicios',
        'idestados_proveedores'
    ).all()

    # Filtrado si hay búsqueda
    if consulta:
        proveedores = proveedores.filter(
            Q(idempresas__nomenpresa__icontains=consulta) |
            Q(idempresas__ruc__icontains=consulta) |
            Q(idtipos_servicios__nomservicio__icontains=consulta)
        )

    context = {
        'proveedores': proveedores,
        'consulta': consulta
    }
    return render(request, 'proveedores/vista_prove.html', context)


def crear_proveedores(request):
    if request.method == 'POST':
        form = proveedoresForm(request.POST)
        if form.is_valid():
            proveedor = form.save(commit=False)
            id_empresa = request.POST.get('idempresas')
            if id_empresa:
                proveedor.idempresas_id = id_empresa
                proveedor.save()
                messages.success(request, "✅ Proveedor registrado correctamente.")
                return redirect('proveedores')
            else:
                messages.error(request, "❌ Debes seleccionar una empresa válida.")
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        form = proveedoresForm()

    return render(request, 'proveedores/crear_prove.html', {
        'forms_prove': form
    })
def editar_proveedores(request, idproveedores):
    proveedor = get_object_or_404(Proveedores, pk=idproveedores)

    if request.method == 'POST':
        form = proveedoresForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Proveedor actualizado correctamente.")
            return redirect('proveedores')
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        form = proveedoresForm(instance=proveedor)

    return render(request, 'proveedores/editar_prove.html', {
        'forms_prove': form
    })

def convertir_hora(hora_str):
    try:
        # Elimina espacios y convierte a formato "8:07 AM"
        hora_str = hora_str.strip().lower().replace('.', '')
        return datetime.strptime(hora_str, "%I:%M %p").time()
    except ValueError:
        return None
    
def paquetes(request):
    consulta = request.GET.get('q', '').strip()

    paquetes = Paquetes.objects.select_related(
        'idniveles_dificultades',
        'idtipos_paquetes',
        'idduraciones_paquetes',
        'idtempradas_paquetes__idtemporadas',
        'idtempradas_paquetes__idestados_paquetes'
    ).all()

    if consulta:
        paquetes = paquetes.filter(
            Q(nompaquete__icontains=consulta) |
            Q(descpaquete__icontains=consulta) |
            Q(idtipos_paquetes__nomtipo__icontains=consulta) |
            Q(idniveles_dificultades__nomdicultad__icontains=consulta) |
            Q(idtempradas_paquetes__idtemporadas__meses__icontains=consulta) |
            Q(idtempradas_paquetes__idestados_paquetes__tipoesta__icontains=consulta)
        )

    context = {
        'paquetes': paquetes,
        'consulta': consulta
    }
    return render(request, 'paquetes/vista_paquete.html', context)

def crear_paquete(request):
    if request.method == 'POST':
        form_paquete = PaquetesForm(request.POST, request.FILES)
        
        # Obtener datos de itinerarios del formulario (solo los que están en la tabla)
        itinerarios_data = []
        i = 0
        while f'itinerario_{i}_numdia' in request.POST:
            itinerario = {
                'numdia': request.POST.get(f'itinerario_{i}_numdia'),
                'horaini': request.POST.get(f'itinerario_{i}_horaini'),
                'horafin': request.POST.get(f'itinerario_{i}_horafin'),
                'actividades': request.POST.get(f'itinerario_{i}_actividades'),
                'ptencuentro': request.POST.get(f'itinerario_{i}_ptencuentro'),
                'destino': request.POST.get(f'itinerario_{i}_destino'),
            }
            itinerarios_data.append(itinerario)
            i += 1

        # Obtener datos de transportes del formulario
        transportes_data = []
        j = 0
        while f'transporte_{j}_idtransportes' in request.POST:
            transporte = {
                'idtransportes': request.POST.get(f'transporte_{j}_idtransportes'),
                'incluyetrans': request.POST.get(f'transporte_{j}_incluyetrans') == 'on',
            }
            transportes_data.append(transporte)
            j += 1

        # Obtener datos de servicios del formulario
        servicios_data = []
        k = 0
        while f'servicio_{k}_idservicios' in request.POST:
            servicio = {
                'idservicios': request.POST.get(f'servicio_{k}_idservicios'),
                'cantproduc': request.POST.get(f'servicio_{k}_cantproduc'),
                'incluido': request.POST.get(f'servicio_{k}_incluido') == 'on',
            }
            servicios_data.append(servicio)
            k += 1

        if form_paquete.is_valid():
            # Guardar el paquete primero
            paquete = form_paquete.save()
            
            
            # Crear los itinerarios asociados al paquete
            for itinerario_data in itinerarios_data:
                if all(itinerario_data.values()):
                    horaini = convertir_hora(itinerario_data['horaini'])
                    horafin = convertir_hora(itinerario_data['horafin'])

                    if horaini is not None and horafin is not None:
                        Itinerarios.objects.create(
                            numdia=itinerario_data['numdia'],
                            horaini=horaini,
                            horafin=horafin,
                            actividades=itinerario_data['actividades'],
                            ptencuentro=itinerario_data['ptencuentro'],
                            destino=itinerario_data['destino'],
                            idpaquetes=paquete
                        )
                    else:
                        messages.warning(request, "⚠️ Una de las horas no se pudo procesar. Revisa el formato.")

            
            # Crear los transportes asociados al paquete
            for transporte_data in transportes_data:
                if transporte_data['idtransportes']:  # Verificar que se haya seleccionado un transporte
                    PaquetesTransportes.objects.create(
                        idtransportes_id=transporte_data['idtransportes'],
                        incluyetrans=transporte_data['incluyetrans'],
                        idpaquetes=paquete
                    )
            
            # Crear los servicios asociados al paquete
            for servicio_data in servicios_data:
                if servicio_data['idservicios'] and servicio_data['cantproduc']:  # Verificar que se haya seleccionado un servicio y cantidad
                    PaquetesServicios.objects.create(
                        idservicios_id=servicio_data['idservicios'],
                        cantproduc=servicio_data['cantproduc'],
                        incluido=servicio_data['incluido'],
                        idpaquetes=paquete
                    )
            
            messages.success(request, f"✅ Paquete registrado correctamente con {len(itinerarios_data)} itinerarios, {len(transportes_data)} transportes y {len(servicios_data)} servicios.")
            return redirect('paquetes')
        else:
            messages.error(request, "❌ Revisa los datos del formulario del paquete.")
    else:
        form_paquete = PaquetesForm()

    return render(request, 'paquetes/crear_paquete.html', {
        'form_paquete': form_paquete,
        'transportes_disponibles': Transportes.objects.all(),
        'servicios_disponibles': Servicios.objects.all()
    })

def editar_paquete(request, idpaquete):
    paquete = get_object_or_404(Paquetes, idpaquetes=idpaquete)

    if request.method == 'POST':
        form_paquete = PaquetesForm(request.POST, request.FILES, instance=paquete)
        
        # Obtener datos de itinerarios del formulario
        itinerarios_data = []
        i = 0
        while f'itinerario_{i}_numdia' in request.POST:
            itinerario = {
                'numdia': request.POST.get(f'itinerario_{i}_numdia'),
                'horaini': request.POST.get(f'itinerario_{i}_horaini'),
                'horafin': request.POST.get(f'itinerario_{i}_horafin'),
                'actividades': request.POST.get(f'itinerario_{i}_actividades'),
                'ptencuentro': request.POST.get(f'itinerario_{i}_ptencuentro'),
                'destino': request.POST.get(f'itinerario_{i}_destino'),
            }
            itinerarios_data.append(itinerario)
            i += 1

        # Obtener datos de transportes del formulario
        transportes_data = []
        j = 0
        while f'transporte_{j}_idtransportes' in request.POST:
            transporte = {
                'idtransportes': request.POST.get(f'transporte_{j}_idtransportes'),
                'incluyetrans': request.POST.get(f'transporte_{j}_incluyetrans') == 'on',
            }
            transportes_data.append(transporte)
            j += 1

        # Obtener datos de servicios del formulario
        servicios_data = []
        k = 0
        while f'servicio_{k}_idservicios' in request.POST:
            servicio = {
                'idservicios': request.POST.get(f'servicio_{k}_idservicios'),
                'cantproduc': request.POST.get(f'servicio_{k}_cantproduc'),
                'incluido': request.POST.get(f'servicio_{k}_incluido') == 'on',
            }
            servicios_data.append(servicio)
            k += 1

        def validar_formato_tiempo(tiempo_str):
            """Valida y convierte el formato de tiempo a HH:MM"""
            if not tiempo_str:
                return None
            
            import re
            
            # Si ya está en formato HH:MM, validar y retornar
            if re.match(r'^\d{1,2}:\d{2}$', tiempo_str):
                try:
                    parts = tiempo_str.split(':')
                    hora = int(parts[0])
                    minuto = int(parts[1])
                    if 0 <= hora <= 23 and 0 <= minuto <= 59:
                        return f"{hora:02d}:{minuto:02d}"
                except ValueError:
                    pass
            
            return None

        if form_paquete.is_valid():
            # Guardar el paquete
            paquete = form_paquete.save()
            
            # Eliminar itinerarios existentes y crear nuevos
            Itinerarios.objects.filter(idpaquetes=paquete).delete()
            itinerarios_creados = 0
            
            for itinerario_data in itinerarios_data:
                if all(itinerario_data.values()):
                    try:
                        # Validar formato de tiempo
                        horaini = validar_formato_tiempo(itinerario_data['horaini'])
                        horafin = validar_formato_tiempo(itinerario_data['horafin'])
                        
                        if not horaini or not horafin:
                            messages.warning(request, f"⚠️ Formato de tiempo inválido para el día {itinerario_data['numdia']}. Use formato HH:MM (ej: 08:30)")
                            continue
                            
                        Itinerarios.objects.create(
                            numdia=itinerario_data['numdia'],
                            horaini=horaini,
                            horafin=horafin,
                            actividades=itinerario_data['actividades'],
                            ptencuentro=itinerario_data['ptencuentro'],
                            destino=itinerario_data['destino'],
                            idpaquetes=paquete
                        )
                        itinerarios_creados += 1
                        
                    except Exception as e:
                        messages.error(request, f"❌ Error al procesar itinerario del día {itinerario_data['numdia']}: {str(e)}")
                        continue
            
            # Eliminar transportes existentes y crear nuevos
            PaquetesTransportes.objects.filter(idpaquetes=paquete).delete()
            for transporte_data in transportes_data:
                if transporte_data['idtransportes']:
                    PaquetesTransportes.objects.create(
                        idtransportes_id=transporte_data['idtransportes'],
                        incluyetrans=transporte_data['incluyetrans'],
                        idpaquetes=paquete
                    )
            
            # Eliminar servicios existentes y crear nuevos
            PaquetesServicios.objects.filter(idpaquetes=paquete).delete()
            for servicio_data in servicios_data:
                if servicio_data['idservicios'] and servicio_data['cantproduc']:
                    PaquetesServicios.objects.create(
                        idservicios_id=servicio_data['idservicios'],
                        cantproduc=servicio_data['cantproduc'],
                        incluido=servicio_data['incluido'],
                        idpaquetes=paquete
                    )
            
            messages.success(request, f"✅ Paquete actualizado correctamente con {itinerarios_creados} itinerarios, {len(transportes_data)} transportes y {len(servicios_data)} servicios.")
            return redirect('paquetes')
        else:
            messages.error(request, "❌ Revisa los datos del formulario del paquete.")
    else:
        form_paquete = PaquetesForm(instance=paquete)

    # Obtener datos existentes del paquete para mostrar en el formulario
    try:
        itinerarios_existentes = []
        # Obtener itinerarios de forma segura usando SQL raw para evitar errores de formato
        from django.db import connection
        
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT iditinerarios, numdia, horaini, horafin, actividades, ptencuentro, destino
                FROM itinerarios 
                WHERE idpaquetes_id = %s 
                ORDER BY numdia
            """, [paquete.idpaquetes])
            
            rows = cursor.fetchall()
            
            for row in rows:
                iditinerarios, numdia, horaini, horafin, actividades, ptencuentro, destino = row
                
                # Crear un objeto simulado para el template
                class ItinerarioTemp:
                    def __init__(self, iditinerarios, numdia, horaini, horafin, actividades, ptencuentro, destino):
                        self.iditinerarios = iditinerarios
                        self.numdia = numdia
                        self.horaini = horaini
                        self.horafin = horafin
                        self.actividades = actividades
                        self.ptencuentro = ptencuentro
                        self.destino = destino
                
                itinerarios_existentes.append(ItinerarioTemp(
                    iditinerarios, numdia, horaini, horafin, actividades, ptencuentro, destino
                ))
        
    except Exception as e:
        itinerarios_existentes = []
        messages.error(request, f"❌ Error al cargar itinerarios existentes: {str(e)}")
    
    transportes_existentes = PaquetesTransportes.objects.filter(idpaquetes=paquete).select_related('idtransportes')
    servicios_existentes = PaquetesServicios.objects.filter(idpaquetes=paquete).select_related('idservicios')

    return render(request, 'paquetes/editar_paquete.html', {
        'form_paquete': form_paquete,
        'paquete': paquete,
        'itinerarios_existentes': itinerarios_existentes,
        'transportes_existentes': transportes_existentes,
        'servicios_existentes': servicios_existentes,
        'transportes_disponibles': Transportes.objects.all(),
        'servicios_disponibles': Servicios.objects.all()
    })
    
def dar_baja_paquete(request, idpaquete):
    paquete = get_object_or_404(Paquetes, idpaquetes=idpaquete)

    try:
        estado_inactivo = EstadosPaquetes.objects.get(tipoesta="Inactivo")
        paquete.idtempradas_paquetes.idestados_paquetes = estado_inactivo
        paquete.idtempradas_paquetes.save()
        messages.success(request, "🛑 Paquete dado de baja correctamente.")
    except EstadosPaquetes.DoesNotExist:
        messages.error(request, "❌ No se encontró el estado 'Inactivo'. Verifica la base de datos.")

    return redirect('paquetes')



def buscar_empresa(request):
    ruc = request.GET.get('ruc', '').strip()

    empresas = Empresas.objects.filter(ruc__icontains=ruc)[:5]  # puedes cambiar a nombre si deseas
    resultados = []

    for empresa in empresas:
        resultados.append({
            'id': empresa.idempresas,
            'nombre': empresa.nomenpresa,
            'ruc': empresa.ruc,
        })

    return JsonResponse({'empresas': resultados})

def perfil_colaborador(request):
    # Supongamos que el usuario autenticado está relacionado con un colaborador
    colaborador = Colaboradores.objects.select_related(
        'idpersonas', 'idroles', 'idestados_colaboradores'
    ).get(idcolaboradores=1)  # Aquí tú pondrás el ID correspondiente dinámicamente

    context = {
        'colaborador': colaborador,
    }
    return render(request, 'usuarios/miperfil.html', context)

def reserva(request):
    consulta = request.GET.get('q', '')

    reservas = Reservas.objects.select_related(
        'idclientes__idpersonas',
        'idclientes__idempresas',
        'idpaquetes',
        'idestados_reservas'
    )

    if consulta:
        reservas = reservas.filter(
            Q(idclientes__idpersonas__nombres__icontains=consulta) |
            Q(idclientes__idpersonas__apellido1__icontains=consulta) |
            Q(idclientes__idempresas__nomenpresa__icontains=consulta) |
            Q(idpaquetes__nompaquete__icontains=consulta) |
            Q(fechareser__icontains=consulta) |
           
            Q(fechaviaje__icontains=consulta)
        )

    return render(request, 'reserva/vista_reser.html', {
        'reservas': reservas,
        'consulta': consulta
    })



def crear_reserva(request):
    if request.method == 'POST':
        form = ReservasForm(request.POST)
        transportes_formset = ReservasTransportesFormSet(request.POST, prefix='transportes')
        colaboradores_formset = ReservasColaboradoresFormSet(request.POST, prefix='colaboradores')
        
        if form.is_valid():
            reserva = form.save(commit=False)

            if not reserva.idclientes:
                messages.error(request, "❌ Debes seleccionar un cliente válido.")
            elif not reserva.idpaquetes:
                messages.error(request, "❌ Debes seleccionar un paquete válido.")
            else:
                # Guardar la reserva primero
                reserva.save()
                
                # Procesar transportes
                transportes_formset = ReservasTransportesFormSet(request.POST, prefix='transportes')
                for transporte_form in transportes_formset:
                    if transporte_form.is_valid() and transporte_form.cleaned_data:
                        if not transporte_form.cleaned_data.get('DELETE', False):
                            transporte_reserva = transporte_form.save(commit=False)
                            transporte_reserva.idreservas = reserva
                            transporte_reserva.save()
                
                # Procesar colaboradores
                colaboradores_formset = ReservasColaboradoresFormSet(request.POST, prefix='colaboradores')
                for colaborador_form in colaboradores_formset:
                    if colaborador_form.is_valid() and colaborador_form.cleaned_data:
                        if not colaborador_form.cleaned_data.get('DELETE', False):
                            colaborador_reserva = colaborador_form.save(commit=False)
                            colaborador_reserva.idreservas = reserva
                            colaborador_reserva.save()
                
                messages.success(request, "✅ Reserva registrada correctamente con transportes y colaboradores.")
                
                # Verificar si hay un parámetro de redirección
                redirect_to = request.POST.get('redirect_to') or request.GET.get('redirect_to')
                if redirect_to == 'crear_venta':
                    return redirect('crear_venta')
                else:
                    return redirect('reserva')
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        form = ReservasForm()
        transportes_formset = ReservasTransportesFormSet(prefix='transportes', queryset=ReservasTransportes.objects.none())
        colaboradores_formset = ReservasColaboradoresFormSet(prefix='colaboradores', queryset=ReservasColaboradores.objects.none())

    return render(request, 'reserva/crear_reser.html', {
        'forms_reser': form,
        'transportes_formset': transportes_formset,
        'colaboradores_formset': colaboradores_formset,
        'redirect_to': request.GET.get('redirect_to')
    })
def editar_reserva(request, idreservas):
    reserva = get_object_or_404(Reservas, pk=idreservas)

    if request.method == 'POST':
        forms_reser = ReservasForm(request.POST, instance=reserva)
        transportes_formset = ReservasTransportesFormSet(
            request.POST, 
            prefix='transportes',
            queryset=ReservasTransportes.objects.filter(idreservas=reserva)
        )
        colaboradores_formset = ReservasColaboradoresFormSet(
            request.POST, 
            prefix='colaboradores',
            queryset=ReservasColaboradores.objects.filter(idreservas=reserva)
        )
        
        if forms_reser.is_valid():
            forms_reser.save()
            
            # Procesar transportes
            for transporte_form in transportes_formset:
                if transporte_form.is_valid():
                    if transporte_form.cleaned_data.get('DELETE', False):
                        if transporte_form.instance.pk:
                            transporte_form.instance.delete()
                    elif transporte_form.cleaned_data:
                        transporte_reserva = transporte_form.save(commit=False)
                        transporte_reserva.idreservas = reserva
                        transporte_reserva.save()
            
            # Procesar colaboradores
            for colaborador_form in colaboradores_formset:
                if colaborador_form.is_valid():
                    if colaborador_form.cleaned_data.get('DELETE', False):
                        if colaborador_form.instance.pk:
                            colaborador_form.instance.delete()
                    elif colaborador_form.cleaned_data:
                        colaborador_reserva = colaborador_form.save(commit=False)
                        colaborador_reserva.idreservas = reserva
                        colaborador_reserva.save()
            
            messages.success(request, "✅ Reserva actualizada correctamente.")
            return redirect('reserva')
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        forms_reser = ReservasForm(instance=reserva)
        transportes_formset = ReservasTransportesFormSet(
            prefix='transportes',
            queryset=ReservasTransportes.objects.filter(idreservas=reserva)
        )
        colaboradores_formset = ReservasColaboradoresFormSet(
            prefix='colaboradores',
            queryset=ReservasColaboradores.objects.filter(idreservas=reserva)
        )

    return render(request, 'reserva/editar_reser.html', {
        'reserva': reserva,
        'forms_reser': forms_reser,
        'transportes_formset': transportes_formset,
        'colaboradores_formset': colaboradores_formset
    })

def ventas(request):
    consulta = request.GET.get('q', '').strip()

    ventas = Ventas.objects.select_related(
        'idreservas__idclientes__idpersonas',
        'idreservas__idclientes__idempresas',
        'idmetodos_pagos',
        'idestados_pagos',
        'idcolaboradores__idpersonas'
    ).all()

    if consulta:
        ventas = ventas.filter(
            Q(codigo_venta__icontains=consulta) |
            Q(idreservas__idclientes__idpersonas__nombres__icontains=consulta) |
            Q(idreservas__idclientes__idpersonas__apellido1__icontains=consulta) |
            Q(idreservas__idclientes__idempresas__nomenpresa__icontains=consulta) |
            Q(idestados_pagos__nompagoesta__icontains=consulta)
        )

    context = {
        'ventas': ventas,
        'consulta': consulta
    }
    return render(request, 'ventas/vista_venta.html', context)



from django.db import transaction

def crear_venta(request):
    if request.method == 'POST':
        form = VentaForm(request.POST)
        
        if form.is_valid():
            try:
                with transaction.atomic():
                    # Guardar la venta principal
                    venta = form.save()

                    # Procesar servicios adicionales desde inputs ocultos
                    ids = request.POST.getlist('servicios_extra_ids[]')
                    cantidades = request.POST.getlist('servicios_extra_cantidades[]')
                    precios = request.POST.getlist('servicios_extra_precios[]')

                    for i in range(len(ids)):
                        id_servicio = ids[i]
                        cantidad = cantidades[i]
                        precio = precios[i]
                        subtotal = float(cantidad) * float(precio)

                        DetallesVentas.objects.create(
                            idventas=venta,
                            idservicios_id=id_servicio,
                            cantidad=cantidad,
                            preciounitario=precio,
                            subtotalservi=subtotal
                        )

                    messages.success(request, "✅ Venta registrada correctamente.")
                    return redirect('ventas')

            except Exception as e:
                messages.error(request, f"❌ Error al guardar los servicios extra: {str(e)}")
        else:
            messages.error(request, "❌ Error al crear la venta. Revise los datos.")

    # GET: mostrar formulario con datos precargados si hay reserva seleccionada
    reserva_id = request.GET.get('reserva')
    detalles_reserva = None
    servicios_incluidos = []
    servicios_extra = []
    tipo_cliente = ''
    precio_paquete = 0.00

    if reserva_id:
        try:
            reserva = Reservas.objects.select_related(
                'idclientes__idpersonas',
                'idclientes__idempresas',
                'idclientes__idtipos_clientes',
                'idpaquetes',
                'idestados_reservas'
            ).get(idreservas=reserva_id)

            tipo_nombre = reserva.idclientes.idtipos_clientes.nombretip.lower()

            if tipo_nombre == "natural":
                tipo_cliente = 'natural'
                nombre_cliente = reserva.idclientes.idpersonas.nombres
            else:
                tipo_cliente = 'juridico'
                nombre_cliente = reserva.idclientes.idempresas.nomcomercial

            detalles_reserva = {
                'cliente': nombre_cliente,
                'fecha_reserva': reserva.fechareser,
                'fecha_salida': reserva.fechaviaje,
                'adelanto': reserva.adelanto,
                'estado': reserva.idestados_reservas.nomestado,
                'personas': reserva.cantidadper
            }

            servicios_incluidos = PaquetesServicios.objects.filter(
                idpaquetes=reserva.idpaquetes,
                incluido=True
            ).select_related('idservicios')

            servicios_extra = Servicios.objects.exclude(
                idservicios__in=servicios_incluidos.values_list('idservicios', flat=True)
            )

            precio_paquete = reserva.idpaquetes.preciopaquete 

        except Reservas.DoesNotExist:
            messages.warning(request, "⚠️ La reserva seleccionada no existe.")
            servicios_extra = Servicios.objects.all()
    else:
        servicios_extra = Servicios.objects.all()

    form = VentaForm(initial={
        'codigo_venta': generar_codigo_venta(),
        'fechaventa': timezone.now().date()
    })

    # Obtener un colaborador por defecto (temporal)
    colaborador_temporal = Colaboradores.objects.first()
    colaborador_id = colaborador_temporal.idcolaboradores if colaborador_temporal else 1

    return render(request, 'ventas/crear_venta.html', {
        'form_venta': form,
        'reservas': Reservas.objects.filter(ventas__isnull=True),
        'detalles_reserva': detalles_reserva,
        'servicios_incluidos': servicios_incluidos,
        'servicios_extra': servicios_extra,
        'estados_pago': EstadosPagos.objects.all(),
        'metodos_pago': MetodosPagos.objects.all(),
        'tipo_cliente': tipo_cliente,
        'precio_paquete': precio_paquete,
        'colaborador_id': colaborador_id
    })



def editar_venta(request, idventa):
    venta = get_object_or_404(Ventas, idventas=idventa)

    if request.method == 'POST':
        forms_venta = VentaForm(request.POST, request.FILES, instance=venta)

        if forms_venta.is_valid():
            forms_venta.save()
            messages.success(request, "✅ Venta actualizada correctamente.")
            return redirect('ventas')
        else:
            messages.error(request, "❌ Revisa los datos del formulario.")
    else:
        forms_venta = VentaForm(instance=venta)

    return render(request, 'ventas/editar_venta.html', {
        'forms_venta': forms_venta,
        'estados_pago': EstadosPagos.objects.all(),
        'metodos_pago': MetodosPagos.objects.all()
    })



def verdetalle_venta(request, idventas):
    venta = get_object_or_404(
        Ventas.objects.select_related(
            'idreservas__idclientes__idpersonas',
            'idreservas__idclientes__idempresas',
            'idreservas__idpaquetes',
            'idcolaboradores',
            'idmetodos_pagos',
            'idestados_pagos'
        ),
        pk=idventas
    )

    form = VentaForm(instance=venta)
    for campo in form.fields:
        form.fields[campo].disabled = True

    return render(request, 'ventas/verdetalle_venta.html', {
        'venta': venta,
        'forms_venta': form
    })

def logout_usuario(request):
    """
    Cerrar sesión del usuario
    """
    # Limpiar todas las variables de sesión relacionadas con el usuario
    session_keys = [
        'usuario_autenticado', 'id_usuario', 'nombre_usuario', 
        'id_colaborador', 'id_rol', 'nombre_rol', 'nombres_completos'
    ]
    
    for key in session_keys:
        if key in request.session:
            del request.session[key]
    
    # Mensaje de despedida
    messages.success(request, "👋 Has cerrado sesión exitosamente. ¡Hasta pronto!")
    
    return redirect('login')

def editar_perfil_pagina(request):
    """Vista para editar perfil en página separada"""
    # Obtener información del usuario autenticado desde la sesión
    id_colaborador = request.session.get('id_colaborador')
    
    if not id_colaborador:
        messages.error(request, "❌ No se pudo obtener la información del perfil.")
        return redirect('login')
    
    try:
        # Obtener datos completos del colaborador
        colaborador = Colaboradores.objects.select_related(
            'idpersonas__idtipos_docs',
            'idroles',
            'idestados_colaboradores'
        ).get(idcolaboradores=id_colaborador)
        
        # Obtener usuario asociado
        usuario = Usuarios.objects.get(idcolaboradores=colaborador)
        
        # Si es POST, procesar la edición
        if request.method == 'POST':
            return manejar_editar_perfil(request, colaborador)
        
        context = {
            'usuario': usuario,
            'colaborador': colaborador,
        }
        
        return render(request, 'usuarios/editarusuarios.html', context)
        
    except (Colaboradores.DoesNotExist, Usuarios.DoesNotExist):
        messages.error(request, "❌ No se encontró la información del colaborador.")
        return redirect('login')
    except Exception as e:
        messages.error(request, f"❌ Error al cargar el perfil: {str(e)}")
        return redirect('mi_perfil')

def cambiar_foto_pagina(request):
    """Vista para cambiar foto en página separada"""
    # Obtener información del usuario autenticado desde la sesión
    id_colaborador = request.session.get('id_colaborador')
    
    if not id_colaborador:
        messages.error(request, "❌ No se pudo obtener la información del perfil.")
        return redirect('login')
    
    try:
        # Obtener datos completos del colaborador
        colaborador = Colaboradores.objects.select_related(
            'idpersonas__idtipos_docs',
            'idroles',
            'idestados_colaboradores'
        ).get(idcolaboradores=id_colaborador)
        
        # Obtener usuario asociado
        usuario = Usuarios.objects.get(idcolaboradores=colaborador)
        
        # Si es POST, procesar el cambio de foto
        if request.method == 'POST':
            return manejar_cambio_foto(request, usuario)
        
        context = {
            'usuario': usuario,
            'colaborador': colaborador,
        }
        
        return render(request, 'usuarios/cambiar_foto.html', context)
        
    except (Colaboradores.DoesNotExist, Usuarios.DoesNotExist):
        messages.error(request, "❌ No se encontró la información del colaborador.")
        return redirect('login')
    except Exception as e:
        messages.error(request, f"❌ Error al cargar la página: {str(e)}")
        return redirect('mi_perfil')

def cambiar_password_pagina(request):
    """Vista para cambiar contraseña en página separada"""
    # Obtener información del usuario autenticado desde la sesión
    id_colaborador = request.session.get('id_colaborador')
    
    if not id_colaborador:
        messages.error(request, "❌ No se pudo obtener la información del perfil.")
        return redirect('login')
    
    try:
        # Obtener datos completos del colaborador
        colaborador = Colaboradores.objects.select_related(
            'idpersonas__idtipos_docs',
            'idroles',
            'idestados_colaboradores'
        ).get(idcolaboradores=id_colaborador)
        
        # Obtener usuario asociado
        usuario = Usuarios.objects.get(idcolaboradores=colaborador)
        
        # Si es POST, procesar el cambio de contraseña
        if request.method == 'POST':
            return manejar_cambio_password(request, usuario)
        
        context = {
            'usuario': usuario,
            'colaborador': colaborador,
        }
        
        return render(request, 'usuarios/cambiar_password.html', context)
        
    except (Colaboradores.DoesNotExist, Usuarios.DoesNotExist):
        messages.error(request, "❌ No se encontró la información del colaborador.")
        return redirect('login')
    except Exception as e:
        messages.error(request, f"❌ Error al cargar la página: {str(e)}")
        return redirect('mi_perfil')

@login_required_custom
def crear_empresa(request):
    empresa_creada = False
    nueva_empresa = None
    return_to = request.GET.get('return_to', '')  # Obtener parámetro de retorno
    
    if request.method == 'POST':
        form_empresa = empresaForm(request.POST)
        if form_empresa.is_valid():
            try:
                nueva_empresa = form_empresa.save()
                messages.success(request, "✅ Empresa registrada correctamente.")
                empresa_creada = True
                
                # Redirigir según el parámetro return_to
                if return_to == 'crear_proveedor':
                    messages.success(request, "✅ Empresa creada. Ahora puede seleccionarla en el formulario de proveedor.")
                    return redirect('crear_proveedores')
                else:
                    # Redirigir a lista de proveedores por defecto
                    return redirect('proveedores')
                    
            except Exception as e:
                messages.error(request, f"❌ Error al registrar empresa: {str(e)}")
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        form_empresa = empresaForm()

    return render(request, 'empresas/crear_empresa.html', {
        'form_empresa': form_empresa,
        'empresa_creada': empresa_creada,
        'nueva_empresa': nueva_empresa,
        'return_to': return_to
    })

@login_required_custom
def empresas(request):
    consulta = request.GET.get('q', '')

    empresas = Empresas.objects.select_related('idrazonsocial')

    if consulta:
        empresas = empresas.filter(
            Q(nomenpresa__icontains=consulta) |
            Q(ruc__icontains=consulta) |
            Q(idrazonsocial__nomrazon__icontains=consulta) |
            Q(idrazonsocial__abreviatura__icontains=consulta) |
            Q(dirempresa__icontains=consulta) |
            Q(giro__icontains=consulta)
        )

    return render(request, 'empresas/vista_empresa.html', {
        'empresas': empresas,
        'consulta': consulta
    })

@login_required_custom
def editar_empresa(request, idempresas):
    try:
        empresa = Empresas.objects.get(idempresas=idempresas)
        
        if request.method == 'POST':
            form_empresa = empresaForm(request.POST, instance=empresa)
            if form_empresa.is_valid():
                try:
                    form_empresa.save()
                    messages.success(request, "✅ Empresa actualizada correctamente.")
                    return redirect('empresas')
                except Exception as e:
                    messages.error(request, f"❌ Error al actualizar empresa: {str(e)}")
            else:
                messages.error(request, "❌ Corrige los errores del formulario.")
        else:
            form_empresa = empresaForm(instance=empresa)

        return render(request, 'empresas/editar_empresa.html', {
            'form_empresa': form_empresa,
            'empresa': empresa
        })
        
    except Empresas.DoesNotExist:
        messages.error(request, "❌ La empresa no existe.")
        return redirect('empresas')
    except Exception as e:
        messages.error(request, f"❌ Error al cargar la empresa: {str(e)}")
        return redirect('empresas')

@login_required_custom
def servicios(request):
    consulta = request.GET.get('q', '')

    servicios = Servicios.objects.select_related('idcat_servicios', 'idproveedores__idempresas')

    if consulta:
        servicios = servicios.filter(
            Q(nomproduc__icontains=consulta) |
            Q(desproduc__icontains=consulta) |
            Q(idcat_servicios__catservi__icontains=consulta) |
            Q(idproveedores__idempresas__nomenpresa__icontains=consulta)
        )

    return render(request, 'servicios/vista_servicios.html', {
        'servicios': servicios,
        'consulta': consulta
    })

@login_required_custom
def crear_servicio(request):
    if request.method == 'POST':
        form_servicio = ServiciosForm(request.POST)
        if form_servicio.is_valid():
            try:
                form_servicio.save()
                messages.success(request, "✅ Servicio registrado correctamente.")
                return redirect('servicios')
            except Exception as e:
                messages.error(request, f"❌ Error al registrar servicio: {str(e)}")
        else:
            messages.error(request, "❌ Corrige los errores del formulario.")
    else:
        form_servicio = ServiciosForm()

    return render(request, 'servicios/crear_servicios.html', {
        'form_servicio': form_servicio
    })

@login_required_custom
def editar_servicio(request, idservicios):
    try:
        servicio = Servicios.objects.get(idservicios=idservicios)
        
        if request.method == 'POST':
            form_servicio = ServiciosForm(request.POST, instance=servicio)
            if form_servicio.is_valid():
                try:
                    form_servicio.save()
                    messages.success(request, "✅ Servicio actualizado correctamente.")
                    return redirect('servicios')
                except Exception as e:
                    messages.error(request, f"❌ Error al actualizar servicio: {str(e)}")
            else:
                messages.error(request, "❌ Corrige los errores del formulario.")
        else:
            form_servicio = ServiciosForm(instance=servicio)

        return render(request, 'servicios/editar_servicios.html', {
            'form_servicio': form_servicio,
            'servicio': servicio
        })
        
    except Servicios.DoesNotExist:
        messages.error(request, "❌ El servicio no existe.")
        return redirect('servicios')
    except Exception as e:
        messages.error(request, f"❌ Error al cargar el servicio: {str(e)}")
        return redirect('servicios')

def detalle_paquete(request, idpaquete):
    paquete = get_object_or_404(
        Paquetes.objects.select_related(
            'idniveles_dificultades',
            'idtipos_paquetes',
            'idduraciones_paquetes',
            'idtempradas_paquetes__idtemporadas',
            'idtempradas_paquetes__idestados_paquetes'
        ),
        pk=idpaquete
    )

    # Obtener itinerarios del paquete ordenados por día
    itinerarios = Itinerarios.objects.filter(idpaquetes=paquete).order_by('numdia')

    # Obtener transportes asociados al paquete
    transportes_paquete = PaquetesTransportes.objects.filter(
        idpaquetes=paquete
    ).select_related(
        'idtransportes__idproveedores__idempresas',
        'idtransportes__idestados_trasportes'
    )

    # Obtener servicios asociados al paquete
    servicios_paquete = PaquetesServicios.objects.filter(
        idpaquetes=paquete
    ).select_related('idservicios__idcat_servicios')

    # Contar reservas del paquete
    total_reservas = Reservas.objects.filter(idpaquetes=paquete).count()
    reservas_activas = Reservas.objects.filter(
        idpaquetes=paquete,
        idestados_reservas__nomestado__in=['Confirmada', 'Pendiente']
    ).count()

    # Calcular capacidad total de transportes
    capacidad_total_transporte = sum(
        pt.idtransportes.capacidad for pt in transportes_paquete
    )

    context = {
        'paquete': paquete,
        'itinerarios': itinerarios,
        'transportes_paquete': transportes_paquete,
        'servicios_paquete': servicios_paquete,
        'estadisticas': {
            'total_reservas': total_reservas,
            'reservas_activas': reservas_activas,
            'total_dias': itinerarios.count(),
            'capacidad_transporte': capacidad_total_transporte,
            'servicios_incluidos': servicios_paquete.filter(incluido=True).count(),
            'servicios_opcionales': servicios_paquete.filter(incluido=False).count(),
        }
    }
    
    return render(request, 'paquetes/detalle_paquete.html', context)
def vist_report(request):
    return render(request,'reportes/vista_reporte.html')
    
def vista_reportes(request):
    return render(request, 'reportes/reportes.html')

def reporte_venta(request):
    tipo_filtro = request.GET.get('tipo_filtro')
    fecha_dia = request.GET.get('fecha_dia')
    fecha_mes = request.GET.get('fecha_mes')
    fecha_anio = request.GET.get('fecha_anio')
    
    ventas = Ventas.objects.all()
    valor_filtro = ''

    if tipo_filtro:
        if tipo_filtro == 'dia' and fecha_dia:
            try:
                fecha = datetime.strptime(fecha_dia, '%Y-%m-%d').date()
                ventas = ventas.filter(fechaventa=fecha)
                valor_filtro = fecha_dia
            except ValueError:
                ventas = ventas.none()
        elif tipo_filtro == 'mes' and fecha_mes:
            try:
                # El input month envía formato YYYY-MM
                year, month = fecha_mes.split('-')
                ventas = ventas.filter(fechaventa__year=int(year), fechaventa__month=int(month))
                valor_filtro = fecha_mes
            except (ValueError, AttributeError):
                ventas = ventas.none()
        elif tipo_filtro == 'anio' and fecha_anio:
            try:
                anio = int(fecha_anio)
                ventas = ventas.filter(fechaventa__year=anio)
                valor_filtro = fecha_anio
            except ValueError:
                ventas = ventas.none()

    context = {
        'ventas': ventas,
        'tipo_filtro': tipo_filtro,
        'valor_filtro': valor_filtro,
        'total_general': ventas.aggregate(Sum('pagofinal'))['pagofinal__sum'] or 0,
        'total_descuento': ventas.aggregate(Sum('descuento'))['descuento__sum'] or 0,
        'total_restante': ventas.aggregate(Sum('restantepago'))['restantepago__sum'] or 0,
        'total_ventas': ventas.count()
    }
    return render(request, 'reportes/reporte_venta.html', context)


def generar_pdf_reporte(request):
    # Crear la respuesta HTTP
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="reporte_ventas.pdf"'

    # Crear el lienzo del PDF
    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    # Logo (ajusta el path de tu logo PNG)
    logo_path = os.path.join("static", "imagenes", "logo.png")
    if os.path.exists(logo_path):
        p.drawImage(logo_path, x=2 * cm, y=height - 4 * cm, width=4 * cm, height=4 * cm, preserveAspectRatio=True)

    # Nombre de empresa
    p.setFont("Helvetica-Bold", 14)
    p.drawString(7 * cm, height - 2 * cm, "Wiracocha Perú Travel & Expeditions S.R.L.")
    p.setFont("Helvetica", 12)
    p.drawString(7 * cm, height - 2.8 * cm, "Huaraz 2025")

    # Fecha actual
    p.setFont("Helvetica", 10)
    p.drawString(2 * cm, height - 5 * cm, f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}")

    # Contenido de ejemplo
    p.setFont("Helvetica-Bold", 12)
    p.drawString(2 * cm, height - 6 * cm, "Reporte de Ventas Totales")

    # Aquí podrías agregar más datos dinámicos del reporte si quieres
    # ...

    # Finalizar el PDF
    p.showPage()
    p.save()
    return response




def reporte_venta_pdf(request):
    tipo = request.GET.get('tipo_filtro')
    valor = (
        request.GET.get('fecha_dia') or 
        request.GET.get('fecha_mes') or 
        request.GET.get('fecha_anio')
    )

    ventas = Ventas.objects.select_related(
        'idreservas__idclientes__idpersonas',
        'idreservas__idclientes__idempresas'
    ).all()

    if tipo == 'dia':
        try:
            fecha = datetime.strptime(valor, "%Y-%m-%d").date()
            ventas = ventas.filter(fechaventa=fecha)
        except:
            pass
    elif tipo == 'mes':
        try:
            anio, mes = valor.split('-')
            ventas = ventas.filter(fechaventa__year=anio, fechaventa__month=mes)
        except:
            pass
    elif tipo == 'anio':
        try:
            ventas = ventas.filter(fechaventa__year=valor)
        except:
            pass

    # Totales
    total_general = 0
    total_descuento = 0
    total_restante = 0

    for venta in ventas:
        total_general += venta.pagofinal or 0
        total_descuento += venta.descuento or 0
        total_restante += venta.restantepago or 0

    # Crear PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="reporte_ventas.pdf"'
    p = canvas.Canvas(response, pagesize=letter)
    width, height = letter

    # Logo
    logo_path = os.path.join(settings.BASE_DIR, 'static/img/logo.png')
    if os.path.exists(logo_path):
        p.drawImage(logo_path, 40, 720, width=100, height=50)

    # Títulos
    p.setFont("Helvetica-Bold", 12)
    p.drawString(150, 770, "Wiracocha Perú Travel & Expeditions S.R.L. Huaraz 2025")
    p.setFont("Helvetica-Bold", 14)
    p.drawString(200, 750, "Reporte de Ventas")

    # Tabla
    data = [["Código", "Cliente", "Fecha", "Total", "Desc.", "Restante", "Compró"]]

    for venta in ventas:
        cliente = ""
        if venta.idreservas.idclientes.idpersonas:
            persona = venta.idreservas.idclientes.idpersonas
            cliente = f"{persona.nombres} {persona.apellido1}"
        elif venta.idreservas.idclientes.idempresas:
            cliente = venta.idreservas.idclientes.idempresas.nomenpresa

        servicios = DetallesVentas.objects.filter(idventas=venta)
        comprados = ", ".join([d.idservicios.nomproduc for d in servicios])

        data.append([
            venta.codigo_venta,
            cliente,
            venta.fechaventa.strftime('%Y-%m-%d'),
            f"S/ {venta.pagofinal:.2f}",
            f"S/ {venta.descuento:.2f}",
            f"S/ {venta.restantepago:.2f}",
            comprados
        ])

    data.append([
        "Totales",
        "",
        "",
        f"S/ {total_general:.2f}",
        f"S/ {total_descuento:.2f}",
        f"S/ {total_restante:.2f}",
        ""
    ])

    table = Table(data, colWidths=[60, 100, 70, 60, 60, 60, 130])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
    ]))
    table.wrapOn(p, width, height)
    table.drawOn(p, 30, 80)

    p.showPage()
    p.save()
    return response

def ver_venta(request, id):
    # La plantilla 'ventas/ver_venta.html' no existe; se usa la vista de detalle que sí existe.
    return redirect('verdetalle_venta', idventas=id)


def boleta_venta(request, venta_id):
    venta = get_object_or_404(Ventas, pk=venta_id)
    detalles = DetallesVentas.objects.filter(idventas=venta)

    # Mensaje que aparecerá al escanear el QR
    texto_qr = (
        "🏞️ ¡Gracias por su compra en Wiracocha Perú Travel!\n"
        "🌄 Te esperamos con más aventuras inolvidables.\n"
        "🧭 www.wiracochaperu.com"
    )

    # Crear QR
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H)
    qr.add_data(texto_qr)
    qr.make(fit=True)
    img_qr = qr.make_image(fill_color="black", back_color="white").convert('RGB')

   
    
    try:
        from PIL import Image
        logo = Image.open(os.path.join(settings.BASE_DIR, 'turismo', 'static', 'img', 'logo.png')).convert('RGBA')
        logo = logo.resize((60, 60))
        pos = (
            (img_qr.size[0] - logo.size[0]) // 2,
            (img_qr.size[1] - logo.size[1]) // 2
        )
        img_qr.paste(logo, pos)
    except Exception as e:
        print("⚠️ No se pudo insertar el logo:", e)

    # Convertir a base64
    buffer = BytesIO()
    img_qr.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    qr_url = f"data:image/png;base64,{qr_base64}"

    return render(request, 'reportes/boleta.html', {
    'venta': venta,
    'servicios': servicios,
    'venta_url':  'https://wiracochaperutravel.com/'
})

def comprimir_reporte(request):
    tipo_filtro = request.GET.get('tipo_filtro', '').strip()
    fecha_valor = request.GET.get(f'fecha_{tipo_filtro}', '').strip()
    ventas = Ventas.objects.all()

    # --- APLICAR FILTRO DE FECHA ---
    if tipo_filtro and fecha_valor:
        try:
            if tipo_filtro == 'dia':
                fecha = datetime.strptime(fecha_valor, "%Y-%m-%d").date()
                ventas = ventas.filter(fechaventa=fecha)
                print(f"[INFO] Filtrando por día: {fecha}")

            elif tipo_filtro == 'mes':
                # formato esperado: YYYY-MM
                anio, mes = map(int, fecha_valor.split('-'))
                ventas = ventas.filter(fechaventa__year=anio, fechaventa__month=mes)
                print(f"[INFO] Filtrando por mes: {anio}-{mes}")

            elif tipo_filtro == 'anio':
                anio = int(fecha_valor)
                ventas = ventas.filter(fechaventa__year=anio)
                print(f"[INFO] Filtrando por año: {anio}")

        except (ValueError, IndexError) as e:
            print(f"[ERROR] Filtro inválido: {e}")
            ventas = Ventas.objects.none()

    print(f"[INFO] Total ventas filtradas: {ventas.count()}")

    # --- TOTALES ---
    total_general = ventas.aggregate(Sum('pagofinal'))['pagofinal__sum'] or 0
    total_descuento = ventas.aggregate(Sum('descuento'))['descuento__sum'] or 0
    total_restante = ventas.aggregate(Sum('restantepago'))['restantepago__sum'] or 0

    # --- CONFIGURACIÓN PDF ---
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Reporte_Ventas.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter, topMargin=40, bottomMargin=40)
    elements = []
    styles = getSampleStyleSheet()

    # --- ENCABEZADO ---
    elements.append(Paragraph("Wiracocha Perú Travel & Expeditions S.R.L. - Huaraz 2025", styles['Title']))
    elements.append(Paragraph("Reporte de Ventas", styles['Heading2']))
    elements.append(Paragraph(f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # --- TABLA DE VENTAS ---
    data = [["CÓDIGO", "CLIENTE", "FECHA", "TOTAL", "DESC.", "RESTANTE", "COMPRÓ"]]

    for venta in ventas:
        cliente = "-"
        if venta.idreservas.idclientes.idpersonas:
            p = venta.idreservas.idclientes.idpersonas
            cliente = f"{p.nombres} {p.apellido1}"
        elif venta.idreservas.idclientes.idempresas:
            cliente = venta.idreservas.idclientes.idempresas.nomenpresa

        productos = ", ".join([d.idservicios.nomproduc for d in venta.detallesventas_set.all()])[:50]

        data.append([
            venta.codigo_venta,
            cliente[:25],
            venta.fechaventa.strftime('%d/%m/%Y'),
            f"S/. {venta.pagofinal:.2f}",
            f"S/. {venta.descuento:.2f}",
            f"S/. {venta.restantepago:.2f}",
            productos
        ])

    table = Table(data, repeatRows=1, colWidths=[60, 100, 70, 60, 50, 60, 120])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dbeaf5')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 15))

    # --- TOTALES ---
    totales_data = [
        ["TOTAL VENTAS:", f"S/. {total_general:.2f}"],
        ["TOTAL DESCUENTO:", f"S/. {total_descuento:.2f}"],
        ["TOTAL RESTANTE:", f"S/. {total_restante:.2f}"],
    ]
    totales_table = Table(totales_data, colWidths=[150, 100])
    totales_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.3, colors.grey),
    ]))

    elements.append(totales_table)
    doc.build(elements)
    return response


def reporte_transporte(request):
    tipo_filtro = request.GET.get('tipo_filtro')
    fecha_dia = request.GET.get('fecha_dia')
    fecha_mes = request.GET.get('fecha_mes')
    fecha_anio = request.GET.get('fecha_anio')
    
    transportes = Transportes.objects.select_related('idestados_trasportes', 'idproveedores__idempresas')
    valor_filtro = ''

    if tipo_filtro:
        if tipo_filtro == 'dia' and fecha_dia:
            try:
                fecha = datetime.strptime(fecha_dia, '%Y-%m-%d').date()
                transportes = transportes.filter(fecharevi=fecha)
                valor_filtro = fecha_dia
            except ValueError:
                transportes = transportes.none()
        elif tipo_filtro == 'mes' and fecha_mes:
            try:
                # El input month envía formato YYYY-MM
                year, month = fecha_mes.split('-')
                transportes = transportes.filter(fecharevi__year=int(year), fecharevi__month=int(month))
                valor_filtro = fecha_mes
            except (ValueError, AttributeError):
                transportes = transportes.none()
        elif tipo_filtro == 'anio' and fecha_anio:
            try:
                anio = int(fecha_anio)
                transportes = transportes.filter(fecharevi__year=anio)
                valor_filtro = fecha_anio
            except ValueError:
                transportes = transportes.none()

    context = {
        'transportes': transportes,
        'tipo_filtro': tipo_filtro,
        'valor_filtro': valor_filtro,
        'total_transportes': transportes.count()
    }
    return render(request, 'reportes/reporte_transporte.html', context)


def imprimir_transporte_pdf(request):
    tipo_filtro = request.GET.get('tipo_filtro')
    fecha_dia = request.GET.get('fecha_dia')
    fecha_mes = request.GET.get('fecha_mes')
    fecha_anio = request.GET.get('fecha_anio')
    
    transportes = Transportes.objects.select_related('idestados_trasportes', 'idproveedores__idempresas')

    # Aplicar filtros
    if tipo_filtro:
        if tipo_filtro == 'dia' and fecha_dia:
            try:
                fecha = datetime.strptime(fecha_dia, '%Y-%m-%d').date()
                transportes = transportes.filter(fecharevi=fecha)
            except ValueError:
                transportes = transportes.none()
        elif tipo_filtro == 'mes' and fecha_mes:
            try:
                year, month = fecha_mes.split('-')
                transportes = transportes.filter(fecharevi__year=int(year), fecharevi__month=int(month))
            except (ValueError, AttributeError):
                transportes = transportes.none()
        elif tipo_filtro == 'anio' and fecha_anio:
            try:
                anio = int(fecha_anio)
                transportes = transportes.filter(fecharevi__year=anio)
            except ValueError:
                transportes = transportes.none()

    # Configuración de respuesta HTTP con PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Reporte_Transportes.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    elements = []

    # Encabezado
    elements.append(Paragraph("Wiracocha Perú Travel & Expeditions S.R.L. - Huaraz 2025", styles['Title']))
    elements.append(Paragraph("Reporte de Transportes", styles['Heading2']))
    elements.append(Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 12))

    if not transportes:
        elements.append(Paragraph("No hay transportes registrados para este reporte.", styles['Normal']))
    else:
        # Tabla de transportes
        data = [["PLACA", "MARCA", "MODELO", "CAPACIDAD", "REVISIÓN", "ESTADO", "PROVEEDOR"]]

        for t in transportes:
            data.append([
                t.placa,
                t.marca,
                t.modelo,
                str(t.capacidad),
                t.fecharevi.strftime('%d/%m/%Y'),
                t.idestados_trasportes.nomesta,
                t.idproveedores.idempresas.nomenpresa
            ])

        tabla = Table(data, repeatRows=1, colWidths=[60, 80, 80, 60, 70, 80, 100])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dbeaf5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))

        elements.append(tabla)

    doc.build(elements)
    return response



def reporte_reserva(request):
    tipo_filtro = request.GET.get('tipo_filtro')
    fecha_dia = request.GET.get('fecha_dia')
    fecha_mes = request.GET.get('fecha_mes')
    fecha_anio = request.GET.get('fecha_anio')
    
    reservas = Reservas.objects.select_related(
        'idclientes__idpersonas', 'idclientes__idempresas',
        'idpaquetes', 'idestados_reservas'
    )
    valor_filtro = ''

    if tipo_filtro:
        if tipo_filtro == 'dia' and fecha_dia:
            try:
                fecha = datetime.strptime(fecha_dia, '%Y-%m-%d').date()
                reservas = reservas.filter(fechareser=fecha)
                valor_filtro = fecha_dia
            except ValueError:
                reservas = reservas.none()
        elif tipo_filtro == 'mes' and fecha_mes:
            try:
                # El input month envía formato YYYY-MM
                year, month = fecha_mes.split('-')
                reservas = reservas.filter(fechareser__year=int(year), fechareser__month=int(month))
                valor_filtro = fecha_mes
            except (ValueError, AttributeError):
                reservas = reservas.none()
        elif tipo_filtro == 'anio' and fecha_anio:
            try:
                anio = int(fecha_anio)
                reservas = reservas.filter(fechareser__year=anio)
                valor_filtro = fecha_anio
            except ValueError:
                reservas = reservas.none()

    context = {
        'reservas': reservas,
        'tipo_filtro': tipo_filtro,
        'valor_filtro': valor_filtro,
        'total_reservas': reservas.count(),
        'total_adelanto': reservas.aggregate(Sum('adelanto'))['adelanto__sum'] or 0
    }
    return render(request, 'reportes/reporte_reserva.html', context)

def imprimir_reserva_pdf(request):
    tipo_filtro = request.GET.get('tipo_filtro')
    fecha_dia = request.GET.get('fecha_dia')
    fecha_mes = request.GET.get('fecha_mes')
    fecha_anio = request.GET.get('fecha_anio')
    
    reservas = Reservas.objects.select_related(
        'idclientes__idpersonas',
        'idclientes__idempresas',
        'idpaquetes',
        'idestados_reservas'
    )

    # Aplicar filtros
    if tipo_filtro:
        if tipo_filtro == 'dia' and fecha_dia:
            try:
                fecha = datetime.strptime(fecha_dia, '%Y-%m-%d').date()
                reservas = reservas.filter(fechareser=fecha)
            except ValueError:
                reservas = reservas.none()
        elif tipo_filtro == 'mes' and fecha_mes:
            try:
                year, month = fecha_mes.split('-')
                reservas = reservas.filter(fechareser__year=int(year), fechareser__month=int(month))
            except (ValueError, AttributeError):
                reservas = reservas.none()
        elif tipo_filtro == 'anio' and fecha_anio:
            try:
                anio = int(fecha_anio)
                reservas = reservas.filter(fechareser__year=anio)
            except ValueError:
                reservas = reservas.none()

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Reporte_Reservas.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    elements = []

    # Encabezado
    elements.append(Paragraph("Wiracocha Perú Travel & Expeditions S.R.L. - Huaraz 2025", styles['Title']))
    elements.append(Paragraph("Reporte de Reservas", styles['Heading2']))
    elements.append(Paragraph(f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 12))

    if not reservas:
        elements.append(Paragraph("No hay reservas registradas.", styles['Normal']))
    else:
        # Encabezados de la tabla
        data = [["ID", "CLIENTE", "PAQUETE", "CANT.", "F. RESERVA", "F. VIAJE", "ADELANTO", "ESTADO"]]

        for r in reservas:
            if r.idclientes.idpersonas:
                cliente = f"{r.idclientes.idpersonas.nombres} {r.idclientes.idpersonas.apellido1}"
            elif r.idclientes.idempresas:
                cliente = r.idclientes.idempresas.nomenpresa
            else:
                cliente = "-"

            data.append([
                str(r.idreservas),
                cliente[:25],
                r.idpaquetes.nompaquete[:30],
                str(r.cantidadper),
                r.fechareser.strftime('%d/%m/%Y'),
                r.fechaviaje.strftime('%d/%m/%Y'),
                f"S/. {r.adelanto:.2f}",
                r.idestados_reservas.nomestado
            ])

        tabla = Table(data, repeatRows=1, colWidths=[35, 100, 100, 40, 60, 60, 60, 70])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dbeaf5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))

        elements.append(tabla)

    doc.build(elements)
    return response


def reporte_servicios(request):
    tipo_filtro = request.GET.get('tipo_filtro')
    categoria_filtro = request.GET.get('categoria_filtro')
    stock_filtro = request.GET.get('stock_filtro')
    
    servicios = Servicios.objects.select_related('idcat_servicios', 'idproveedores__idempresas')
    valor_filtro = ''

    if tipo_filtro:
        if tipo_filtro == 'categoria' and categoria_filtro:
            try:
                servicios = servicios.filter(idcat_servicios_id=categoria_filtro)
                valor_filtro = categoria_filtro
            except ValueError:
                servicios = servicios.none()
        elif tipo_filtro == 'stock' and stock_filtro:
            try:
                if stock_filtro == 'bajo':
                    servicios = servicios.filter(stock__lt=10)
                elif stock_filtro == 'medio':
                    servicios = servicios.filter(stock__gte=10, stock__lt=50)
                elif stock_filtro == 'alto':
                    servicios = servicios.filter(stock__gte=50)
                valor_filtro = stock_filtro
            except ValueError:
                servicios = servicios.none()

    # Obtener categorías para el filtro
    categorias = CategoriasServicios.objects.all()
    
    context = {
        'servicios': servicios,
        'categorias': categorias,
        'tipo_filtro': tipo_filtro,
        'valor_filtro': valor_filtro,
        'total_servicios': servicios.count()
    }
    return render(request, 'reportes/reporte_servicios.html', context)

def imprimir_servicios_pdf(request):
    tipo_filtro = request.GET.get('tipo_filtro')
    categoria_filtro = request.GET.get('categoria_filtro')
    stock_filtro = request.GET.get('stock_filtro')
    
    servicios = Servicios.objects.select_related('idcat_servicios', 'idproveedores__idempresas')

    # Aplicar filtros
    if tipo_filtro:
        if tipo_filtro == 'categoria' and categoria_filtro:
            try:
                servicios = servicios.filter(idcat_servicios_id=categoria_filtro)
            except ValueError:
                servicios = servicios.none()
        elif tipo_filtro == 'stock' and stock_filtro:
            try:
                if stock_filtro == 'bajo':
                    servicios = servicios.filter(stock__lt=10)
                elif stock_filtro == 'medio':
                    servicios = servicios.filter(stock__gte=10, stock__lt=50)
                elif stock_filtro == 'alto':
                    servicios = servicios.filter(stock__gte=50)
            except ValueError:
                servicios = servicios.none()

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Reporte_Servicios.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Wiracocha Perú Travel & Expeditions S.R.L. - Huaraz 2025", styles['Title']))
    elements.append(Paragraph("Reporte de Servicios", styles['Heading2']))
    elements.append(Paragraph(f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 12))

    if not servicios:
        elements.append(Paragraph("No hay servicios registrados.", styles['Normal']))
    else:
        data = [["#", "NOMBRE", "CATEGORÍA", "PROVEEDOR", "STOCK", "PRECIO (S/.)"]]
        for i, s in enumerate(servicios, start=1):
            data.append([
                str(i),
                s.nomproduc[:30],
                s.idcat_servicios.catservi,
                s.idproveedores.idempresas.nomenpresa,
                str(s.stock),
                f"{s.precioreferencial:.2f}"
            ])

        tabla = Table(data, repeatRows=1, colWidths=[25, 120, 100, 100, 50, 60])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dbeaf5')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))

        elements.append(tabla)

    doc.build(elements)
    return response

def reporte_resumen_general(request):
    data = {
        'total_reservas': Reservas.objects.count(),
        'total_ventas': Ventas.objects.count(),
        'total_clientes': Clientes.objects.count(),
        'total_servicios': Servicios.objects.count(),
        'total_transportes': Transportes.objects.count(),
        'total_paquetes': Paquetes.objects.count(),
        'total_colaboradores': Colaboradores.objects.count(),
    }
    return render(request, 'reportes/resumen_general.html', data)

def imprimir_resumen_general(request):
    # Totales
    total_reservas = Reservas.objects.count()
    total_ventas = Ventas.objects.count()
    total_clientes = Clientes.objects.count()
    total_servicios = Servicios.objects.count()
    total_transportes = Transportes.objects.count()
    total_paquetes = Paquetes.objects.count()
    total_colaboradores = Colaboradores.objects.count()

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Resumen_General.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    elements = []

    # Encabezado
    elements.append(Paragraph("Wiracocha Perú Travel & Expeditions S.R.L. - Huaraz 2025", styles['Title']))
    elements.append(Paragraph("Resumen General del Sistema", styles['Heading2']))
    elements.append(Paragraph(f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # Tabla con totales
    data = [
        ["SECCIÓN", "TOTAL"],
        ["Reservas", str(total_reservas)],
        ["Ventas", str(total_ventas)],
        ["Clientes", str(total_clientes)],
        ["Servicios", str(total_servicios)],
        ["Transportes", str(total_transportes)],
        ["Paquetes", str(total_paquetes)],
        ["Colaboradores", str(total_colaboradores)],
    ]

    tabla = Table(data, colWidths=[200, 150])
    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#b6d7a8')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(tabla)
    doc.build(elements)

    return response


def conclusion (request):
    return render(request, 'conlusiones/conclusion.html')