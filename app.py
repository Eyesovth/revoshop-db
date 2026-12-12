from flask import Flask, jsonify
from sqlalchemy import text

from config import Config
from extensions import db
from routes.products import products_bp

app = Flask(__name__)
app.config.from_object(Config)

# sambungin db ke app
db.init_app(app)

app.register_blueprint(products_bp)



@app.route("/")
def index():
    db.session.execute(text("SELECT 1"))
    return jsonify({"message": "RevoShop API is running", "database": "connected"}), 200


if __name__ == "__main__":
    app.run(debug=True)