# routes/products.py
# Route produk versi pemanasan: datanya masih hardcoded (list di kode), belum dari database.
from flask import Blueprint, jsonify

from extensions import db
from models import Product

products_bp = Blueprint("products", __name__)


# GET semua produk
@products_bp.route("/products", methods=["GET"])
def get_products():
    products = Product.query.order_by(Product.name).all()
    return jsonify([product.to_dict() for product in products]), 200


# GET satu produk berdasarkan id
@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "product not found"}), 404
    return jsonify(product.to_dict()), 200
      
    