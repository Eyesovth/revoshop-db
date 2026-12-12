from flask import Flask, jsonify

from routes.products import products_bp

app = Flask(__name__)

# daftarin route produk dari routes/products.py
app.register_blueprint(products_bp)


@app.route("/")
def index():
    return jsonify({"message": "RevoShop API is running"}), 200


if __name__ == "__main__":
    app.run(debug=True)