import re

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token
from pymongo.errors import DuplicateKeyError
from app.models.user_model import UserModel
from werkzeug.security import check_password_hash


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

def init_auth_routes(db):
    user_model = UserModel(db)

    @auth_bp.route("/register", methods=["POST"])
    def register():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"message": "Invalid JSON body"}), 400

        name = data.get("name")
        email = data.get("email")
        password = data.get("password")

        if not isinstance(name, str) or not name.strip():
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

    @auth_bp.route("/login", methods=["POST"])
    def login():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"message": "Invalid JSON Body"}), 400

        email = data.get("email")
        password = data.get("password")

        if not isinstance(email, str) or not email.strip():
            return jsonify({"message": "Email is required"}), 400

        if not isinstance(password, str) or not password.strip():
            return jsonify({"message": "Password is required"}), 400

        email = email.strip().lower()

        user = user_model.find_by_email(email)

        if not user or not check_password_hash(
            user["password"], password
        ):
            return jsonify({
                "message": "Invalid email or password"
            }), 401

        access_token = create_access_token(
            identity=str(user["_id"])
        )

        return jsonify({
            "message": "Login Successful",
            "access_token": access_token,
            "user": {
                "id": str(user["_id"]),
                "name": user["name"],
                "email": user["email"]
            }
        }), 200
    
    return auth_bp