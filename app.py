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

app.register_blueprint(products_bp)
app.register_blueprint(users_bp)


@app.route("/")
def index():
    db.session.execute(text("SELECT 1"))
    return jsonify({"message": "RevoShop API is running", "database": "connected"}), 200


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])       # ✅ debug diambil dari .env