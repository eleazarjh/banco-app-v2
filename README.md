Sistema de Gestión de Finanzas Personales
Esta es una aplicación web construida con Flask, diseñada para gestionar finanzas personales. 
Permite a los usuarios registrarse, crear múltiples cuentas bancarias, registrar transacciones 
(pagos y depósitos) y generar reportes detallados.

Características Principales
Autenticación de Usuarios: Registro e inicio de sesión seguro.

Gestión de Cuentas: Agrega y gestiona múltiples cuentas bancarias con saldos iniciales.

Registro de Transacciones: Realiza pagos y depósitos, asociando cada operación a una cuenta específica.

Reportes Detallados: Genera reportes diarios y mensuales con totales por tipo de operación (pagos, depósitos, comisiones).

Panel de Control (Dashboard): Visualiza un resumen consolidado de todas tus cuentas y transacciones recientes.

Requisitos
Asegúrate de tener Python 3.6 o superior instalado.

Configuración del Proyecto
Clona el repositorio o descarga los archivos.

Crea un entorno virtual (muy recomendado) para aislar las dependencias:

python -m venv venv

Activa el entorno virtual:

En Windows:

.\venv\Scripts\activate

En macOS y Linux:

source venv/bin/activate

Instala las dependencias usando el archivo requirements.txt:

pip install -r requirements.txt

Crea un archivo .env:
Crea un archivo llamado .env en la raíz de tu proyecto. Este archivo contendrá tus claves secretas. Por ahora, solo necesitas la clave secreta de Flask.

SECRET_KEY=tu_clave_secreta_aqui

Ejecución de la Aplicación
Asegúrate de que el entorno virtual esté activo.

Ejecuta la aplicación desde la terminal:

python app.py

El servidor se iniciará en http://127.0.0.1:5000.

Uso
Registro: Navega a /register para crear un nuevo usuario.

Login: Accede a /login para iniciar sesión.

Dashboard: Una vez logueado, ve a la página principal (/) para ver el resumen.

Gestión de Cuentas: Visita /cuentas para añadir o ver tus cuentas bancarias.

Transacciones: Ve a /transaccion para registrar nuevos movimientos.

Reportes: Accede a /reportes para generar informes financieros.

Desarrollador: Eleazar Jose Heredia Garcia 
Gmail: eleazarjh@gmail.com contactelo por el numero de Telefono: +51973651500