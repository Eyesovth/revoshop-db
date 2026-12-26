# routes/products.py
# Route produk: datanya diambil dari tabel products di database.
import uuid

from flask import Blueprint, jsonify, request

from extensions import db
from models import Category, Product

products_bp = Blueprint("products", __name__)


# GET semua produk
@products_bp.route("/products", methods=["GET"])
def get_products():
    products = Product.query.order_by(Product.name).all()
    return jsonify([product.to_dict() for product in products]), 200


# GET satu produk berdasarkan id
@products_bp.route("/products/<uuid:product_id>", methods=["GET"])
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "product not found"}), 404
    return jsonify(product.to_dict()), 200


# POST buat produk baru
@products_bp.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "request body must be JSON"}), 400

    required = ["name", "price", "category_id"]
    missing = [field for field in required if data.get(field) is None]
    if missing:
        return jsonify({"error": "missing required fields", "fields": missing}), 400

    # harga harus lebih dari 0
    if data["price"] <= 0:
        return jsonify({"error": "price must be greater than 0"}), 400

    try:
        category_id = uuid.UUID(str(data["category_id"]))
    except ValueError:
        return jsonify({"error": "category_id must be a valid UUID"}), 400

    # kategori harus ada di database
    if db.session.get(Category, category_id) is None:
        return jsonify({"error": "category not found"}), 404

    # Buat objek produk baru
    product = Product(
        name=data["name"],
        price=data["price"],
        category_id=category_id,
        stock_quantity=data.get("stock_quantity", 0)
    )

    db.session.add(product)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

    return jsonify(product.to_dict()), 201


# PUT ubah produk
@products_bp.route("/products/<uuid:product_id>", methods=["PUT"])
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "product not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "request body must be JSON"}), 400

    if "price" in data and (data["price"] is None or data["price"] <= 0):
        return jsonify({"error": "price must be greater than 0"}), 400
    if "stock_quantity" in data and (data["stock_quantity"] is None or data["stock_quantity"] < 0):
        return jsonify({"error": "stock_quantity must be 0 or more"}), 400
    if "name" in data and not data["name"]:
        return jsonify({"error": "name cannot be empty"}), 400

    category_id = product.category_id
    if "category_id" in data:
        try:
            category_id = uuid.UUID(str(data["category_id"]))
        except ValueError:
            return jsonify({"error": "category_id must be a valid UUID"}), 400
        if db.session.get(Category, category_id) is None:
            return jsonify({"error": "category not found"}), 404

    product.category_id = category_id
    product.name = data.get("name", product.name)
    product.price = data.get("price", product.price)
    product.stock_quantity = data.get("stock_quantity", product.stock_quantity)

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

    return jsonify(product.to_dict()), 200

# status order yang dianggap masih aktif (belum selesai)
ACTIVE_ORDER_STATUSES = ("pending", "paid", "shipped")


# DELETE hapus produk, tapi diblok kalau produknya masih ada di order
@products_bp.route("/products/<uuid:product_id>", methods=["DELETE"])
def delete_product(product_id):
    # cari produknya dulu
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "product not found"}), 404

    # product.orders = semua order yang berisi produk ini
    # (dari backref="orders" di relationship model Order)
    statuses = [order.status for order in product.orders]

    # masih ada order yang belum selesai -> nggak boleh dihapus
    if any(status in ACTIVE_ORDER_STATUSES for status in statuses):
        return jsonify({"error": "product has active orders and cannot be deleted"}), 409

    # cuma ada di order lama -> tetap diblok biar riwayat belanja nggak rusak
    if statuses:
        return jsonify({"error": "product is part of order history and cannot be deleted"}), 409

    # aman dihapus
    db.session.delete(product)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

    return jsonify({"message": "product deleted", "id": str(product_id)}), 200