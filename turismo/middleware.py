from django.shortcuts import redirect
from django.conf import settings

# Rutas que se pueden abrir sin iniciar sesión
RUTAS_PUBLICAS = ('/iniciar-sesion', '/admin/')


class LoginObligatorioMiddleware:
    """Pide iniciar sesión en TODAS las páginas, excepto el login y los archivos estáticos."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ruta = request.path
        publica = (
            ruta.startswith(RUTAS_PUBLICAS)
            or ruta.startswith(settings.STATIC_URL)
            or ruta.startswith(settings.MEDIA_URL)
        )
        if not publica and not request.session.get('usuario_autenticado', False):
            return redirect('login')
        return self.get_response(request)
