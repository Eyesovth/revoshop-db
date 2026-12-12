from flask import Flask, jsonify
from sqlalchemy import text

from config import Config
from extensions import db, migrate

app = Flask(__name__)
app.config.from_object(Config)


db.init_app(app)
migrate.init_app(app, db)

# import models biar semua tabel kebaca sama Flask-Migrate
import models  # noqa: F401, E402

from routes.products import products_bp  # noqa: E402

app.register_blueprint(products_bp)


@app.route("/")
def index():
    db.session.execute(text("SELECT 1"))
    return jsonify({"message": "RevoShop API is running", "database": "connected"}), 200


if __name__ == "__main__":
    app.run(debug=True)