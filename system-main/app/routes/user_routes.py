from flask import Blueprint, jsonify, request

user_bp = Blueprint("user_bp", __name__)

@user_bp.route("/", methods=["GET"])
def get_users():
    users = [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]
    return jsonify(users)

@user_bp.route("/", methods=["POST"])
def create_user():
    data = request.json
    return jsonify({"message": "User created", "data": data})
