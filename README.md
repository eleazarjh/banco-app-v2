# 💳 Banco-app v2

**Sistema bancario modular, automatizado y visualmente profesional.**  
Diseñado para usuarios no técnicos, con enfoque en trazabilidad, experiencia de usuario y presentación moderna.

---

## 🚀 Características principales

- ✅ Registro de transacciones (depósitos, pagos, comisiones)
- 📊 Panel principal con resumen diario y saldos por cuenta
- 📁 Generación de reportes `.txt` con formato profesional
- 🔒 Cierre diario automático con limpieza visual
- 🧠 Interfaz clara, adaptable y lista para expandirse

---

## 🖼 Capturas de pantalla

> *(Aquí puedes subir imágenes del dashboard, historial y tarjetas visuales)*

---

## 🧩 Estructura del sistema
banco-app/ ├── app.py ├── models.py ├── templates/ │   ├── base.html │   ├── index.html │   ├── historial.html 
├── static/ │ ├── styles.css │   ├── dashboard.css ├── reportes/ │   └── [archivos generados por usuario]


---

## 🛠 Tecnologías utilizadas

- Python + Flask
- Jinja2 para plantillas
- Bootstrap 5 + FontAwesome
- SQLite (puede migrarse a PostgreSQL)
- Animaciones CSS personalizadas

---

## 📦 Instalación

```bash
git clone https://github.com/eleazarjh/banco-app-v2.git
cd banco-app-v2
python -m venv .venv
source .venv/bin/activate  # o .venv\Scripts\activate en Windows
pip install -r requirements.txt
python app.py

🧠 Filosofía del proyecto
Este sistema fue creado con visión de producto:
- Modularidad y expansión sin romper la base
- Presentación visual clara y profesional
- Automatización útil para usuarios reales
- Código limpio, comentado y adaptable

📌 Próximas mejoras
- [ ] Exportar historial en PDF
- [ ] Dashboard con gráficos interactivos
- [ ] Panel de administración por roles
- [ ] API REST para integración externa

👨‍💻 Autor
Eleazar Jose Heredia Garcia
Desarrollador autodidacta especializado en automatización, empaquetado profesional y 
experiencia de usuario en sistemas Windows.
“Cada módulo está pensado para ser útil, accesible y visualmente coherente.”
Gmail: eleazarjh@gmail.com contactelo por el numero de Telefono: +51973651500

# 💳 Banco-app v1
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