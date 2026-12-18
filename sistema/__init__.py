# Usa mysqlclient si está instalado (hosting); si no, usa PyMySQL (tu PC con XAMPP).
try:
    import MySQLdb  # noqa: F401
except ImportError:
    import pymysql
    pymysql.version_info = (2, 2, 1, 'final', 0)  # Django 4.2 exige mysqlclient >= 1.4.3
    pymysql.install_as_MySQLdb()
