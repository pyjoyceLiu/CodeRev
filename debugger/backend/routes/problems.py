from flask import Blueprint, jsonify, request
from models.oj_models import get_problems_by_chapter
from models.oj_models import get_problem_by_id

problems_bp = Blueprint('problems', __name__)

@problems_bp.route('/chapter/<chapter_id>', methods=['GET'])
def list_problems_by_chapter(chapter_id):
    try:
        start_time = request.args.get('start_time')  # 格式：YYYY-MM-DDTHH:MM:SS
        end_time = request.args.get('end_time')      # 格式：YYYY-MM-DDTHH:MM:SS
        print('##########', start_time)
        problems = get_problems_by_chapter(chapter_id, start_time=start_time, end_time=end_time)
        return jsonify(problems)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@problems_bp.route('/<problem_id>', methods=['GET'])
def get_problem(problem_id):
    try:
        problem = get_problem_by_id(problem_id)
        if not problem:
            return jsonify({"error": "Problem not found"}), 404
        return jsonify(problem)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

