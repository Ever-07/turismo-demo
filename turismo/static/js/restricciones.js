document.addEventListener('DOMContentLoaded', function () {
  // Convertir a mayúsculas todos los inputs de texto
  document.querySelectorAll('input[type="text"]').forEach(input => {
    input.addEventListener('input', function () {
      this.value = this.value.toUpperCase();
    });
  });

  // Validación de teléfono
  const telefono = document.querySelector('input[name="telefono"]');
  if (telefono) {
    telefono.addEventListener('input', function () {
      this.value = this.value.replace(/\D/g, '');
      if (this.value.length > 9) {
        this.value = this.value.slice(0, 9);
      }
      if (this.value.length === 1 && this.value[0] !== '9') {
        this.value = '';
      }
    });
  }

  // Validación de documento según tipo
  const tipoDocumento = document.querySelector('select[name="tipodocumento"]');
  const numeroDocumento = document.querySelector('input[name="nrodoc"]');
  if (tipoDocumento && numeroDocumento) {
    const aplicarLongitudMaxima = () => {
      const tipo = tipoDocumento.value;
      let maxLength = tipo === 'DNI' ? 8 : tipo === 'RUC' ? 11 : 20;
      numeroDocumento.value = numeroDocumento.value.replace(/\D/g, '').slice(0, maxLength);
    };
    numeroDocumento.addEventListener('input', aplicarLongitudMaxima);
    tipoDocumento.addEventListener('change', aplicarLongitudMaxima);
  }

  // Validación de RUC empresa
  const rucEmpresa = document.querySelector('input[name="ruc"]');
  if (rucEmpresa) {
    rucEmpresa.addEventListener('input', function () {
      this.value = this.value.replace(/\D/g, '');
      if (this.value.length > 11) {
        this.value = this.value.slice(0, 11);
      }
    });
  }

  // Validación final al enviar formulario
  const form = document.querySelector('form');
  if (form) {
    form.addEventListener('submit', function (e) {
      let errores = [];

      // Validar teléfono
      if (telefono && !/^9\d{8}$/.test(telefono.value)) {
        errores.push("📱 El número de celular debe tener 9 dígitos y empezar con 9.");
      }

      
    });
  }
});
