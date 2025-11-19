from flask import Blueprint, jsonify
from models.stdcode_models import get_latest_student_code

student_code_bp = Blueprint('student_code', __name__)

@student_code_bp.route('/<stu_id>/<problem_id>', methods=['GET'])
def get_student_code(stu_id, problem_id):
    try:
        result = get_latest_student_code(stu_id, problem_id)
        if result is None:
            # 沒有資料，表示學生尚未提交程式碼
            return jsonify({"status": "no_code", "message": "No code submitted by the student"}), 200
        if result["result"] == "Accepted":
            # 學生程式碼已通過測試
            return jsonify({"status": "code_accepted", "data": result}), 200
        return jsonify({"status": "success", "data": result}), 200
    except Exception as e:
        # 系統異常
        return jsonify({"status": "error", "message": str(e)}), 500
 