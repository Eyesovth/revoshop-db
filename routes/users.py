from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from extensions import db
from models import User

users_bp = Blueprint("users", __name__)


# POST /users/register
@users_bp.route("/users/register", methods=["POST"])
def register_user():
    data = request.get_json(silent=True) or {}

    # cek field wajib dulu
    required = ["username", "email", "password"]
    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({"error": "missing required fields", "fields": missing}), 400

    # password di-hash di server, yang disimpen cuma hasil hash-nya
    user = User(
        username=data["username"],
        email=data["email"],
        password_hash=generate_password_hash(data["password"]),
    )
    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        # username atau email udah dipakai (kena aturan unique)
        db.session.rollback()
        return jsonify({"error": "username or email already exists"}), 409

    return jsonify({"message": "user is registered", "user": user.to_dict()}), 201


# GET /users/<id>
# <uuid:user_id> artinya id-nya harus format UUID
@users_bp.route("/users/<uuid:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "user not found"}), 404
    return jsonify(user.to_dict()), 200