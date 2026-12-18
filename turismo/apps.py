from django.apps import AppConfig


class TurismoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'turismo'

    def ready(self):
        from . import sqlite_aes  # noqa: F401  (activa AES_ENCRYPT/AES_DECRYPT en SQLite)
