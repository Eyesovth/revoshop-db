# app.py
# Titik awal aplikasi: bikin app, sambungin ke database, daftarin route.
from flask import Flask, jsonify
from sqlalchemy import text

from config import Config
from extensions import db, migrate

app = Flask(__name__)
app.config.from_object(Config)

# sambungin db dan migrate ke app
db.init_app(app)
migrate.init_app(app, db)

# import models biar semua tabel kebaca sama Flask-Migrate
import models  # noqa: F401, E402

# daftarin route dari folder routes/
from routes.products import products_bp  # noqa: E402
from routes.users import users_bp  # noqa: E402
from routes.auth import auth_bp  # noqa: E402
from routes.categories import categories_bp  # noqa: E402
from routes.orders import orders_bp  # noqa: E402

app.register_blueprint(products_bp)
app.register_blueprint(users_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(categories_bp)
app.register_blueprint(orders_bp)


# cek koneksi: SELECT 1 beneran nanya ke database,
# jadi pesan "connected" cuma muncul kalau koneksinya berhasil
@app.route("/")
def index():
    db.session.execute(text("SELECT 1"))
    return jsonify({"message": "RevoShop API is running", "database": "connected"}), 200


if __name__ == "__main__":
    # debug diambil dari .env (FLASK_DEBUG)
    app.run(debug=app.config["DEBUG"])