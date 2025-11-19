from openai import OpenAI
import json

# 設定 OpenAI API Key
OPENAI_API_KEY = ""

# 記錄 Token 總計
total_prompt_tokens = 0
total_completion_tokens = 0
total_api_calls = 0

# 設定 OpenAI API 請求函式（加入 Token 記錄）
def call_gpt(messages, force_json=False):
    global total_prompt_tokens, total_completion_tokens, total_api_calls
    client = OpenAI(api_key=OPENAI_API_KEY)

    # 設定是否強制回傳 JSON 格式（僅限於最終 JSON 產出）
    if force_json:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            response_format={ "type": "json_object" }  # **強制回傳 JSON**
        )
    else:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )

    # 取得 API 回應內容
    reply_content = response.choices[0].message.content.strip()

    # 記錄 Token 用量
    prompt_tokens = response.usage.prompt_tokens
    completion_tokens = response.usage.completion_tokens
    total_tokens = response.usage.total_tokens

    # 累積 Token 總計
    global total_prompt_tokens, total_completion_tokens, total_api_calls
    total_prompt_tokens += prompt_tokens
    total_completion_tokens += completion_tokens
    total_api_calls += 1

    # 印出 Token 記錄（可選）
    print(f"🔹 API 呼叫 {total_api_calls} 次")
    print(f"📌 輸入 Token: {prompt_tokens}, 回應 Token: {completion_tokens}, 總 Token: {total_tokens}")
    print(f"🔥 累計輸入 Token: {total_prompt_tokens}, 累計回應 Token: {total_completion_tokens}, 總計 Token: {total_prompt_tokens + total_completion_tokens}")

    return reply_content

# 🔹 階段一：錯誤分類
def classify_errors(errors, learning_scope):
    messages = [
        {"role": "system", "content": "你是一位專業且耐心的 Python 教學助理，負責分類學生的語法錯誤，並對應到課程概念ID。"},
        {"role": "user", "content": f"以下是學生的錯誤類型與程式碼：\n{errors}\n\n學習範圍（章節ID與章節名稱）：\n{learning_scope}\n請分類每筆錯誤，並對應課程概念ID（C1, C2, C3...）。"}
    ]
    classification_result = call_gpt(messages)
    messages.append({"role": "assistant", "content": classification_result})
    return classification_result, messages

# 🔹 階段二：錯誤分析與修正建議
def analyze_errors(messages):
    messages.append({"role": "user", "content": "請根據上面的分類結果，詳細分析每個錯誤，並提供完整的修正後程式碼與修正前後的差異說明。"})
    error_analysis = call_gpt(messages)
    messages.append({"role": "assistant", "content": error_analysis})
    return error_analysis, messages

# 🔹 階段三：唯一解填空練習題生成
def generate_exercises(messages):
    messages.append({"role": "user", "content": "請根據上面的錯誤分析結果，為每個典型錯誤類型設計唯一解的填空練習題並提供詳細解釋。練習題應該與原錯誤的程式碼和情境不同，但仍然是相同類型的錯誤。"})
    exercises = call_gpt(messages)
    messages.append({"role": "assistant", "content": exercises})
    return exercises, messages

# 🔹 階段四：最終 JSON 結果輸出（**僅此階段強制 JSON 格式**）
def generate_final_json(messages, errors):
    messages.append({"role": "user", "content": f"""
    請根據所有上面的內容，輸出完整的 JSON 結果，格式必須完全符合以下規範：
    
    {{
      "concepts": ["所有分類出的課程概念ID"],
      "content": {{
        "lecture_notes": [
          {{
            "error_type": "錯誤類型",
            "original_code": "學生原始錯誤程式碼",
            "fixed_code": "修正後正確程式碼",            
            "explanation": "逐步分析錯誤原因,以及修正前後程式碼差異的詳細說明"
          }}
        ],
        "exercises": [
          {{
            "description": "新的程式情境描述，明確指出學生填寫<FILL_IN>處內容，避免發生 'error_type 錯誤類型' 錯誤，並說明程式碼的用途。",
            "template": "含<FILL_IN>的完整正確程式碼模板",
            "solution": ["唯一正確答案"],
            "explanation": "詳盡解釋填空處答案正確的原因、語法規則與修正邏輯"
          }}
        ]
      }}
    }}

    原始錯誤程式碼：
    {errors}
    """})

    final_json = call_gpt(messages, force_json=True)  # **強制 JSON 格式**
    
    # 確保解析 JSON
    return json.loads(final_json)

# 🔹 主程式：執行所有階段
def main():
    # 🔹 測試輸入
    errors = """
    1. 錯誤類型：Runtime Error
       相關程式碼：
       H = input()
       W = input()
       print(H*W)

    2. 錯誤類型：Compiler Error
       相關程式碼：
       name = input(
       print("My name is", name + ".")
    """

    learning_scope = """
    'C1': '變數與資料型態: 介紹Python變數與資料型態、Python互動運算',
    'C2': '數值資料型態運算與字串操作',
    'C3': '列表的建立與存取',
    """

    # 🔹 執行各階段
    classification_result, messages = classify_errors(errors, learning_scope)
    error_analysis, messages = analyze_errors(messages)
    exercises, messages = generate_exercises(messages)
    final_json = generate_final_json(messages, errors)

    # 🔹 印出最終 JSON 結果
    print("\n🔹【最終 JSON 結果】\n", json.dumps(final_json, ensure_ascii=False, indent=4))

    # 🔹 儲存 JSON 結果
    with open("final_output.json", "w", encoding="utf-8") as f:
        json.dump(final_json, f, ensure_ascii=False, indent=4)

    # 🔹 印出 Token 總計
    print(f"\n🔥 總 API 呼叫次數: {total_api_calls}")
    print(f"📌 累計輸入 Token: {total_prompt_tokens}")
    print(f"📌 累計回應 Token: {total_completion_tokens}")
    print(f"📌 總 Token 使用量: {total_prompt_tokens + total_completion_tokens}")

if __name__ == "__main__":
    main()
