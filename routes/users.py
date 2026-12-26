# routes/users.py
# Route user: daftar (register) sama ambil satu user berdasarkan id.
import re

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from extensions import db
from models import User

users_bp = Blueprint("users", __name__)

# aturan validasi. Batasnya disamain sama panjang kolom di model User
EMAIL_RE = re.compile(
    r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$"
)
MAX_USERNAME_LENGTH = 50     # sama kayak String(50) di model
MAX_EMAIL_LENGTH = 255       # sama kayak String(255) di model
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


# POST /users (alamat baru sesuai brief CP3)
# POST /users/register (alamat lama dari CP2, tetap jalan)
@users_bp.route("/users", methods=["POST"])
@users_bp.route("/users/register", methods=["POST"])
def register_user():
    data = request.get_json(silent=True) or {}

    # cek field wajib dulu
    required = ["username", "email", "password"]
    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({"error": "missing required fields", "fields": missing}), 400

    # rapihin input: buang spasi di ujung, email jadi huruf kecil semua
    username = str(data["username"]).strip()
    email = str(data["email"]).strip().lower()
    password = str(data["password"])

    # cek panjang dan format
    if len(username) > MAX_USERNAME_LENGTH:
        return jsonify({"error": f"username max {MAX_USERNAME_LENGTH} characters"}), 400
    if len(email) > MAX_EMAIL_LENGTH or not EMAIL_RE.match(email):
        return jsonify({"error": "invalid email format"}), 400
    if not (MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH):
        return jsonify({
            "error": f"password must be {MIN_PASSWORD_LENGTH}-{MAX_PASSWORD_LENGTH} characters"
        }), 400

    # password di-hash di server, yang disimpen cuma hasil hash-nya
    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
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