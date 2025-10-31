from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func
import base64, os, secrets
from zoneinfo import ZoneInfo
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'una_clave_secreta_muy_segura'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pagos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# MODELOS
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
    fecha = db.Column(db.DateTime, default=lambda: datetime.now(ZoneInfo("America/Lima")))
    categoria = db.Column(db.String(50), nullable=True)
    tipo = db.Column(db.String(50), nullable=False, default='pago')
    comision = db.Column(db.Float, nullable=False, default=0.0)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    cuenta_id = db.Column(db.Integer, db.ForeignKey('cuentas_bancarias.id'), nullable=True)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Usuario, int(user_id))

# RUTAS PRINCIPALES
@app.route('/')
@login_required
def index():
    cuentas = CuentaBancaria.query.filter_by(usuario_id=current_user.id).all()
    hoy = datetime.now(ZoneInfo("America/Lima")).date()

    transacciones = Pago.query.filter(
        Pago.usuario_id == current_user.id,
        func.date(Pago.fecha) == hoy
    ).order_by(Pago.fecha.desc()).all()

    ultima = Pago.query.filter_by(usuario_id=current_user.id).order_by(Pago.fecha.desc()).first()
    cierre_realizado = ultima and ultima.fecha.date() < hoy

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
                           total_comisiones=total_comisiones,
                           cierre_realizado=cierre_realizado)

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
            flash('El nombre de usuario ya existe.', 'danger')
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada correctamente.', 'success')
    return redirect(url_for('login'))

@app.route('/transaccion', methods=['GET', 'POST'])
@login_required
def transaccion():
    cuentas = CuentaBancaria.query.filter_by(usuario_id=current_user.id).all()
    if request.method == 'POST':
        cuenta_id = request.form['cuenta_id']
        tipo = request.form['tipo']
        destino = request.form['destino']
        monto_str = request.form['monto']
        comision_str = request.form['comision']

        if not monto_str.strip() or not comision_str.strip():
            flash('⚠️ Debes ingresar monto y comisión válidos.', 'warning')
            return redirect(url_for('transaccion'))

        try:
            monto = float(monto_str)
            comision = float(comision_str)
            cuenta = db.session.get(CuentaBancaria, int(cuenta_id)) 

            if not cuenta or cuenta.usuario_id != current_user.id:
                flash('Cuenta no válida.', 'danger')
                return redirect(url_for('transaccion'))

            if tipo == 'deposito':
                cuenta.saldo += monto
            elif tipo == 'pago':
                cuenta.saldo -= monto

            nueva_transaccion = Pago(destino=destino, monto=monto, tipo=tipo,
                                     comision=comision, usuario_id=current_user.id,
                                     cuenta_id=cuenta_id)
            db.session.add(nueva_transaccion)
            db.session.commit()
            flash('✅ Transacción registrada correctamente.', 'success')
        except ValueError:
            flash('⚠️ Monto o comisión inválidos.', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'❌ Error inesperado al procesar la transacción.', 'danger')

        return redirect(url_for('index'))

    return render_template('transaccion.html', cuentas=cuentas)

# Gestión de cuentas bancarias
@app.route('/cuentas', methods=['GET', 'POST'])
@login_required
def cuentas():
    if request.method == 'POST':
        nombre = request.form['nombre']
        saldo_inicial_str = request.form['saldo_inicial']

        if not saldo_inicial_str.strip():
            flash('⚠️ Debes ingresar un saldo inicial.', 'warning')
            return redirect(url_for('cuentas'))

        try:
            saldo_inicial = float(saldo_inicial_str)
            nueva_cuenta = CuentaBancaria(nombre=nombre, saldo=saldo_inicial, usuario_id=current_user.id)
            db.session.add(nueva_cuenta)
            db.session.commit()
            flash('✅ Cuenta agregada correctamente.', 'success')
        except ValueError:
            flash('⚠️ El saldo inicial debe ser un número válido.', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'❌ Error inesperado: {e}', 'danger')

        return redirect(url_for('cuentas'))

    cuentas_usuario = CuentaBancaria.query.filter_by(usuario_id=current_user.id).all()
    return render_template('cuentas.html', cuentas=cuentas_usuario)

# 🔹 Eliminar cuenta
@app.route('/eliminar_cuenta/<int:cuenta_id>', methods=['POST'])
@login_required
def eliminar_cuenta(cuenta_id):
    cuenta = db.session.get(CuentaBancaria, cuenta_id)

    if not cuenta or cuenta.usuario_id != current_user.id:
        flash('⚠️ Cuenta no encontrada o no pertenece al usuario actual.', 'warning')
        return redirect(url_for('cuentas'))

    if Pago.query.filter_by(cuenta_id=cuenta.id).count() > 0:
        flash('❌ No se puede eliminar la cuenta porque tiene transacciones registradas.', 'danger')
        return redirect(url_for('cuentas'))

    try:
        db.session.delete(cuenta)
        db.session.commit()
        flash('✅ Cuenta eliminada correctamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'❌ Error al eliminar la cuenta: {e}', 'danger')

    return redirect(url_for('cuentas'))

# 🔹 Editar cuenta
@app.route('/editar_cuenta/<int:cuenta_id>', methods=['GET', 'POST'])
@login_required
def editar_cuenta(cuenta_id):
    cuenta = db.session.get(CuentaBancaria, cuenta_id)

    if not cuenta or cuenta.usuario_id != current_user.id:
        flash('⚠️ Cuenta no encontrada o no pertenece al usuario actual.', 'warning')
        return redirect(url_for('cuentas'))

    if request.method == 'POST':
        nuevo_nombre = request.form['nombre']
        nuevo_saldo_str = request.form['saldo']

        try:
            nuevo_saldo = float(nuevo_saldo_str)
            cuenta.nombre = nuevo_nombre
            cuenta.saldo = nuevo_saldo
            db.session.commit()
            flash('✅ Cuenta actualizada correctamente.', 'success')
        except ValueError:
            flash('⚠️ El saldo debe ser un número válido.', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'❌ Error al actualizar la cuenta: {e}', 'danger')

        return redirect(url_for('cuentas'))

    return render_template('editar_cuenta.html', cuenta=cuenta)

# Reportes
@app.route('/reportes', methods=['GET', 'POST'])
@login_required
def reportes():
    transacciones = []
    totales_por_tipo = {}
    if request.method == 'POST':
        tipo_reporte = request.form['tipo_reporte']
        hoy = datetime.now(ZoneInfo("America/Lima")).date()
        if tipo_reporte == 'diario':
            transacciones = Pago.query.filter(
                Pago.usuario_id == current_user.id,
                func.date(Pago.fecha) == hoy
            ).order_by(Pago.fecha.desc()).all()
        elif tipo_reporte == 'mensual':
            mes_actual = hoy.strftime('%Y-%m')
            transacciones = Pago.query.filter(
                Pago.usuario_id == current_user.id,
                func.strftime('%Y-%m', Pago.fecha) == mes_actual
            ).order_by(Pago.fecha.desc()).all()
        totales_por_tipo = {
            'Pagos': sum(t.monto for t in transacciones if t.tipo == 'pago'),
            'Depósitos': sum(t.monto for t in transacciones if t.tipo == 'deposito'),
            'Comisiones': sum(t.comision for t in transacciones)
        }
    return render_template('reportes.html', transacciones=transacciones, totales_por_tipo=totales_por_tipo)

# Cierre diario
@app.route('/cierre_diario')
@login_required
def cierre_diario():
    hoy = datetime.now(ZoneInfo("America/Lima")).date()
    transacciones = Pago.query.filter(
        Pago.usuario_id == current_user.id,
        func.date(Pago.fecha) == hoy
    ).all()
    flash('✅ Cierre diario realizado correctamente.', 'success')
    return redirect(url_for('index'))

# Generar reporte
@app.route('/generar_reporte')
@login_required
def generar_reporte():
    hoy = datetime.now(ZoneInfo("America/Lima")).date()
    transacciones = Pago.query.filter(
        Pago.usuario_id == current_user.id,
        func.date(Pago.fecha) == hoy
    ).order_by(Pago.fecha.asc()).all()

    carpeta_usuario = os.path.join('reportes', current_user.username)
    os.makedirs(carpeta_usuario, exist_ok=True)

    nombre_archivo = f"reporte_{hoy.strftime('%Y%m%d')}_{datetime.now().strftime('%H%M%S')}.txt"
    ruta_archivo = os.path.join(carpeta_usuario, nombre_archivo)

    with open(ruta_archivo, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write(f"{'REPORTE DIARIO DE TRANSACCIONES':^70}\n")
        f.write(f"{datetime.now().strftime('%d/%m/%Y %H:%M:%S'):^70}\n")
        f.write("="*70 + "\n\n")

        f.write(f"{'Hora':<10} {'Tipo':<10} {'Monto':>10} {'Comisión':>10} {'Cuenta':<15} {'Destino':<15} {'Categoría':<10}\n")
        f.write("-"*70 + "\n")

        for t in transacciones:
            f.write(
                f"{t.fecha.strftime('%H:%M:%S'):<10} "
                f"{t.tipo.upper():<10} "
                f"${t.monto:>9.2f} "
                f"${t.comision:>9.2f} "
                f"{(t.cuenta.nombre if t.cuenta else 'N/A'):<15} "
                f"{t.destino:<15} "
                f"{(t.categoria or '—'):<10}\n"
            )

        f.write("\n" + "="*70 + "\n")
        f.write("Fin del reporte\n")

    return send_file(ruta_archivo, as_attachment=True)

# Historial
@app.route('/historial')
@login_required
def historial():
    hoy = datetime.now(ZoneInfo("America/Lima")).date()
    transacciones = Pago.query.filter(
        Pago.usuario_id == current_user.id,
        func.date(Pago.fecha) < hoy
    ).order_by(Pago.fecha.desc()).all()

    return render_template('historial.html', transacciones=transacciones)

@app.route('/exportar_historial')
@login_required
def exportar_historial():
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    hoy = datetime.now(ZoneInfo("America/Lima")).date()

    query = Pago.query.filter(Pago.usuario_id == current_user.id)
    if fecha_inicio:
        query = query.filter(Pago.fecha >= datetime.strptime(fecha_inicio, '%Y-%m-%d'))
    if fecha_fin:
        query = query.filter(Pago.fecha <= datetime.strptime(fecha_fin, '%Y-%m-%d'))
    else:
        query = query.filter(func.date(Pago.fecha) < hoy)

    transacciones = query.order_by(Pago.fecha.asc()).all()

    carpeta_usuario = os.path.join('reportes', current_user.username)
    os.makedirs(carpeta_usuario, exist_ok=True)

    nombre_archivo = f"historial_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    ruta_archivo = os.path.join(carpeta_usuario, nombre_archivo)

    with open(ruta_archivo, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write(f"{'HISTORIAL DE TRANSACCIONES':^70}\n")
        f.write(f"{datetime.now().strftime('%d/%m/%Y %H:%M:%S'):^70}\n")
        f.write("="*70 + "\n\n")

        f.write(f"{'Fecha':<12} {'Hora':<10} {'Tipo':<10} {'Monto':>10} {'Comisión':>10} {'Cuenta':<15} {'Destino':<15} {'Categoría':<10}\n")
        f.write("-"*70 + "\n")

        for t in transacciones:
            f.write(
                f"{t.fecha.strftime('%d/%m/%Y'):<12} "
                f"{t.fecha.strftime('%H:%M:%S'):<10} "
                f"{t.tipo.upper():<10} "
                f"${t.monto:>9.2f} "
                f"${t.comision:>9.2f} "
                f"{(t.cuenta.nombre if t.cuenta else 'N/A'):<15} "
                f"{t.destino:<15} "
                f"{(t.categoria or '—'):<10}\n"
            )

        f.write("\n" + "="*70 + "\n")
        f.write("Fin del historial\n")

    return send_file(ruta_archivo, as_attachment=True)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
