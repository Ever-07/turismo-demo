from django.db import models

# Create your models here.

class TiposDocs(models.Model):
    idtipos_docs = models.AutoField(primary_key=True)
    nombre_doc = models.CharField(max_length=45, verbose_name="Tipo de documento")

    class Meta:
        db_table = 'tipos_docs'

    def __str__(self):
        return self.nombre_doc


class Personas(models.Model):
    idpersonas = models.AutoField(primary_key=True)
    nombres = models.CharField(max_length=20, verbose_name="Nombres")
    apellido1 = models.CharField(max_length=25, verbose_name="Apellido paterno")
    apellido2 = models.CharField(max_length=25, blank=True, null=True, verbose_name="Apellido materno")
    telefono = models.CharField(max_length=9, verbose_name="Teléfono")
    correo = models.EmailField(max_length=45, verbose_name="Correo electrónico")
    idtipos_docs = models.ForeignKey(TiposDocs, on_delete=models.PROTECT, verbose_name="Tipo de documento")
    nrodoc = models.CharField(max_length=12, verbose_name="N° de documento")
    

    class Meta:
        db_table = 'personas'

    def __str__(self):
        fila_persona = ""+ self.nombres +" "+ "" + f"{self.apellido1} {self.apellido2 if self.apellido2 else ''}"
        return fila_persona
    


class RazonesSociales(models.Model):
    idrazonsocial = models.AutoField(primary_key=True)
    nomrazon = models.CharField(max_length=50, verbose_name="Nombre de razón social")
    abreviatura = models.CharField(max_length=45, verbose_name="Abreviatura")

    class Meta:
        db_table = 'razones_sociales'

    def __str__(self):
        return self.nomrazon


class Empresas(models.Model):
    idempresas = models.AutoField(primary_key=True)
    nomenpresa = models.CharField(max_length=50, verbose_name="Nombre de la empresa")
    ruc = models.CharField(max_length=11, verbose_name="RUC")
    celempresa = models.CharField(max_length=9, verbose_name="Celular de empresa")
    dirempresa = models.CharField(max_length=50, verbose_name="Dirección de empresa")
    giro = models.TextField(verbose_name="Giro de negocio")
    idrazonsocial = models.ForeignKey(RazonesSociales, on_delete=models.PROTECT, verbose_name="Razón social")

    class Meta:
        db_table = 'empresas'

    def __str__(self):
        return self.nomenpresa


class TiposClientes(models.Model):
    idtipos_clientes = models.AutoField(primary_key=True)
    nombretip = models.CharField(max_length=8, verbose_name="Tipo de cliente")

    class Meta:
        db_table = 'tipos_clientes'

    def __str__(self):
        return self.nombretip


class Clientes(models.Model):
    idclientes = models.AutoField(primary_key=True)
    nacionalidad = models.CharField(max_length=30, verbose_name="Nacionalidad")
    idtipos_clientes = models.ForeignKey(TiposClientes, on_delete=models.PROTECT, verbose_name="Tipo de cliente")
    idpersonas = models.ForeignKey(Personas, on_delete=models.PROTECT, blank=True, null=True, verbose_name="Persona natural")
    idempresas = models.ForeignKey(Empresas, on_delete=models.PROTECT, blank=True, null=True, verbose_name="Empresa cliente")

    class Meta:
        db_table = 'clientes'

    def __str__(self):
        if self.idpersonas:
            return f" {self.idpersonas}"
        elif self.idempresas:
            return f" {self.idempresas}"
        return "Cliente sin datos"

class EstadosReservas(models.Model):
    idestados_reservas = models.AutoField(primary_key=True)
    nomestado = models.CharField(max_length=10, verbose_name="Estado de reserva")

    class Meta:
        db_table = 'estados_reservas'

    def __str__(self):
        return self.nomestado


class NivelesDificultades(models.Model):
    idniveles_dificultades = models.AutoField(primary_key=True)
    nomdicultad = models.CharField(max_length=20, verbose_name="Nivel de dificultad")

    class Meta:
        db_table = 'niveles_dificultades'

    def __str__(self):
        return self.nomdicultad


class TiposPaquetes(models.Model):
    idtipos_paquetes = models.AutoField(primary_key=True)
    nomtipo = models.CharField(max_length=15, verbose_name="Tipo de paquete")

    class Meta:
        db_table = 'tipos_paquetes'

    def __str__(self):
        return self.nomtipo


class DuracionesPaquetes(models.Model):
    idduraciones_paquetes = models.AutoField(primary_key=True)
    nombredur = models.CharField(max_length=30, verbose_name="Duración")
    nrodias = models.IntegerField(verbose_name="Número de días")
    nronoches = models.IntegerField(verbose_name="Número de noches")

    class Meta:
        db_table = 'duraciones_paquetes'

    def __str__(self):
        return self.nombredur


class Temporadas(models.Model):
    idtemporadas = models.AutoField(primary_key=True)
    meses = models.TextField(verbose_name="Meses")

    class Meta:
        db_table = 'temporadas'
    

    def __str__(self):
        return self.meses


class EstadosPaquetes(models.Model):
    idestados_paquetes = models.AutoField(primary_key=True)
    tipoesta = models.CharField(max_length=15, verbose_name="Estado del paquete")

    class Meta:
        db_table = 'estados_paquetes'

    def __str__(self):
        return self.tipoesta


class TemporadasPaquetes(models.Model):
    idtempradas_paquetes = models.AutoField(primary_key=True)
    idtemporadas = models.ForeignKey(Temporadas, on_delete=models.PROTECT, verbose_name="Temporada")
    idestados_paquetes = models.ForeignKey(EstadosPaquetes, on_delete=models.PROTECT, verbose_name="Estado del paquete")
    condicionestemp = models.TextField(verbose_name="Condiciones")

    class Meta:
        db_table = 'temporadas_paquetes'
    def __str__(self):
        return f"{self.idtemporadas} - Estado: {self.idestados_paquetes}"

  


class Paquetes(models.Model):
    idpaquetes = models.AutoField(primary_key=True)
    nompaquete = models.TextField(verbose_name="Nombre del paquete")
    imagen= models.ImageField(upload_to='imagenes/', verbose_name="Flayer del paquete", null=True)
    descpaquete = models.TextField(verbose_name="Descripción")
    preciopaquete = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio")
    idniveles_dificultades = models.ForeignKey(NivelesDificultades, on_delete=models.PROTECT, verbose_name="Dificultad")
    idtipos_paquetes = models.ForeignKey(TiposPaquetes, on_delete=models.PROTECT, verbose_name="Tipo de paquete")
    idduraciones_paquetes = models.ForeignKey(DuracionesPaquetes, on_delete=models.PROTECT, verbose_name="Duración")
    idtempradas_paquetes = models.ForeignKey(TemporadasPaquetes, on_delete=models.PROTECT, verbose_name="Temporada asignada")

    class Meta:
        db_table = 'paquetes'

    def __str__(self):
        return self.nompaquete
    def delete(self, using = None, keep_parents = False):
        self.imagen.storage.delete(self.imagen.name)  # Elimina la imagen del sistema de archivos
        super().delete()

class Reservas(models.Model):
    idreservas = models.AutoField(primary_key=True)
    cantidadper = models.IntegerField(verbose_name="Cantidad de personas")
    fechareser = models.DateField(verbose_name="Fecha de reserva")
    fechaviaje = models.DateField(verbose_name="Fecha de viaje")
    adelanto = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Adelanto")
    idclientes = models.ForeignKey('Clientes', on_delete=models.PROTECT, verbose_name="Cliente")
    idestados_reservas = models.ForeignKey('EstadosReservas', on_delete=models.PROTECT, verbose_name="Estado de reserva")
    idpaquetes = models.ForeignKey('Paquetes', on_delete=models.PROTECT, verbose_name="Paquete")

    class Meta:
        db_table = 'reservas'

    def __str__(self):
        return f"Reserva {self.idreservas}"


class ReservasTransportes(models.Model):
    idreservas_transportes = models.AutoField(primary_key=True)
    idreservas = models.ForeignKey(Reservas, on_delete=models.PROTECT, verbose_name="Reserva")
    idtransportes = models.ForeignKey('Transportes', on_delete=models.PROTECT, verbose_name="Transporte")
    cantidad_ocupada = models.IntegerField(verbose_name="Cantidad ocupada")

    class Meta:
        db_table = 'reservas_transportes'

    def __str__(self):
        return f"ReservaTransporte #{self.idreservas_transportes}"


class EstadosColaboradores(models.Model):
    idestados_colaboradores = models.AutoField(primary_key=True)
    nomtipo = models.CharField(max_length=45, verbose_name="Estado del colaborador")

    class Meta:
        db_table = 'estados_colaboradores'

    def __str__(self):
        return self.nomtipo


class RolesColaboradores(models.Model):
    idroles = models.AutoField(primary_key=True)
    nomroles = models.CharField(max_length=40, verbose_name="Rol del colaborador")

    class Meta:
        db_table = 'roles_colaboradores'

    def __str__(self):
        return self.nomroles


class Colaboradores(models.Model):
    idcolaboradores = models.AutoField(primary_key=True)
    direccion = models.CharField(max_length=50, verbose_name="Dirección")
    idpersonas = models.ForeignKey('Personas', on_delete=models.PROTECT, verbose_name="Persona")
    idestados_colaboradores = models.ForeignKey(EstadosColaboradores, on_delete=models.PROTECT, verbose_name="Estado")
    idroles = models.ForeignKey(RolesColaboradores, on_delete=models.PROTECT, verbose_name="Rol")

    class Meta:
        db_table = 'colaboradores'

    def __str__(self):
        return f"{self.idpersonas} - {self.idroles}"


class Usuarios(models.Model):
    idusuarios = models.AutoField(primary_key=True)
    foto = models.ImageField(upload_to='imagenes/', verbose_name="Foto de perfil", null=True)
    nomusuario = models.CharField(max_length=30, verbose_name="Nombre de usuario")
    contra = models.BinaryField(verbose_name="Contraseña")  # Puede cambiarse por CharField + hash
    idcolaboradores = models.ForeignKey(Colaboradores, on_delete=models.PROTECT, verbose_name="Colaborador")

    class Meta:
        db_table = 'usuarios'

    def __str__(self):
        return self.nomusuario


class Contratos(models.Model):
    idcontratos = models.AutoField(primary_key=True)
    fechain = models.DateField(verbose_name="Fecha de inicio")
    fechafin = models.DateField(verbose_name="Fecha de fin")
    sueldo = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Sueldo")
    condiciones = models.TextField(verbose_name="Condiciones del contrato")
    idcolaboradores = models.ForeignKey(Colaboradores, on_delete=models.PROTECT, verbose_name="Colaborador")

    class Meta:
        db_table = 'contratos'

    def __str__(self):
        return f"Contrato #{self.idcontratos} - {self.idcolaboradores}"

class TiposServicios(models.Model):
    idtipos_servicios = models.AutoField(primary_key=True)
    nomservicio = models.CharField(max_length=30, verbose_name="Tipo de servicio")

    class Meta:
        db_table = 'tipos_servicios'

    def __str__(self):
        return self.nomservicio


class EstadosProveedores(models.Model):
    idestados_proveedores = models.AutoField(primary_key=True)
    nomesta = models.CharField(max_length=10, verbose_name="Estado del proveedor")

    class Meta:
        db_table = 'estados_proveedores'

    def __str__(self):
        return self.nomesta


class Proveedores(models.Model):
    idproveedores = models.AutoField(primary_key=True)
    detalleprov = models.TextField(verbose_name="Detalle del proveedor")
    idtipos_servicios = models.ForeignKey(TiposServicios, on_delete=models.PROTECT, verbose_name="Tipo de servicio")
    idestados_proveedores = models.ForeignKey(EstadosProveedores, on_delete=models.PROTECT, verbose_name="Estado")
    idempresas = models.ForeignKey('Empresas', on_delete=models.PROTECT, verbose_name="Empresa")

    class Meta:
        db_table = 'proveedores'

    def __str__(self):
        return f"Proveedor {self.idproveedores}"


class EstadosTransportes(models.Model):
    idestados_trasportes = models.AutoField(primary_key=True)
    nomesta = models.CharField(max_length=20, verbose_name="Estado del transporte")

    class Meta:
        db_table = 'estados_transportes'

    def __str__(self):
        return self.nomesta


class Transportes(models.Model):
    idtransportes = models.AutoField(primary_key=True)
    placa = models.CharField(max_length=7, verbose_name="Placa")
    marca = models.CharField(max_length=50, verbose_name="Marca")
    modelo = models.CharField(max_length=50, verbose_name="Modelo")
    capacidad = models.IntegerField(verbose_name="Capacidad")
    fecharevi = models.DateField(verbose_name="Fecha de revisión")
    costotrans = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Costo de transporte")
    obsertrans = models.TextField(verbose_name="Observaciones")
    idestados_trasportes = models.ForeignKey(EstadosTransportes, on_delete=models.PROTECT, verbose_name="Estado")
    idproveedores = models.ForeignKey(Proveedores, on_delete=models.PROTECT, verbose_name="Proveedor")

    class Meta:
        db_table = 'transportes'

    def __str__(self):
        return self.placa


class CategoriasServicios(models.Model):
    idcat_servicios = models.AutoField(primary_key=True)
    catservi = models.CharField(max_length=30, verbose_name="Categoría del servicio")

    class Meta:
        db_table = 'categorias_servicios'

    def __str__(self):
        return self.catservi


class Servicios(models.Model):
    idservicios = models.AutoField(primary_key=True)
    nomproduc = models.CharField(max_length=50, verbose_name="Nombre del servicio/producto")
    desproduc = models.TextField(verbose_name="Descripción")
    stock = models.IntegerField(verbose_name="Stock")
    precioreferencial = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio referencial")
    idcat_servicios = models.ForeignKey(CategoriasServicios, on_delete=models.PROTECT, verbose_name="Categoría")
    idproveedores = models.ForeignKey(Proveedores, on_delete=models.PROTECT, verbose_name="Proveedor")

    class Meta:
        db_table = 'servicios'

    def __str__(self):
        return self.nomproduc


class Itinerarios(models.Model):
    iditinerarios = models.AutoField(primary_key=True)
    numdia = models.IntegerField(verbose_name="Número de día")
    horaini = models.TimeField(verbose_name="Hora de inicio")
    horafin = models.TimeField(verbose_name="Hora de fin")
    actividades = models.TextField(verbose_name="Actividades")
    ptencuentro = models.TextField(verbose_name="Punto de encuentro")
    destino = models.TextField(verbose_name="Destino")
    idpaquetes = models.ForeignKey('Paquetes', on_delete=models.PROTECT, verbose_name="Paquete")

    class Meta:
        db_table = 'itinerarios'

    def __str__(self):
        return f"Itinerario Día {self.numdia} - {self.destino}"


class PaquetesServicios(models.Model):
    paquete_servicio = models.AutoField(primary_key=True)
    idpaquetes = models.ForeignKey('Paquetes', on_delete=models.PROTECT, verbose_name="Paquete")
    idservicios = models.ForeignKey(Servicios, on_delete=models.PROTECT, verbose_name="Servicio")
    cantproduc = models.IntegerField(verbose_name="Cantidad")
    incluido = models.BooleanField(verbose_name="Incluido")

    class Meta:
        db_table = 'paquetes_servicios'

    def __str__(self):
        return f"{self.idpaquetes} - {self.idservicios}"


class PaquetesTransportes(models.Model):
    idpaquetes_transportes = models.AutoField(primary_key=True)
    idtransportes = models.ForeignKey(Transportes, on_delete=models.PROTECT, verbose_name="Transporte")
    idpaquetes = models.ForeignKey('Paquetes', on_delete=models.PROTECT, verbose_name="Paquete")
    incluyetrans = models.BooleanField(verbose_name="Incluye transporte")

    class Meta:
        db_table = 'paquetes_transportes'

    def __str__(self):
        return f"{self.idpaquetes} - {self.idtransportes}"

class MetodosPagos(models.Model):
    idmetodos_pagos = models.AutoField(primary_key=True)
    tipometodo = models.CharField(max_length=20, verbose_name="Método de pago")

    class Meta:
        db_table = 'metodos_pagos'

    def __str__(self):
        return self.tipometodo


class EstadosPagos(models.Model):
    idestados_pagos = models.AutoField(primary_key=True)
    nompagoesta = models.CharField(max_length=30, verbose_name="Estado del pago")

    class Meta:
        db_table = 'estados_pagos'

    def __str__(self):
        return self.nompagoesta


class Ventas(models.Model):
    idventas = models.AutoField(primary_key=True)
    codigo_venta = models.CharField(max_length=30, verbose_name="Código de venta")
    fechaventa = models.DateField(verbose_name="Fecha de venta")
    subtotalventa = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Subtotal")
    igv = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="IGV")
    restantepago = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Restante por pagar")
    descuento = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Descuento")
    pagofinal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Pago final")
    idmetodos_pagos = models.ForeignKey(MetodosPagos, on_delete=models.PROTECT, verbose_name="Método de pago")
    idreservas = models.ForeignKey('Reservas', on_delete=models.PROTECT, verbose_name="Reserva")
    idcolaboradores = models.ForeignKey('Colaboradores', on_delete=models.PROTECT, verbose_name="Colaborador")
    idestados_pagos = models.ForeignKey(EstadosPagos, on_delete=models.PROTECT, verbose_name="Estado de pago")

    class Meta:
        db_table = 'ventas'

    def __str__(self):
        return f"Venta {self.codigo_venta}"


class DetallesVentas(models.Model):
    iddetalles_ventas = models.AutoField(primary_key=True)
    preciounitario = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio unitario")
    cantidad = models.IntegerField(verbose_name="Cantidad")
    subtotalservi = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Subtotal")
    idservicios = models.ForeignKey('Servicios', on_delete=models.PROTECT, verbose_name="Servicio")
    idventas = models.ForeignKey(Ventas, on_delete=models.PROTECT, verbose_name="Venta")

    class Meta:
        db_table = 'detalles_ventas'

    def __str__(self):
        return f"Detalle {self.iddetalles_ventas}"


class Funciones(models.Model):
    idfunciones = models.AutoField(primary_key=True)
    tiposfunciones = models.CharField(max_length=45, verbose_name="Función asignada")

    class Meta:
        db_table = 'funciones'

    def __str__(self):
        return self.tiposfunciones


class ReservasColaboradores(models.Model):
    idreservas_colaboradores = models.AutoField(primary_key=True)
    idcolaboradores = models.ForeignKey('Colaboradores', on_delete=models.PROTECT, verbose_name="Colaborador")
    idreservas = models.ForeignKey('Reservas', on_delete=models.PROTECT, verbose_name="Reserva")
    idfunciones = models.ForeignKey(Funciones, on_delete=models.PROTECT, verbose_name="Función")

    class Meta:
        db_table = 'reservas_colaboradores'

    def __str__(self):
        return f"{self.idcolaboradores} en {self.idreservas} como {self.idfunciones}"
