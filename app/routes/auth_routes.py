import re

from flask import Blueprint, jsonify, request
from pymongo.errors import DuplicateKeyError
from app.models.user_model import UserModel


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

def init_auth_routes(db):
    user_model = UserModel(db)

    @auth_bp.route("/register", methods=["POST"])
    def register():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"message": "Invalid JSON body"}), 400

        name = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not isinstance(name, str) or not name:
            return jsonify({"message": "Name is required"}), 400

        if not isinstance(email, str) or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):
            return jsonify({"message": "Valid email is required"}), 400

        if not isinstance(password, str) or len(password) < 8:
            return jsonify({
                "message": "Password must contain at least 8 characters"
            }), 400

        try:
            user_id = user_model.create_user(name, email, password)

            return jsonify({
                "message": "User registered successfully",
                "user_id": user_id,
            }), 201

        except DuplicateKeyError:
            return jsonify({
                "message": "Email already registered"
            }), 409

    return auth_bp