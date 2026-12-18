from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(TiposDocs)
admin.site.register(Personas)
admin.site.register(EstadosColaboradores)
admin.site.register(RolesColaboradores)
admin.site.register(Colaboradores)
admin.site.register(Contratos)
admin.site.register(TiposClientes)
admin.site.register(RazonesSociales)
admin.site.register(Empresas)
admin.site.register(Clientes)
admin.site.register(Usuarios)

admin.site.register(EstadosTransportes)
admin.site.register(Transportes)
admin.site.register(Proveedores)
admin.site.register(TiposServicios)
admin.site.register(EstadosProveedores)

admin.site.register(TiposPaquetes)
admin.site.register(NivelesDificultades)
admin.site.register(Temporadas)
admin.site.register(TemporadasPaquetes)
admin.site.register(DuracionesPaquetes)
admin.site.register(Paquetes)
admin.site.register(EstadosPaquetes)
admin.site.register(PaquetesServicios)
admin.site.register(PaquetesTransportes)

admin.site.register(Reservas)
admin.site.register(EstadosReservas)

admin.site.register(Ventas)
admin.site.register(EstadosPagos)
admin.site.register(MetodosPagos)

admin.site.register(Servicios)
admin.site.register(CategoriasServicios)
admin.site.register(DetallesVentas)
admin.site.register(Itinerarios)
admin.site.register(ReservasTransportes)
admin.site.register(ReservasColaboradores)
admin.site.register(Funciones)
