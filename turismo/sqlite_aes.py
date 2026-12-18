"""Imita AES_ENCRYPT / AES_DECRYPT de MySQL dentro de SQLite (solo para la versión demo)."""
from django.db.backends.signals import connection_created


def _clave(k):
    k = k.encode() if isinstance(k, str) else bytes(k)
    b = bytearray(16)
    for i, c in enumerate(k):
        b[i % 16] ^= c
    return bytes(b)


def _registrar(sender, connection, **kwargs):
    if connection.vendor != 'sqlite':
        return
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad, unpad

    def cifrar(valor, clave):
        if valor is None:
            return None
        valor = valor.encode() if isinstance(valor, str) else bytes(valor)
        return AES.new(_clave(clave), AES.MODE_ECB).encrypt(pad(valor, 16))

    def descifrar(valor, clave):
        if valor is None:
            return None
        try:
            return unpad(AES.new(_clave(clave), AES.MODE_ECB).decrypt(bytes(valor)), 16)
        except Exception:
            return None

    connection.connection.create_function('AES_ENCRYPT', 2, cifrar)
    connection.connection.create_function('AES_DECRYPT', 2, descifrar)


connection_created.connect(_registrar)
