# Importaciones necesarias
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func
import base64
import os
import random
import string
import secrets
from zoneinfo import ZoneInfo   # 👈 agregado para manejar zona horaria

# Inicializa la aplicación Flask
app = Flask(__name__)

# Configuración de la aplicación
app.config['SECRET_KEY'] = 'una_clave_secreta_muy_segura'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pagos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializa la base de datos y el administrador de login
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Modelo de usuarios y pagos
class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    pagos = db.relationship('Pago', backref='usuario', lazy=True)
    cuentas = db.relationship('CuentaBancaria', backref='usuario', lazy=True)
    reset_token = db.Column(db.String(120), nullable=True, unique=True)
    reset_token_expiration = db.Column(db.DateTime, nullable=True)

class CuentaBancaria(db.Model):
    __tablename__ = 'cuentas_bancarias'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    saldo = db.Column(db.Float, nullable=False, default=0.0)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    transacciones = db.relationship('Pago', backref='cuenta', lazy=True)

class Pago(db.Model):
    __tablename__ = 'pagos'
    id = db.Column(db.Integer, primary_key=True)
    destino = db.Column(db.String(120), nullable=False)
    monto = db.Column(db.Float, nullable=False)
    # 👇 Ahora guardamos la fecha en hora local de Lima
    fecha = db.Column(db.DateTime, default=lambda: datetime.now(ZoneInfo("America/Lima")))
    categoria = db.Column(db.String(50), nullable=True)
    tipo = db.Column(db.String(50), nullable=False, default='pago')
    comision = db.Column(db.Float, nullable=False, default=0.0)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    cuenta_id = db.Column(db.Integer, db.ForeignKey('cuentas_bancarias.id'), nullable=True)

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# Rutas de la aplicación
@app.route('/')
@login_required
def index():
    cuentas = CuentaBancaria.query.filter_by(usuario_id=current_user.id).all()
    transacciones = Pago.query.filter_by(usuario_id=current_user.id).order_by(Pago.fecha.desc()).all()

    saldo_total = sum(cuenta.saldo for cuenta in cuentas)
    total_depositos = sum(t.monto for t in transacciones if t.tipo == 'deposito')
    total_pagos = sum(t.monto for t in transacciones if t.tipo == 'pago')
    total_comisiones = sum(t.comision for t in transacciones)

    return render_template('index.html', 
                           transacciones=transacciones,
                           cuentas=cuentas,
                           saldo_total=saldo_total,
                           total_depositos=total_depositos,
                           total_pagos=total_pagos,
                           total_comisiones=total_comisiones)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        usuario = Usuario.query.filter_by(username=username).first()
        
        if usuario and check_password_hash(usuario.password, password):
            login_user(usuario)
            flash('¡Inicio de sesión exitoso!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Nombre de usuario o contraseña incorrectos.', 'danger')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_password = generate_password_hash(password)
        
        try:
            nuevo_usuario = Usuario(username=username, password=hashed_password)
            db.session.add(nuevo_usuario)
            db.session.commit()
            flash('¡Registro exitoso! Ahora puedes iniciar sesión.', 'success')
            return redirect(url_for('login'))
        except IntegrityError:
            db.session.rollback()
            flash('El nombre de usuario ya existe. Por favor, elige otro.', 'danger')
            
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente.', 'success')
    return redirect(url_for('login'))

@app.route('/transaccion', methods=['GET', 'POST'])
@login_required
def transaccion():
    cuentas = CuentaBancaria.query.filter_by(usuario_id=current_user.id).all()
    
    if request.method == 'POST':
        cuenta_id = request.form['cuenta_id']
        tipo = request.form['tipo']
        destino = request.form['destino']
        monto = float(request.form['monto'])
        comision = float(request.form['comision'])
        
        cuenta = CuentaBancaria.query.get(cuenta_id)
        if not cuenta or cuenta.usuario_id != current_user.id:
            flash('Cuenta bancaria no válida.', 'danger')
            return redirect(url_for('transaccion'))

        if tipo == 'deposito':
            cuenta.saldo += monto
        elif tipo == 'pago':
            cuenta.saldo -= monto
            
        try:
            nueva_transaccion = Pago(
                destino=destino,
                monto=monto,
                tipo=tipo,
                comision=comision,
                usuario_id=current_user.id,
                cuenta_id=cuenta_id
            )
            db.session.add(nueva_transaccion)
            db.session.commit()
            flash('Transacción registrada exitosamente.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al registrar la transacción: {e}', 'danger')

        return redirect(url_for('index'))

    return render_template('transaccion.html', cuentas=cuentas)

@app.route('/cuentas', methods=['GET', 'POST'])
@login_required
def cuentas():
    if request.method == 'POST':
        nombre = request.form['nombre']
        saldo_inicial = float(request.form['saldo_inicial'])
        
        try:
            nueva_cuenta = CuentaBancaria(
                nombre=nombre,
                saldo=saldo_inicial,
                usuario_id=current_user.id
            )
            db.session.add(nueva_cuenta)
            db.session.commit()
            flash('Cuenta bancaria agregada exitosamente.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al agregar la cuenta: {e}', 'danger')
        
        return redirect(url_for('cuentas'))

    cuentas_usuario = CuentaBancaria.query.filter_by(usuario_id=current_user.id).all()
    return render_template('cuentas.html', cuentas=cuentas_usuario)

@app.route('/reportes', methods=['GET', 'POST'])
@login_required
def reportes():
    transacciones = []
    totales_por_tipo = {}
    total_comisiones_reporte = 0.0

    if request.method == 'POST':
        tipo_reporte = request.form['tipo_reporte']
        
        # 🔹 Ahora usamos hora local de Lima
        if tipo_reporte == 'diario':
            hoy = datetime.now(ZoneInfo("America/Lima")).date()
            transacciones = Pago.query.filter(
                Pago.usuario_id == current_user.id,
                func.strftime('%Y-%m-%d', Pago.fecha) == hoy.isoformat()
            ).order_by(Pago.fecha.desc()).all()
            
        elif tipo_reporte == 'mensual':
            mes_actual = datetime.now(ZoneInfo("America/Lima")).date().strftime('%Y-%m')
            transacciones = Pago.query.filter(
                Pago.usuario_id == current_user.id,
                func.strftime('%Y-%m', Pago.fecha) == mes_actual
            ).order_by(Pago.fecha.desc()).all()
        
        total_pagos = sum(t.monto for t in transacciones if t.tipo == 'pago')
        total_depositos = sum(t.monto for t in transacciones if t.tipo == 'deposito')
        total_comisiones = sum(t.comision for t in transacciones)

        totales_por_tipo = {
            'Pagos': total_pagos,
            'Depósitos': total_depositos,
            'Comisiones': total_comisiones
        }

    return render_template('reportes.html',
                           transacciones=transacciones,
                           totales_por_tipo=totales_por_tipo)

@app.route('/restablecer_contrasena', methods=['GET', 'POST'])
def restablecer_contrasena():
    if request.method == 'POST':
        username = request.form['username']
        usuario = Usuario.query.filter_by(username=username).first()
        
        if usuario:
            token = secrets.token_hex(16)
            usuario.reset_token = token
            # 🔹 Expira en 1 hora con hora local de Lima
            usuario.reset_token_expiration = datetime.now(ZoneInfo("America/Lima")) + timedelta(hours=1)
            db.session.commit()
            flash('Se ha enviado un enlace para restablecer tu contraseña a tu correo electrónico.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Nombre de usuario no encontrado.', 'danger')
            
    return render_template('restablecer_contrasena.html')

@app.route('/restablecer_contrasena/<token>', methods=['GET', 'POST'])
def restablecer_con_token(token):
    usuario = Usuario.query.filter_by(reset_token=token).first()
    
    if not usuario or usuario.reset_token_expiration < datetime.now(ZoneInfo("America/Lima")):
        flash('El enlace para restablecer la contraseña no es válido o ha expirado.', 'danger')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        nueva_contrasena = request.form['nueva_contrasena']
        usuario.password = generate_password_hash(nueva_contrasena)
        usuario.reset_token = None
        usuario.reset_token_expiration = None
        db.session.commit()
        flash('Tu contraseña ha sido restablecida exitosamente.', 'success')
        return redirect(url_for('login'))
        
    return render_template('formulario_restablecer.html', token=token)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
