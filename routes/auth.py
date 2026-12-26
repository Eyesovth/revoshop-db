# routes/auth.py
# Route login: cek email sama password, belum pakai token (sesuai brief CP3).
from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash

from models import User

auth_bp = Blueprint("auth", __name__)


# POST /auth/login
@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    # email disimpen huruf kecil waktu register, jadi dicari pakai huruf kecil juga
    user = User.query.filter_by(email=str(email).strip().lower()).first()

    # email nggak ada ATAU password salah -> pesan error-nya sengaja sama,
    # biar orang nggak bisa nebak email mana yang terdaftar
    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid email or password"}), 401

    return jsonify({"message": "login successful", "user": user.to_dict()}), 200