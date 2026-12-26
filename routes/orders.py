# routes/orders.py
# Route order: bikin, lihat, ubah status, sama hapus order.
# user_id dikirim dari client (sesuai brief CP3, belum pakai token login).
import uuid
from decimal import Decimal

from flask import Blueprint, jsonify, request

from extensions import db
from models import Order, Product, User, order_items

orders_bp = Blueprint("orders", __name__)

VALID_STATUSES = ("pending", "paid", "shipped", "delivered", "cancelled")


def to_uuid(value):
    """Ubah teks jadi UUID. Balikin None kalau formatnya salah."""
    try:
        return uuid.UUID(str(value))
    except ValueError:
        return None


def order_to_dict(order, with_items=True):
    """Ubah order jadi dictionary, sekalian isi item + detail produknya."""
    data = {
        "id": str(order.id),
        "user_id": str(order.user_id),
        "status": order.status,
        "total_amount": float(order.total_amount),
        "ordered_at": order.ordered_at.isoformat() if order.ordered_at else None,
    }
    if with_items:
        # ambil isi order dari tabel order_items, digabung sama data produknya
        rows = (
            db.session.query(Product, order_items.c.quantity, order_items.c.unit_price)
            .join(order_items, order_items.c.product_id == Product.id)
            .filter(order_items.c.order_id == order.id)
            .all()
        )
        data["items"] = [
            {
                "product": product.to_dict(),
                "quantity": quantity,
                "unit_price": float(unit_price),
                "subtotal": float(unit_price * quantity),
            }
            for product, quantity, unit_price in rows
        ]
    return data


# POST bikin order baru
@orders_bp.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "request body must be JSON"}), 400

    # user harus ada
    user_id = to_uuid(data.get("user_id"))
    if user_id is None:
        return jsonify({"error": "user_id must be a valid UUID"}), 400
    if db.session.get(User, user_id) is None:
        return jsonify({"error": "user not found"}), 404

    # items harus list yang nggak kosong
    items = data.get("items")
    if not isinstance(items, list) or not items:
        return jsonify({"error": "items must be a non-empty list"}), 400

    # cek tiap item, harga diambil dari database (bukan dari client)
    lines = []
    total = Decimal("0")
    seen = set()
    for item in items:
        product_id = to_uuid(item.get("product_id")) if isinstance(item, dict) else None
        quantity = item.get("quantity") if isinstance(item, dict) else None

        if product_id is None:
            return jsonify({"error": "each item needs a valid product_id"}), 400
        if product_id in seen:
            return jsonify({"error": "each product can only appear once per order"}), 400
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            return jsonify({"error": "quantity must be an integer greater than 0"}), 400

        product = db.session.get(Product, product_id)
        if product is None:
            return jsonify({"error": f"product {product_id} not found"}), 404

        seen.add(product_id)
        lines.append((product, quantity))
        total += product.price * quantity

    try:
        order = Order(user_id=user_id, total_amount=total)
        db.session.add(order)
        db.session.flush()  # biar order.id kebikin dulu sebelum isi order_items

        db.session.execute(order_items.insert(), [
            {"order_id": order.id, "product_id": product.id,
             "quantity": quantity, "unit_price": product.price}
            for product, quantity in lines
        ])
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

    return jsonify(order_to_dict(order)), 201


# GET semua order milik satu user: /orders?user_id=...
@orders_bp.route("/orders", methods=["GET"])
def get_orders():
    user_id = to_uuid(request.args.get("user_id"))
    if user_id is None:
        return jsonify({"error": "user_id query parameter must be a valid UUID"}), 400
    if db.session.get(User, user_id) is None:
        return jsonify({"error": "user not found"}), 404

    orders = Order.query.filter_by(user_id=user_id).order_by(Order.ordered_at.desc()).all()
    return jsonify([order_to_dict(order, with_items=False) for order in orders]), 200


# GET satu order + item + detail produk
@orders_bp.route("/orders/<uuid:order_id>", methods=["GET"])
def get_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "order not found"}), 404
    return jsonify(order_to_dict(order)), 200


# PUT ubah status order
@orders_bp.route("/orders/<uuid:order_id>", methods=["PUT"])
def update_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "order not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "request body must be JSON"}), 400

    status = data.get("status")
    if status not in VALID_STATUSES:
        return jsonify({"error": f"status must be one of {list(VALID_STATUSES)}"}), 400

    order.status = status
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

    return jsonify(order_to_dict(order)), 200


# DELETE hapus order (isi order_items ikut kehapus)
@orders_bp.route("/orders/<uuid:order_id>", methods=["DELETE"])
def delete_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "order not found"}), 404

    db.session.delete(order)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

    return jsonify({"message": "order deleted", "id": str(order_id)}), 200