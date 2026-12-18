==============================
 PROYECTO TURISMO - DJANGO
==============================

Este proyecto es un sistema web desarrollado con Django 3.2.8 y Python 3.10.11
para la gestión de reservas, ventas, clientes y servicios en una empresa de turismo.
Está conectado a una base de datos MySQL gestionada desde XAMPP.

-------------------------------------------------
 REQUISITOS PREVIOS
-------------------------------------------------
- Python 3.10.11
- Git
- XAMPP (para la base de datos MySQL)
- Visual Studio Code (u otro editor)

-------------------------------------------------
 PASOS PARA CLONAR Y EJECUTAR EL PROYECTO
-------------------------------------------------

1) CLONAR EL REPOSITORIO
-------------------------
git clone <URL-del-repositorio>
cd <nombre-del-proyecto>

> Asegúrate de estar dentro de la carpeta raíz del proyecto.

2) INSTALAR DEPENDENCIAS
-------------------------
Desde la terminal (preferiblemente en Visual Studio Code):


pip install django==3.2.8
pip install pymysql
pip install pillow
pip install pycryptodome
pip install pillow qrcode
pip install qrcode[pil]
pip install reportlab

Verifica la versión de Django:
python -m django --version

3) CREAR BASE DE DATOS EN XAMPP
--------------------------------
Desde phpMyAdmin, crea una base de datos vacía llamada:

turismo_bd

> No crees tablas manualmente. Django las generará con migraciones.

4) EJECUTAR EL SERVIDOR DE DESARROLLO
--------------------------------------
python manage.py runserver

> Abre en el navegador: http://127.0.0.1:8000
> Usa Ctrl + C para detener el servidor.

5) MIGRAR LA BASE DE DATOS
---------------------------
python manage.py makemigrations
python manage.py migrate

6) CREAR USUARIO ADMINISTRADOR
-------------------------------
python manage.py createsuperuser

> Se te pedirá un nombre de usuario, correo y contraseña.
> La contraseña no se mostrará mientras la escribes.
> Si es débil, escribe 'y' y presiona Enter.

Una vez creado, accede al panel administrativo:
http://127.0.0.1:8000/admin

Nota: Para la cracion de un usuario sera necesario primero crear un colaborador, para ello desde el mismo phpMyadmin deberas ingresar los datos; y para crear un usuario aplica la siguiente consulta: INSERT INTO usuarios(nomusuario,contra,idcolaboradores_id) VALUES ('Usuario1', AES_ENCRYPT('admin', 'pass'), 1);

-------------------------------------------------
¡TODO LISTO PARA USAR EL SISTEMA!
-------------------------------------------------

