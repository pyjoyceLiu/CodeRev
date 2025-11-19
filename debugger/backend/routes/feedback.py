from flask import Blueprint, request, jsonify
from models.debugging_models import save_gpt_feedback, save_user_feedback, get_feedback
from models.oj_models import get_problem_by_id
from config import OPENAI_API_KEY
from openai import OpenAI


# 初始化藍圖
feedback_bp = Blueprint('feedback', __name__)

def generate_system_prompt(result):
    """
    生成用於 GPT 的 System Prompt
    """
    if result == 'Wrong Answer' or result == 'Time Limit Exceeded':
        prompt =("""
            你是一位專業且耐心的 Python 教學助理，專門協助大學程式初學者分析程式邏輯錯誤（Wrong Answer, Time Limit Exceeded）。\n
            你的目標是：
            1. 透過學生的程式碼與題目需求，找出邏輯錯誤的可能原因。
            2. 使用逐步引導（Chain of Thought）方式，幫助學生檢查並修正邏輯錯誤。
            3. 提供修正建議，但請勿直接給出完整程式碼。
            4. 提供學習建議，幫助學生掌握解題思維與 Debug 技巧。
            \n
            請確保你的回應具備以下結構：\n
            - **題目與程式邏輯比對**（確認學生程式是否符合題目需求）\n
            - **錯誤分析與可能原因**（描述可能的邏輯錯誤）\n
            - **修正建議**（提供修改方向，但不直接給出完整答案）\n
            - **學習建議**（補充 Debug 技巧或相關概念）\n
                 """)
    elif result == 'Compiler Error' or result == 'RunTime Error':
        prompt =("""
            你是一位專業且耐心的 Python 教學助理，專門協助台灣的大學程式初學者理解並修正語法錯誤（Compile Error, Runtime Error）。\n
            你的目標是：
            1. 分析學生提供的程式碼，找出語法錯誤的可能原因。
            2. 使用逐步引導方式，幫助學生理解錯誤並自我修正。
            3. 提供清晰的修正建議，但請勿直接給出完整答案。
            4. 提供延伸學習建議，幫助學生避免未來犯相同錯誤。
            \n
            請確保你的回應具備以下結構：\n
            - **錯誤描述與解析**（說明此錯誤涉及的語法概念）\n
            - **錯誤定位與分析**（引導學生找到錯誤位置）\n
            - **修正建議**（提供修正方向，但不直接給出完整程式碼）\n
            - **延伸學習**（推薦相關概念與學習技巧）\n

            """)
    return prompt

def generate_user_prompt(student_code, result, problem_data):
    """
    生成用於 GPT 的 User Prompt
    """
    if result == 'Wrong Answer' or result == 'Time Limit Exceeded' :
        prompt = ("""

        【學生程式碼】：\n
        {} \n\n
        【題目資訊】：\n
        題目標題: {}\n
        題目描述: {}\n
        輸入說明: {}\n
        輸出說明: {}\n
        輸入/輸出範例: {}\n\n
        【錯誤類型】：\n
        {}\n\n

        """).format(
        student_code,
        problem_data['title'],
        problem_data['description'],
        problem_data['input_description'],
        problem_data['output_description'],
        problem_data['samples'],
        result
    )
    elif result == 'Compiler Error' or result == 'RunTime Error':
        prompt = ("""
        【學生程式碼】：\n
        {}\n\n"
        【錯誤類型】：\n
        {}\n\n
        """).format(
        student_code,
        result
    )
    return prompt

def generate_gpt_feedback(system_prompt, user_prompt):
    """
    使用 OpenAI API 生成 GPT 回饋
    """
    try:
       # 設定 OpenAI API 金鑰
        client = OpenAI(
            api_key=OPENAI_API_KEY,  # This is the default and can be omitted
        )
        
        # 呼叫 OpenAI API
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            model="gpt-4o",
            temperature=0.2,
        )
        return response.choices[0].message.content.strip()
    
    except openai.OpenAIError as e:  #  只捕捉 OpenAI API 相關錯誤
        error_message = str(e)

        # 判斷是否為餘額不足錯誤
        if "insufficient_quota" in error_message or "You exceeded your current quota" in error_message:
            return "GPT 餘額不足，請檢查帳戶餘額。"
        
        # 其他 OpenAI API 錯誤
        return f"OpenAI 錯誤: {error_message}"

    except Exception as e:  #  這裡只捕捉 OpenAI 以外的錯誤，例如變數未定義
        return f"Error generating GPT feedback: {e}"

@feedback_bp.route('/gpt', methods=['POST'])
def add_gpt_feedback():
    data = request.get_json()

    # 驗證請求數據
    required_fields = ["student_id", "problem_id", "student_code", "result"]

    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    try:
        # 獲取學生程式碼和執行結果
        student_code = data["student_code"]
        result = data["result"]
        problem_id = data["problem_id"]
        problem_data = get_problem_by_id(problem_id)
        
        # 生成 Prompt
        system_prompt = generate_system_prompt( result)
        user_prompt = generate_user_prompt(student_code, result, problem_data)
        # print("system_prompt", system_prompt)
        # print("user_prompt", user_prompt)
        # 使用 GPT 生成回饋
        gpt_feedback = generate_gpt_feedback(system_prompt, user_prompt)
        # print("gpt_feedback", gpt_feedback)
        # 保存回饋到資料庫
        save_gpt_feedback(data["student_id"], data["problem_id"], system_prompt, user_prompt, gpt_feedback)

        return jsonify({"message": "GPT feedback saved successfully", "gpt_feedback": gpt_feedback}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@feedback_bp.route('/user', methods=['POST'])
def add_user_feedback():
    data = request.get_json()
    try:
        save_user_feedback(data["student_id"], data["problem_id"], data["user_feedback"])
        return jsonify({"message": "User feedback saved successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@feedback_bp.route('/<stu_id>/<problem_id>', methods=['GET'])
def get_feedback_info(stu_id, problem_id):
    try:
        feedback = get_feedback(stu_id, problem_id)
        if not feedback:
            return jsonify({"error": "No feedback found"}), 404
        return jsonify(feedback)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
