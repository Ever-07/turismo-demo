from django.urls import path
from . import views

from django.http import JsonResponse
from .views import reporte_venta_pdf


from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('iniciar-sesion', views.login, name='login'),
    path('cerrar-sesion', views.logout_usuario, name='logout'),
    path('usuarios', views.usuarios, name='usuarios'),
    path('usuarios/crear', views.crear_usuario, name='crear_usuario'),
    path('usuarios/editar/<int:idusuarios>/', views.editar_usuario, name='editar_usuario'),
    path('usuarios/baja/<int:idusuarios>/', views.dar_baja_usuario, name='dar_baja_usuario'),
    path('usuarios/miper-perfil', views.miperfil, name='mi_perfil'),
    path('usuarios/editar-perfil', views.editar_perfil_pagina, name='editar_perfil_pagina'),
    path('usuarios/cambiar-foto', views.cambiar_foto_pagina, name='cambiar_foto_pagina'),
    path('usuarios/cambiar-password', views.cambiar_password_pagina, name='cambiar_password_pagina'),
    path('colaboradores', views.trabajadores, name='trabajadores'),
    path('colaboradores/crear', views.crear_trabajador, name='crear_trabajador'),
    path('colaboradores/buscar-persona/', views.buscar_persona_ajax, name='buscar_persona_ajax'),
    path('colaboradores/editar/<int:idcolaboradores>', views.editar_trabajador, name='editar_trabajador'),
    path('colaboradores/baja/<int:idcolaboradores>', views.dar_baja_trabajador, name='dar_baja_trabajador'),
    path('clientes', views.clientes, name='clientes'),
    path('clientes/crear', views.crear_cliente, name='crear_cliente'),
    path('clientes/editar/<int:idcliente>/', views.editar_cliente, name='editar_cliente'),
    path('transportes', views.transportes, name='transportes'),
    path('transportes/crear' ,views.crear_transportes, name='crear_transportes'), 
    path('transportes/editar/<int:idtransportes>/', views.editar_transportes, name='editar_transportes'),
    path('proveedores',views.proveedores, name='proveedores'),
    path('proveedores/crear',views.crear_proveedores, name='crear_proveedores'),
    path('proveedores/editar/<int:idproveedores>/', views.editar_proveedores, name='editar_proveedores'),
    path('empresas', views.empresas, name='empresas'),
    path('empresas/crear', views.crear_empresa, name='crear_empresa'),
    path('empresas/editar/<int:idempresas>/', views.editar_empresa, name='editar_empresa'),

    path('servicios', views.servicios, name='servicios'),
    path('servicios/crear', views.crear_servicio, name='crear_servicio'),
    path('servicios/editar/<int:idservicios>/', views.editar_servicio, name='editar_servicio'),

    path('paquetes', views.paquetes, name='paquetes'),
    path('paquetes/crear', views.crear_paquete, name='crear_paquete'),
    path('paquetes/detalle/<int:idpaquete>/', views.detalle_paquete, name='detalle_paquete'),
    path('paquetes/editar/<int:idpaquete>/', views.editar_paquete, name='editar_paquete'),
    path('paquetes/baja/<int:idpaquete>/', views.dar_baja_paquete, name='dar_baja_paquete'),
    path('reserva',views.reserva, name='reserva'),
    path('reserva/crear', views.crear_reserva, name='crear_reserva'),
    path('reserva/editar/<int:idreservas>/', views.editar_reserva, name='editar_reserva'),
    path('ventas', views.ventas, name='ventas'),
    path('ventas/crear', views.crear_venta, name='crear_venta'),
    path('ventas/editar/<int:idventa>/', views.editar_venta, name='editar_venta'),
    path('ventas/ver/<int:idventas>/', views.verdetalle_venta, name='verdetalle_venta'),
    path('reporte', views.vist_report, name='reportes'),
    path('venta/', views.reporte_venta, name='reporte_venta'),
    path('reportes/reporte_ventas/pdf/', views.generar_pdf_reporte, name='reporte_ventas_pdf'),
    path('reporte/pdf/', views.reporte_venta_pdf, name='generar_pdf_ventas'),
    path('venta/pdf/', views.reporte_venta_pdf, name='reporte_venta_pdf'),
    path('venta/ver/<int:id>/', views.ver_venta, name='ver_venta'),
  
    path('reportes/boleta/<int:venta_id>/', views.boleta_venta, name='boleta_venta'),
    path('reporte/ventas/pdf/', views.comprimir_reporte, name='comprimir_reporte'),
    path('reporte/transportes/', views.reporte_transporte, name='reporte_transporte'),
    
    path('reporte/transportes/pdf/', views.imprimir_transporte_pdf, name='imprimir_transporte'),

    path('reporte/reservas/', views.reporte_reserva, name='reporte_reserva'),
    path('reporte/reservas/pdf/', views.imprimir_reserva_pdf, name='imprimir_reserva'),
    path('reporte/servicios/', views.reporte_servicios, name='reporte_servicios'),
    path('reporte/servicios/pdf/', views.imprimir_servicios_pdf, name='imprimir_servicios'),
    path('reporte/resumen/', views.reporte_resumen_general, name='reporte_resumen_general'),
    path('reporte/resumen/pdf/', views.imprimir_resumen_general, name='imprimir_resumen_general'),
    path('conclusion' ,views.conclusion, name='conclusion'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)





