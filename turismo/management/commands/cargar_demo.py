"""Carga datos de ejemplo (ficticios) para probar el sistema.
Uso: python manage.py cargar_demo
Usuarios demo: admin / demo1234  y  empleado / demo1234
"""
from datetime import date, time, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import connection, transaction
from turismo.models import *


class Command(BaseCommand):
    help = "Carga datos de ejemplo ficticios (idempotente)"

    @transaction.atomic
    def handle(self, *a, **o):
        if Usuarios.objects.filter(nomusuario='admin').exists():
            self.stdout.write("Los datos demo ya existen."); return
        g = lambda M, **k: M.objects.get_or_create(**k)[0]
        dni = g(TiposDocs, nombre_doc='DNI'); pas = g(TiposDocs, nombre_doc='Pasaporte')
        rol_admin = g(RolesColaboradores, nomroles='Administrador')
        rol_emp = g(RolesColaboradores, nomroles='Empleado')
        activo = g(EstadosColaboradores, nomtipo='Activo')
        g(EstadosColaboradores, nomtipo='Inactivo')

        def persona(n, a1, a2, tel, mail, doc, nro):
            return Personas.objects.create(nombres=n, apellido1=a1, apellido2=a2, telefono=tel,
                                           correo=mail, idtipos_docs=doc, nrodoc=nro)
        c_admin = Colaboradores.objects.create(direccion='Av. Demo 123, Cusco', idestados_colaboradores=activo, idroles=rol_admin,
            idpersonas=persona('Ana', 'Quispe', 'Rojas', '900000001', 'ana@ejemplo.com', dni, '10000001'))
        c_emp = Colaboradores.objects.create(direccion='Jr. Ejemplo 45, Cusco', idestados_colaboradores=activo, idroles=rol_emp,
            idpersonas=persona('Luis', 'Mamani', 'Flores', '900000002', 'luis@ejemplo.com', dni, '10000002'))
        with connection.cursor() as cur:
            for nom, col in (('admin', c_admin), ('empleado', c_emp)):
                cur.execute("INSERT INTO usuarios(nomusuario, contra, idcolaboradores_id) VALUES (%s, AES_ENCRYPT(%s, 'pass'), %s)",
                            [nom, 'demo1234', col.idcolaboradores])

        # Clientes
        t_nat = g(TiposClientes, nombretip='Natural'); t_emp = g(TiposClientes, nombretip='Empresa')
        rs = g(RazonesSociales, nomrazon='Sociedad Anónima Cerrada', abreviatura='S.A.C.')
        emp_cli = Empresas.objects.create(nomenpresa='Viajes Andes SAC', ruc='20123456789', celempresa='900000010',
                                          dirempresa='Av. Sol 100', giro='Agencia de viajes', idrazonsocial=rs)
        cli1 = Clientes.objects.create(nacionalidad='Peruana', idtipos_clientes=t_nat,
            idpersonas=persona('María', 'Torres', 'Díaz', '900000003', 'maria@ejemplo.com', dni, '10000003'))
        cli2 = Clientes.objects.create(nacionalidad='Alemana', idtipos_clientes=t_nat,
            idpersonas=persona('Hans', 'Weber', None, '900000004', 'hans@ejemplo.com', pas, 'C01X00T47'))
        Clientes.objects.create(nacionalidad='Peruana', idtipos_clientes=t_emp, idempresas=emp_cli)

        # Proveedores / transporte / servicios
        prov_emp = Empresas.objects.create(nomenpresa='Transportes Inti EIRL', ruc='20987654321', celempresa='900000011',
                                           dirempresa='Av. Cultura 500', giro='Transporte turístico', idrazonsocial=rs)
        ts_tr = g(TiposServicios, nomservicio='Transporte'); ts_al = g(TiposServicios, nomservicio='Alimentación')
        ep = g(EstadosProveedores, nomesta='Activo')
        prov = Proveedores.objects.create(detalleprov='Buses y vans turísticas', idtipos_servicios=ts_tr,
                                          idestados_proveedores=ep, idempresas=prov_emp)
        prov2 = Proveedores.objects.create(detalleprov='Catering de montaña', idtipos_servicios=ts_al,
                                           idestados_proveedores=ep, idempresas=prov_emp)
        et = g(EstadosTransportes, nomesta='Operativo')
        bus = Transportes.objects.create(placa='ABC123', marca='Mercedes', modelo='Sprinter', capacidad=18,
            fecharevi=date.today() + timedelta(days=90), costotrans=Decimal('350.00'), obsertrans='Buen estado',
            idestados_trasportes=et, idproveedores=prov)
        cat = g(CategoriasServicios, catservi='Turismo')
        s1 = Servicios.objects.create(nomproduc='Guía profesional', desproduc='Guía bilingüe', stock=20,
            precioreferencial=Decimal('80.00'), idcat_servicios=cat, idproveedores=prov)
        s2 = Servicios.objects.create(nomproduc='Almuerzo box', desproduc='Almuerzo para caminata', stock=100,
            precioreferencial=Decimal('25.00'), idcat_servicios=cat, idproveedores=prov2)

        # Paquetes
        dif = g(NivelesDificultades, nomdicultad='Moderado'); g(NivelesDificultades, nomdicultad='Fácil')
        tp = g(TiposPaquetes, nomtipo='Aventura')
        dur = g(DuracionesPaquetes, nombredur='2 días / 1 noche', nrodias=2, nronoches=1)
        dur1 = g(DuracionesPaquetes, nombredur='1 día', nrodias=1, nronoches=0)
        temp = g(Temporadas, meses='Mayo a Setiembre')
        ep_ = g(EstadosPaquetes, tipoesta='Disponible'); g(EstadosPaquetes, tipoesta='Agotado')
        tpq = TemporadasPaquetes.objects.create(idtemporadas=temp, idestados_paquetes=ep_, condicionestemp='Temporada seca')
        pq1 = Paquetes.objects.create(nompaquete='Machu Picchu Express', descpaquete='Visita a la ciudadela inca con guía.',
            preciopaquete=Decimal('450.00'), idniveles_dificultades=dif, idtipos_paquetes=tp, idduraciones_paquetes=dur, idtempradas_paquetes=tpq)
        pq2 = Paquetes.objects.create(nompaquete='Montaña de 7 Colores', descpaquete='Caminata a Vinicunca.',
            preciopaquete=Decimal('180.00'), idniveles_dificultades=dif, idtipos_paquetes=tp, idduraciones_paquetes=dur1, idtempradas_paquetes=tpq)
        for pq, dest in ((pq1, 'Aguas Calientes'), (pq2, 'Vinicunca')):
            Itinerarios.objects.create(numdia=1, horaini=time(5, 0), horafin=time(18, 0), actividades='Traslado, caminata y retorno',
                                       ptencuentro='Plaza de Armas', destino=dest, idpaquetes=pq)
            PaquetesServicios.objects.create(idpaquetes=pq, idservicios=s1, cantproduc=1, incluido=True)
            PaquetesServicios.objects.create(idpaquetes=pq, idservicios=s2, cantproduc=1, incluido=True)
            PaquetesTransportes.objects.create(idpaquetes=pq, idtransportes=bus, incluyetrans=True)

        # Reservas y ventas
        conf = g(EstadosReservas, nomestado='Confirmada'); g(EstadosReservas, nomestado='Pendiente'); g(EstadosReservas, nomestado='Cancelada')
        metodo = g(MetodosPagos, tipometodo='Efectivo'); g(MetodosPagos, tipometodo='Tarjeta'); g(MetodosPagos, tipometodo='Yape')
        pagado = g(EstadosPagos, nompagoesta='Pagado'); g(EstadosPagos, nompagoesta='Pendiente')
        for i, (cli, pq) in enumerate(((cli1, pq1), (cli2, pq2), (cli2, pq1))):
            r = Reservas.objects.create(cantidadper=2, fechareser=date.today(), fechaviaje=date.today() + timedelta(days=10 + i),
                adelanto=Decimal('100.00'), idclientes=cli, idestados_reservas=conf, idpaquetes=pq)
            ReservasTransportes.objects.create(idreservas=r, idtransportes=bus, cantidad_ocupada=2)
            sub = pq.preciopaquete * 2; igv = (sub * Decimal('0.18')).quantize(Decimal('0.01'))
            v = Ventas.objects.create(codigo_venta=f'VENTA-{date.today().year}-{i+1:03d}', fechaventa=date.today(),
                subtotalventa=sub, igv=igv, restantepago=sub + igv - 100, descuento=Decimal('0.00'), pagofinal=sub + igv,
                idmetodos_pagos=metodo, idreservas=r, idcolaboradores=c_emp, idestados_pagos=pagado)
            DetallesVentas.objects.create(preciounitario=s1.precioreferencial, cantidad=1, subtotalservi=s1.precioreferencial,
                                          idservicios=s1, idventas=v)
        self.stdout.write(self.style.SUCCESS("Datos demo cargados. Usuarios: admin / demo1234 y empleado / demo1234"))
