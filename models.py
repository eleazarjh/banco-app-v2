# models.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from zoneinfo import ZoneInfo

# Inicializa la base de datos
db = SQLAlchemy()

def lima_now():
    """Devuelve la hora actual en Lima (timezone-aware)."""
    return datetime.now(ZoneInfo("America/Lima"))

# Modelo de usuarios
class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    reset_token = db.Column(db.String(100), nullable=True)
    reset_token_expiration = db.Column(db.DateTime, nullable=True)

    pagos = db.relationship('Pago', backref='usuario', lazy=True)
    cuentas = db.relationship('Cuenta', backref='usuario', lazy=True)

# Modelo de cuentas bancarias
class Cuenta(db.Model):
    __tablename__ = 'cuentas'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    saldo = db.Column(db.Float, default=0.0)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)

    pagos = db.relationship('Pago', backref='cuenta', lazy=True)

# Modelo de transacciones (pagos, depósitos, etc.)
class Pago(db.Model):
    __tablename__ = 'pagos'

    id = db.Column(db.Integer, primary_key=True)
    destino = db.Column(db.String(120), nullable=False)
    monto = db.Column(db.Float, nullable=False)
    # 👉 Guardamos siempre la hora local de Lima
    fecha = db.Column(db.DateTime, default=lima_now)
    comision = db.Column(db.Float, default=0.0)
    tipo = db.Column(db.String(50), nullable=False)

    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    cuenta_id = db.Column(db.Integer, db.ForeignKey('cuentas.id'), nullable=False)
