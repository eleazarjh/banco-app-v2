# init_db.py
from app import app, db  # ✅ Importa db desde app, no desde models

with app.app_context():
    db.create_all()
    print("✅ Base de datos creada correctamente.")