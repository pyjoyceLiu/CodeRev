from flask import Blueprint, request, jsonify
from models.recommendation_models import get_remedial_content,save_remedial_content,update_remedial_feedback,get_errors_by_week,get_error_related_concepts, get_learned_concepts, get_errors_by_week_with_code,save_practice_attempt, get_remedial_content,  get_practice_attempts, update_passed_threshold,get_passed_threshold_history
from models.recommendation_models import WEEK_TIME_RANGES,WEEKLY_LEARNED_CONCEPTS,CONCEPT_DETAILS
from config import OPENAI_API_KEY
from openai import OpenAI
import re,json


# 初始化藍圖
recommendation_bp = Blueprint("recommendation", __name__)

# 記錄 Token 總計
total_prompt_tokens = 0
total_completion_tokens = 0
total_api_calls = 0

# **GPT API 呼叫函式**
def call_gpt(messages, force_json=False):
    global total_prompt_tokens, total_completion_tokens, total_api_calls
    client = OpenAI(api_key=OPENAI_API_KEY)

    if force_json:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            response_format={"type": "json_object"}  # 強制回傳 JSON 格式
        )
    else:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages
        )

    reply_content = response.choices[0].message.content.strip()
    # print(f" {reply_content} ")
    # 記錄 Token 用量
    prompt_tokens = response.usage.prompt_tokens
    completion_tokens = response.usage.completion_tokens
    total_tokens = response.usage.total_tokens

    # total_prompt_tokens += prompt_tokens
    # total_completion_tokens += completion_tokens
    # total_api_calls += 1

    # print(f"🔹 API 呼叫 {total_api_calls} 次")
    # print(f"📌 輸入 Token: {prompt_tokens}, 回應 Token: {completion_tokens}, 總 Token: {total_tokens}")
    # print(f"🔥 累計 Token 使用量: {total_prompt_tokens + total_completion_tokens}")

    return reply_content

# **分類錯誤**
def classify_errors(errors, learning_scope):
    # print("1. classify_errors")
    messages = [
        {"role": "system", "content": "你是一位專業且耐心的 Python 教學助理，負責分類學生的錯誤，並對應到課程概念ID。"},
        {"role": "user", "content": """請分類以下錯誤，並輸出 JSON，格式必須完全符合以下規範：
		{{
			"all_concepts": ["所有分類出的課程概念ID"],
			"errors": [
				{
				"error_code": ,
				"error_type": , 
				"error_msg": , 
				"concepts": 
				}
			]
		}}
		"""
		}
	]

    for err in errors:
        messages.append({"role": "user", "content": f"題目描述: {err['problem_content']['description']}\n輸入描述: {err['problem_content']['input_description']}\n輸出描述: {err['problem_content']['output_description']}\n輸入輸出範例:{err['problem_content']['samples']}\n\n錯誤類型: {err['error_type']}\n程式碼:\npython\n{err['code']}\n"}) 
    messages.append({"role": "user", "content": f"學習範圍（章節ID與章節名稱）：\n{learning_scope}\n請分類每筆錯誤，並對應課程概念ID（C1, C2, C3...）。"})
   
    classification_result = call_gpt(messages, force_json=True)
    messages.append({"role": "assistant", "content": classification_result})

    return json.loads(classification_result), messages
	
	
# **錯誤分析與修正建議**	
def analyze_errors(messages):
    # print("2. analyze_errors")
    messages.append({"role": "user", "content": """請根據上面的錯誤分類，詳細分析每個錯誤。 請僅使用學習範圍內的語法來修正錯誤，維持學生的邏輯，並提供完整的修正後程式碼與修正前後的差異說明。 輸出 JSON，格式必須完全符合以下規範：
	{{
        "lecture_notes": [
                {{
                "error_type": "錯誤類型",
                "original_code": "```python\n學生原始錯誤程式碼\n```",
                "fixed_code": "```python\n修正後正確程式碼\n```",
                "explanation": "逐步分析錯誤原因,以及修正前後程式碼差異的詳細說明。"
            }}
        ]
	}}
	"""
	})



    error_analysis = call_gpt(messages, force_json=True)
    messages.append({"role": "assistant", "content": error_analysis})

    return json.loads(error_analysis), messages


# **生成練習題**
def generate_exercises(messages):
    # print("3. generate_exercises")    
    messages.append({"role": "user", "content": """
    請根據錯誤分析結果，設計適合學生學習範圍的單選題。
        - 每個錯誤都應該對應至少一題單選題。
        - 請依照錯誤設計一個新的情境，但錯誤類型要與原來的錯誤相同。
        - 使用的方法和函式不能超出學習範圍。
        - 不要使用學生的錯誤程式碼，請產生新的但類似的錯誤。
        - 每題提供 4 個選項，其中 1 個是正確答案，3 個是錯誤選項。
        - 確保正確答案隨機分配到不同選項（可能是 A, B, C 或 D），每一題正確答案的選項不要都一樣。
    提供詳細的題目說明，以及解答和解釋，讓學生做練習。
    請確保題目敘述program_goal清楚，避免直接使用 Python 語法（如 split()），而是使用自然語言描述（如「字串中以空格區隔」），讓學生能夠在未看到explanation的情況下也能理解問題。
    所有選擇題都放入 `"questions"` list 中，**不要把選擇題的 `description`, `template` ,`options`, `solution`, `explanation` 放在 `exercise` 的根層級。
    輸出 JSON，格式必須完全符合以下規範：
	{{
	"exercise": {
		"type": "single_choice",
		"questions": [	
            {
              "description": "以下是一段可能存在錯誤的 Python 程式碼，該程式碼的目標是：<program_goal>。\n\n請選擇最適當的修正方式，使程式符合題目要求。",
              "template": "```python\\n<帶有錯誤的程式碼>\\n```",
              "options": [
                  "A. <選項1>",
                  "B. <選項2>",
                  "C. <選項3>",
                  "D. <選項4>"
              ],
              "solution": ["<正確選項編號>"],
              "explanation": "<解釋正確答案選擇的原因，以及為什麼其他選項錯誤>"
            }
		]
	  }
	}}
	"""
	})

    exercises = call_gpt(messages, force_json=True)
    messages.append({"role": "assistant", "content": exercises})

    return json.loads(exercises), messages


def generate_final_json(classified_errors, error_analysis, generated_exercises):
    # print("4. generate_final_json")

    final_json = {
		"concepts": classified_errors.get("all_concepts", classified_errors.get("concepts", [])),  # 確保 Key 存在
        "content": {
			"lecture_notes": error_analysis.get("lecture_notes", []),
            "exercises": generated_exercises.get("exercise", {})
        }
    }

    return final_json




# # 解析 GPT 的 JSON 回應
# def parse_gpt_response(gpt_response):
#     try:
#         # 1. 去掉可能的 `json` 標籤
#         gpt_response_cleaned = re.sub(r"^```json\n|\n```$", "", gpt_response.strip())
#         # 2. 嘗試解析 JSON
#         parsed_data = json.loads(gpt_response_cleaned)
#         # 3. 確保回應包含所需的 key
#         concepts = parsed_data.get("concepts", [])
#         content = parsed_data.get("content", {})
#         # 驗證關鍵字段是否存在
#         if not concepts or not content:
#              raise ValueError(f"Missing required fields in GPT response: {parsed_data}") 
               
#         return concepts, content
#     except json.JSONDecodeError as e:
#         print(f"JSONDecodeError: {e} | Response: {gpt_response}")
#         return None, None



# API: 查詢週次內的錯誤訊息統計
@recommendation_bp.route("/errors/<student_id>/<int:week>", methods=["GET"])
def get_weekly_errors(student_id, week):
    try:
        # 確保週次範圍正確
        time_range = WEEK_TIME_RANGES.get(week)
        if not time_range:
            return jsonify({"error": "Invalid week"}), 400

        # 獲取錯誤訊息統計
        errors = get_errors_by_week(student_id, time_range["start"], time_range["end"])
        if not errors:
            return jsonify({"errors": []}), 200  # 無錯誤數據時返回空列表

        return jsonify({"errors": errors}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# API:  查詢錯誤相關概念與已學概念
@recommendation_bp.route("/concepts/<student_id>/<int:week>", methods=["GET"])
def get_related_concepts_route(student_id, week):
    try:
        print(f"Received student_id: {student_id}, week: {week}")  # 確認接收到的值
        error_related_concepts = get_error_related_concepts(student_id, week)
        learned_concepts = get_learned_concepts(student_id, week)

        if error_related_concepts is None or learned_concepts is None:
            return jsonify({"error": "No data available for the given student and week"}), 404
        
        return jsonify({
            "error_related_concepts": error_related_concepts,
            "learned_concepts": learned_concepts
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# API: 查詢補救教材內容
@recommendation_bp.route("/remedial-content/<student_id>/<int:week>", methods=["GET"])
def get_remedial_content_api(student_id, week):
    try:
        # 檢查是否已生成補救內容
        content = get_remedial_content(student_id, week)
        if content:
            return jsonify(content), 200
        return jsonify({"error": "No remedial content found for this week"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 查詢指定學生和週次的補救教材是否已經生成
@recommendation_bp.route("/remedial-content/status/<student_id>/<int:week>", methods=["GET"])
def get_remedial_content_status(student_id, week):
    try:
        # 檢查資料是否已經存在
        content = get_remedial_content(student_id, week)
        if content:
            # 如果補救內容已經存在，返回狀態 "generated"
            return jsonify({"status": "generated"}), 200
        else:
            # 如果補救內容不存在，返回狀態 "not_generated"
            return jsonify({"status": "not_generated"}), 200
    except Exception as e:
        # 處理潛在的例外情況
        return jsonify({"error": str(e)}), 500


# API: 生成補救教材內容
@recommendation_bp.route("/remedial-content/generate/<student_id>/<int:week>", methods=["POST"])
def generate_remedial_content_api(student_id, week):
    try:
        # 取得該週的錯誤資料
        time_range = WEEK_TIME_RANGES.get(week)
        if not time_range:
            return jsonify({"error": f"Invalid week: {week}"}), 400

        errors_data = get_errors_by_week_with_code(student_id, time_range["start"], time_range["end"])
        if not errors_data:
            return jsonify({"error": f"No errors found for student {student_id} in week {week}"}), 404
        
        # **獲取學習範圍**
        learning_scope = "\n".join([f"{c}: {CONCEPT_DETAILS[c]}" for c in WEEKLY_LEARNED_CONCEPTS.get(week, []) if c in CONCEPT_DETAILS])

        # **執行 GPT 分析**
        classification_result, messages = classify_errors(errors_data, learning_scope)
        error_analysis, messages = analyze_errors(messages)
        exercises, messages = generate_exercises(messages)
        final_json = generate_final_json(classification_result, error_analysis, exercises)

        # **儲存補救內容**
        save_remedial_content(student_id, week, final_json["concepts"], final_json["content"], errors_data)
        print("student:",student_id," Remedial content generated successfully")
        return jsonify({
            "message": "Remedial content generated successfully",
            "concepts": final_json["concepts"],
            "content": final_json["content"],
            "errors": errors_data
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# API: 紀錄學生回饋
@recommendation_bp.route("/remedial-content/feedback", methods=["POST"])
def record_feedback():
    try:
        data = request.get_json()
        feedback = data.get("feedback")
        if feedback not in ["like", "dislike"]:
            return jsonify({"error": "Invalid feedback value"}), 400

        student_id = data["student_id"]
        week = data["week"]
        if not student_id or not isinstance(week, int):
            return jsonify({"error": "Invalid student_id or week"}), 400
        update_remedial_feedback(student_id, week, feedback)

        return jsonify({"message": "Feedback recorded successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# API: 查詢學生回饋
@recommendation_bp.route("/remedial-content/feedback/<student_id>/<int:week>", methods=["GET"])
def get_feedback(student_id, week):
    try:
        content = get_remedial_content(student_id, week)
        if content and "user_feedback" in content:
            return jsonify({"feedback": content["user_feedback"]}), 200
        return jsonify({"error": "No feedback found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    
#   API: 接收學生提交的答案，存入 practice_attempts 表，並更新 `passed_threshold` 狀態。
@recommendation_bp.route("/practice/submit", methods=["POST"])
def submit_practice_attempt():
    try:
        data = request.get_json()
        
        student_id = data.get("student_id")
        week = data.get("week")
        question_index = data.get("question_index")
        user_answers = data.get("user_answers")
        correct_answers = data.get("correct_answers")
        attempt_number = data.get("attempt_number")

        if not all([student_id, week, question_index is not None, user_answers, correct_answers, attempt_number]):
            return jsonify({"error": "Missing required parameters"}), 400

        # 判斷是否答對
        is_correct = int(user_answers == correct_answers)

        # 儲存作答記錄
        save_practice_attempt(student_id, week, question_index, user_answers, correct_answers, is_correct, attempt_number)

        # 更新 `passed_threshold`
        update_passed_threshold(student_id, week)

        return jsonify({
            "message": "Practice attempt recorded successfully",
            "question_index": question_index,
            "status": "correct" if is_correct else "incorrect",
            "attempt_number": attempt_number
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
    
#     API: 獲取學生某週的作答歷史，回傳最新的作答狀態。    
@recommendation_bp.route("/practice/history/<student_id>/<int:week>", methods=["GET"])
def get_practice_history(student_id, week):
    try:
        # 查詢該週所有題目的作答紀錄
        attempts = get_practice_attempts(student_id, week)

        # 取得該週的所有題目數量
        remedial_content = get_remedial_content(student_id, week)
        if not remedial_content or "gpt_content" not in remedial_content:
            return jsonify({"error": "No remedial content found"}), 404

        exercises = remedial_content["gpt_content"].get("exercises", {})

        # **支援新舊格式**
        if isinstance(exercises, dict) and "questions" in exercises:
            total_questions = len(exercises["questions"])  # 新格式 (single_choice)
        elif isinstance(exercises, list):
            total_questions = len(exercises)  # 舊格式 (fill_in_the_blank)
        else:
            total_questions = 0

        if total_questions == 0:
            return jsonify({"questions": []}), 200  # 沒有題目時回傳空陣列

        # **初始化所有題目狀態**
        question_status = {
            i: {"question_index": i, "status": "not_attempted", "attempt_number": 0}
            for i in range(total_questions)
        }

        # **更新題目狀態**
        for attempt in attempts:
            q_index = attempt["question_index"]
            if q_index in question_status:
                question_status[q_index]["status"] = "correct" if attempt["is_correct"] else "incorrect"
                question_status[q_index]["attempt_number"] = attempt["attempt_number"]

        return jsonify({"questions": list(question_status.values())}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


#     API: 查詢學生某週 `passed_threshold` 變更歷史
@recommendation_bp.route("/passed-threshold/history/<student_id>/<int:week>", methods=["GET"])
def get_passed_threshold_history_api(student_id, week):

    try:
        history = get_passed_threshold_history(student_id, week)
        return jsonify({"history": history}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
