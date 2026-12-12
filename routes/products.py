# routes/products.py
# Route produk versi pemanasan: datanya masih hardcoded (list di kode), belum dari database.
from flask import Blueprint, jsonify

products_bp = Blueprint("products", __name__)

# data produk hardcoded, key-nya sama semua: id, name, price, category, stock
PRODUCTS = [
    {"id": 1, "name": "Mouse Wireless",      "price": 189000, "category": "Elektronik", "stock": 45},
    {"id": 2, "name": "Keyboard Mechanical", "price": 450000, "category": "Elektronik", "stock": 20},
    {"id": 3, "name": "Kaos Polos",          "price": 75000,  "category": "Fashion",    "stock": 120},
    {"id": 4, "name": "Kemeja Flanel",       "price": 165000, "category": "Fashion",    "stock": 40},
    {"id": 5, "name": "Buku Atomic Habits",  "price": 98000,  "category": "Buku",       "stock": 60},
]


# GET semua produk
@products_bp.route("/products", methods=["GET"])
def get_products():
    return jsonify(PRODUCTS), 200


# GET satu produk berdasarkan id
@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    for product in PRODUCTS:
        if product["id"] == product_id:
            return jsonify(product), 200
    return jsonify({"error": "product not found"}), 404