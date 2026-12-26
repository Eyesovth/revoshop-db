# routes/categories.py
# Route kategori: CRUD lengkap (lihat, tambah, ubah, hapus).
from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import Category

categories_bp = Blueprint("categories", __name__)

MAX_NAME_LENGTH = 100  # sama kayak String(100) di model Category


def validate_name(data):
    """Cek field name. Balikin (name_bersih, pesan_error)."""
    name = data.get("name")
    # name harus teks dan nggak boleh kosong
    if not isinstance(name, str) or not name.strip():
        return None, "name is required"
    if len(name.strip()) > MAX_NAME_LENGTH:
        return None, f"name max {MAX_NAME_LENGTH} characters"
    return name.strip(), None


# GET semua kategori
@categories_bp.route("/categories", methods=["GET"])
def get_categories():
    categories = Category.query.order_by(Category.name).all()
    return jsonify([category.to_dict() for category in categories]), 200


# GET satu kategori + semua produknya
@categories_bp.route("/categories/<uuid:category_id>", methods=["GET"])
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "category not found"}), 404

    data = category.to_dict()
    # category.products dari relationship di model Category
    data["products"] = [product.to_dict() for product in category.products]
    return jsonify(data), 200


# POST bikin kategori baru
@categories_bp.route("/categories", methods=["POST"])
def create_category():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "request body must be JSON"}), 400

    name, error = validate_name(data)
    if error:
        return jsonify({"error": error}), 400

    category = Category(name=name)
    db.session.add(category)
    try:
        db.session.commit()
    except IntegrityError:
        # nama kategori harus unik (ada UNIQUE di model)
        db.session.rollback()
        return jsonify({"error": "category name already exists"}), 409

    return jsonify(category.to_dict()), 201


# PUT ubah nama kategori
@categories_bp.route("/categories/<uuid:category_id>", methods=["PUT"])
def update_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "category not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "request body must be JSON"}), 400

    name, error = validate_name(data)
    if error:
        return jsonify({"error": error}), 400

    category.name = name
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "category name already exists"}), 409

    return jsonify(category.to_dict()), 200


# DELETE hapus kategori, diblok kalau masih punya produk
@categories_bp.route("/categories/<uuid:category_id>", methods=["DELETE"])
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "category not found"}), 404

    # products.category_id wajib diisi, jadi kategori yang masih punya produk nggak bisa dihapus
    if category.products:
        return jsonify({"error": "category still has products and cannot be deleted"}), 409

    db.session.delete(category)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

    return jsonify({"message": "category deleted", "id": str(category_id)}), 200