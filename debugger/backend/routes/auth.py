from flask import Blueprint, request, jsonify
from models.auth_models import verify_credentials

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    stu_id = data.get("stu_id")
    password = data.get("password")
    
    if not stu_id or not password:
        return jsonify({"error": "Missing stu_id or password"}), 400

    student = verify_credentials(stu_id, password)
    if student:
        return jsonify({"message": "Login successful", "student": student}), 200
    else:
        return jsonify({"error": "Invalid credentials"}), 401
