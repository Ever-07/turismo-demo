from django import forms
from .models import *
# from Crypto.Cipher import AES  # Comentado temporalmente
import base64

class personaForm(forms.ModelForm):
    class Meta:
        model = Personas
        fields = '__all__'
        widgets = {
            'nombres': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombres'
            }),
            'apellido1': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Apellido paterno'
            }),
            'apellido2': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Apellido materno'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Teléfono'
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Correo electrónico'
            }),
            'nrodoc': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de documento'
            }),
            'idtipos_docs': forms.Select(attrs={
                'class': 'form-select'
            })
        }
    
    def clean(self):
        cleaned_data = super().clean()
        tipo_doc = cleaned_data.get('idtipos_docs')
        nro_doc = cleaned_data.get('nrodoc')
        
        if tipo_doc and nro_doc:
            # Verificar si ya existe una persona con el mismo tipo y número de documento
            existing_persona = Personas.objects.filter(
                idtipos_docs=tipo_doc,
                nrodoc=nro_doc
            ).first()
            
            if existing_persona and not self.instance.pk:
                raise forms.ValidationError(
                    f"Ya existe una persona registrada con {tipo_doc.nombre_doc}: {nro_doc}"
                )
        
        return cleaned_data
        
class colaboradorForm(forms.ModelForm):
    class Meta:
        model = Colaboradores
        fields = ['direccion', 'idroles', 'idestados_colaboradores']  # Excluir idpersonas
        widgets = {
            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Dirección'
            }),
            'idroles': forms.Select(attrs={
                'class': 'form-select'
            }),
            'idestados_colaboradores': forms.Select(attrs={
                'class': 'form-select'
            })
        }
        
class contratoForm(forms.ModelForm):
    class Meta:
        model = Contratos
        fields = ['fechain', 'fechafin', 'sueldo', 'condiciones']  # Excluir idcolaboradores
        widgets = {
            'fechain': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'fechafin': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'sueldo': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Sueldo',
                'step': '0.01'
            }),
            'condiciones': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Condiciones del contrato',
                'rows': 4
            })
        }
        
class empresaForm(forms.ModelForm):
    class Meta:
        model = Empresas
        fields = '__all__'
        widgets = {
            'nomenpresa': forms.TextInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Nombre de la empresa'
            }),
            'ruc': forms.TextInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'RUC (11 dígitos)',
                'maxlength': '11'
            }),
            'celempresa': forms.TextInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Celular (9 dígitos)',
                'maxlength': '9'
            }),
            'dirempresa': forms.TextInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Dirección de la empresa'
            }),
            'giro': forms.Textarea(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Describa el giro de negocio',
                'rows': 4
            }),
            'idrazonsocial': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
        }

class clienteForm(forms.ModelForm):
    class Meta:
        model = Clientes
        fields = '__all__'

class usuarioForm(forms.ModelForm):
    class Meta:
        model = Usuarios
        fields = ['foto', 'nomusuario', 'idcolaboradores']
        widgets = {
            'foto': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'nomusuario': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el nombre de usuario'}),
            'idcolaboradores': forms.Select(attrs={'class': 'form-select'}),
        }
    
class EstadosTransportesForm(forms.ModelForm):
    class Meta:
        model = EstadosTransportes
        fields = '__all__'
        
class proveedoresForm(forms.ModelForm):
    class Meta:
        model = Proveedores
        fields='__all__'

class TransportesForm(forms.ModelForm):
    class Meta:
        model = Transportes
        fields = '__all__'

class NivelesDificultadForm(forms.ModelForm):
    class Meta:
        model = NivelesDificultades
        fields = '__all__'

class TipoPaquetesForm(forms.ModelForm):
    class Meta:
        model = TiposPaquetes
        fields = '__all__'

class DuracionPaquetesForm(forms.ModelForm):
    class Meta:
        model = DuracionesPaquetes
        fields = '__all__'

class TemporadasForm(forms.ModelForm):
    class Meta:
        model = Temporadas
        fields = '__all__'

class TemporadasPaquetesForm(forms.ModelForm):
    class Meta:
        model = TemporadasPaquetes
        fields = '__all__'

class EstadosPaquetesForm(forms.ModelForm):
    class Meta:
        model = EstadosPaquetes
        fields = '__all__'

class PaquetesForm(forms.ModelForm):
    class Meta:
        model = Paquetes
        fields = '__all__'
        widgets = {
            'imagen': forms.ClearableFileInput(attrs={'class': 'form-control-file'}),
        }
    
    def clean_imagen(self):
        imagen = self.cleaned_data.get('imagen')
        if imagen:
            # Aquí puedes agregar validaciones adicionales si es necesario
            return imagen
        return None
    



class EstadosReservasFrom(forms.ModelForm):
    class Meta:
        model = EstadosReservas
        fields = '__all__'


class ReservasTransportesForm(forms.ModelForm):
    class Meta:
        model = ReservasTransportes
        fields = ['idtransportes', 'cantidad_ocupada']
        widgets = {
            'cantidad_ocupada': forms.NumberInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Cantidad',
                'min': '1'
            }),
            'idtransportes': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
        }

# Formset para manejar múltiples transportes
ReservasTransportesFormSet = forms.modelformset_factory(
    ReservasTransportes,
    form=ReservasTransportesForm,
    fields=['idtransportes', 'cantidad_ocupada'],
    extra=1,
    can_delete=True
)

class ReservasForm(forms.ModelForm):
    class Meta:
        model = Reservas
        fields = '__all__'
        widgets = {
            'cantidadper': forms.NumberInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Cantidad de personas',
                'min': '1'
            }),
            'fechareser': forms.DateInput(attrs={
                'class': 'form-control shadow-sm',
                'type': 'date'
            }),
            'fechaviaje': forms.DateInput(attrs={
                'class': 'form-control shadow-sm',
                'type': 'date'
            }),
            'adelanto': forms.NumberInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Monto del adelanto',
                'step': '0.01',
                'min': '0'
            }),
            'idclientes': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
            'idestados_reservas': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
            'idpaquetes': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personalizar los labels
        self.fields['cantidadper'].label = 'Cantidad de Personas'
        self.fields['fechareser'].label = 'Fecha de Reserva'
        self.fields['fechaviaje'].label = 'Fecha de Viaje'
        self.fields['adelanto'].label = 'Adelanto (S/.)'
        self.fields['idclientes'].label = 'Cliente'
        self.fields['idestados_reservas'].label = 'Estado de Reserva'
        self.fields['idpaquetes'].label = 'Paquete Turístico'

class VentaForm(forms.ModelForm):
    class Meta:
        model = Ventas
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar solo las reservas que no tienen ventas asociadas
        self.fields['idreservas'].queryset = Reservas.objects.filter(ventas__isnull=True)

class EstadosPagosForm(forms.ModelForm):
    class Meta:
        model = EstadosPagos
        fields = '__all__'

class MetodosPagosForm(forms.ModelForm):
    class Meta:
        model = MetodosPagos
        fields = '__all__'
        
class TiposDocsForm(forms.ModelForm):
    class Meta:
        model = TiposDocs
        fields = '__all__'

class RazonesSocialesForm(forms.ModelForm):
    class Meta:
        model = RazonesSociales
        fields = '__all__'

class TiposClientesForm(forms.ModelForm):
    class Meta:
        model = TiposClientes
        fields = '__all__'

class RolesColaboradoresForm(forms.ModelForm):
    class Meta:
        model = RolesColaboradores
        fields = '__all__'

class EstadosColaboradoresForm(forms.ModelForm):
    class Meta:
        model = EstadosColaboradores
        fields = '__all__'

class CategoriasServiciosForm(forms.ModelForm):
    class Meta:
        model = CategoriasServicios
        fields = '__all__'

class ServiciosForm(forms.ModelForm):
    class Meta:
        model = Servicios
        fields = '__all__'

class PaquetesServiciosForm(forms.ModelForm):
    class Meta:
        model = PaquetesServicios
        fields = '__all__'

class PaquetesTransportesForm(forms.ModelForm):
    class Meta:
        model = PaquetesTransportes
        fields = '__all__'

class DetallesVentasForm(forms.ModelForm):
    class Meta:
        model = DetallesVentas
        fields = '__all__'

class ItinerariosForm(forms.ModelForm):
    class Meta:
        model = Itinerarios
        fields = '__all__'

# Formulario específico para itinerarios en creación de paquetes (sin campo idpaquetes)
class ItinerariosPaqueteForm(forms.ModelForm):
    class Meta:
        model = Itinerarios
        fields = ['numdia', 'horaini', 'horafin', 'actividades', 'ptencuentro', 'destino']
        widgets = {
            'numdia': forms.NumberInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Día del itinerario'
            }),
            'horaini': forms.TimeInput(attrs={
                'class': 'form-control shadow-sm',
                'type': 'time'
            }),
            'horafin': forms.TimeInput(attrs={
                'class': 'form-control shadow-sm',
                'type': 'time'
            }),
            'actividades': forms.Textarea(attrs={
                'class': 'form-control shadow-sm',
                'rows': 3,
                'placeholder': 'Describe las actividades del día'
            }),
            'ptencuentro': forms.Textarea(attrs={
                'class': 'form-control shadow-sm',
                'rows': 2,
                'placeholder': 'Punto de encuentro'
            }),
            'destino': forms.Textarea(attrs={
                'class': 'form-control shadow-sm',
                'rows': 2,
                'placeholder': 'Destino del día'
            }),
        }

class FuncionesForm(forms.ModelForm):
    class Meta:
        model = Funciones
        fields = '__all__'

class ReservasColaboradoresForm(forms.ModelForm):
    class Meta:
        model = ReservasColaboradores
        fields = ['idcolaboradores', 'idfunciones']
        widgets = {
            'idcolaboradores': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
            'idfunciones': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
        }

# Formset para manejar múltiples colaboradores
ReservasColaboradoresFormSet = forms.modelformset_factory(
    ReservasColaboradores,
    form=ReservasColaboradoresForm,
    fields=['idcolaboradores', 'idfunciones'],
    extra=1,
    can_delete=True
)

# Formulario específico para transportes en creación de paquetes (sin campo idpaquetes)
class PaquetesTransportesPaqueteForm(forms.ModelForm):
    class Meta:
        model = PaquetesTransportes
        fields = ['idtransportes', 'incluyetrans']
        widgets = {
            'idtransportes': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
            'incluyetrans': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

# Formulario específico para servicios en creación de paquetes (sin campo idpaquetes)
class PaquetesServiciosPaqueteForm(forms.ModelForm):
    class Meta:
        model = PaquetesServicios
        fields = ['idservicios', 'cantproduc', 'incluido']
        widgets = {
            'idservicios': forms.Select(attrs={
                'class': 'form-select shadow-sm'
            }),
            'cantproduc': forms.NumberInput(attrs={
                'class': 'form-control shadow-sm',
                'min': '1',
                'placeholder': 'Cantidad'
            }),
            'incluido': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
