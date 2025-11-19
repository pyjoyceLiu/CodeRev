import pymysql
from config import DATABASES
import re
import json
from sqlalchemy.orm import sessionmaker
from models.stdcode_models import Submission, RESULT_MAPPING
from config import DATABASES
from sqlalchemy.sql import func
from sqlalchemy import create_engine
from models.oj_models import get_problem_by_problem_id 


# 固定週次時間範圍
WEEK_TIME_RANGES = {
    1: {"start": "2025-01-01", "end": "2025-09-09"},    
    2: {"start": "2025-09-10", "end": "2025-09-16"},    
    3: {"start": "2025-09-17", "end": "2025-09-23"},    
    4: {"start": "2025-09-24", "end": "2025-09-30"},    
    5: {"start": "2025-10-01", "end": "2025-10-07"},    
    6: {"start": "2025-10-08", "end": "2025-10-14"},    
    7: {"start": "2025-10-15", "end": "2025-10-21"},    
    8: {"start": "2025-10-22", "end": "2025-10-28"},    
    9: {"start": "2025-10-29", "end": "2025-11-04"},    
    10: {"start": "2025-11-05", "end": "2025-11-30"},   # 運動會，不回顧
    11: {"start": "2025-05-01", "end": "2025-05-07"},   # 期中考，不回顧
    12: {"start": "2025-05-08", "end": "2025-05-14"},   # 尚未改動
    13: {"start": "2025-05-15", "end": "2025-05-21"},   # 尚未改動
    14: {"start": "2025-05-22", "end": "2025-05-28"},   # 尚未改動
    15: {"start": "2025-05-29", "end": "2025-06-04"},   # 尚未改動
    16: {"start": "2025-06-05", "end": "2025-06-11"},   # 期末考，不回顧
    # 添加更多週次範圍...
}

# 每週已學章節
WEEKLY_LEARNED_CONCEPTS = {
    1: ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"],
    2: ["C1"],
    3: ["C1", "C2"],
    4: ["C1", "C2", "C3"],
    5: ["C1", "C2", "C3"],
    6: ["C1", "C2", "C3", "C4"],
    7: ["C1", "C2", "C3", "C4"],
    8: ["C1", "C2", "C3", "C4", "C5"],
    9: ["C1", "C2", "C3", "C4", "C5"],
    10: ["C1", "C2", "C3", "C4", "C5", "C6"],
    11: ["C1", "C2", "C3", "C4", "C5", "C6"],
    12: ["C1", "C2", "C3", "C4", "C5", "C6"],
    13: ["C1", "C2", "C3", "C4", "C5", "C6"],
    14: ["C1", "C2", "C3", "C4", "C5", "C6", "C7"],
    15: ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"],
    16: ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"]
}


# 章節內容對應
CONCEPT_DETAILS = {
    'C1': '變數與資料型態: 介紹Python變數與資料型態、Python互動運算，學習如何使用type()、input() print(value,…,value,sep="",end="\n",file=sys.stdout)以及簡單字串連接方法，例如：+、,等。',
    'C2': '數值資料型態運算與字串操作: 介紹數值資料型態運算（+、-、*、/、//）及字串資料型態運算（+、切片）。學習基本的算術運算（四則運算、次方、取餘數）及字串的索引、切片、判斷、轉換與搜尋操作，熟悉index、slicing、len(s)、find()、count()、str in string等方法。',
    'C3': '列表的建立與存取: 介紹列表(List)的建立、存取及常用方法。學習單層和多層列表的使用，掌握len(list)、list()、append()、remove()、split()、str.join(list)、insert()、count()、index()、reverse()、sort()等函式的使用方法。',
    'C4': '條件結構: 介紹單向/雙向選擇結構、關係/邏輯運算子、多向/巢狀選擇結構。熟悉if、elif、else、or、and、not、==、>=、<=、<、>、!=的使用。',
    'C5': 'for 迴圈: 介紹程式執行結構、迴圈的必要性、如何取得列表中的資料。掌握for in list、for in range、break、continue、巢狀for loop的使用方式。',
    'C6': 'while 迴圈: 介紹while迴圈的基本概念、迴圈控制（break與continue）、while與for的差異、無窮迴圈。學習while loop、continue、break的使用方式。',
    'C7': '字典的使用: 介紹字典(Dict)的概念、使用方法以及與列表(List)的差別。熟悉dict()、keys()、values()、get()、del、in、not in的使用方式。',
    'C8': '函式的定義與使用: 介紹函式名稱、傳入參數、傳出參數及其可用位置，探討區域變數與全域變數的使用，掌握def、return、global等方法。'
}

def get_connection(db_name):
    db_config = DATABASES.get(db_name)
    return pymysql.connect(
        host=db_config["host"],
        user=db_config["user"],
        password=db_config["password"],
        db=db_config["db"],
        cursorclass=pymysql.cursors.DictCursor,
    )

#  儲存學生的練習題作答記錄。
def save_practice_attempt(student_id, week, question_index, user_answers, correct_answers, is_correct, attempt_number):
    """
    - student_id: 學生 ID
    - week: 週次
    - question_index: 該題在本週練習題的索引
    - user_answers: 學生輸入的答案（JSON 格式）
    - correct_answers: 正確答案（JSON 格式）
    - is_correct: 是否答對（1 = 正確, 0 = 錯誤）
    - attempt_number: 學生第幾次嘗試
    """
    connection = get_connection("debugging")  
    try:
        with connection.cursor() as cursor:
            query = """
            INSERT INTO practice_attempts (student_id, week, question_index, user_answers, correct_answers, is_correct, attempt_time, attempt_number)
            VALUES (%s, %s, %s, %s, %s, %s, NOW(), %s)
            """
            cursor.execute(query, (
                student_id, week, question_index, json.dumps(user_answers), json.dumps(correct_answers), is_correct, attempt_number
            ))
            connection.commit()
    finally:
        connection.close()

#     查詢學生某週的所有練習題作答紀錄。
def get_practice_attempts(student_id, week):
    """ 查詢學生某週的所有練習題作答紀錄，確保回傳最新的作答狀態 """
    connection = get_connection("debugging")  # 確保連線資料庫
    try:
        with connection.cursor() as cursor:
            query = """
            SELECT question_index, user_answers, correct_answers, is_correct, attempt_time, attempt_number
            FROM practice_attempts
            WHERE student_id = %s AND week = %s
            ORDER BY question_index, attempt_time DESC
            """
            cursor.execute(query, (student_id, week))
            results = cursor.fetchall()

            # 整理成 {question_index: latest_attempt}
            latest_attempts = {}
            for row in results:
                q_index = row["question_index"]
                if q_index not in latest_attempts or row["attempt_time"] > latest_attempts[q_index]["attempt_time"]:
                    latest_attempts[q_index] = row

            return list(latest_attempts.values())  # 回傳最新的作答狀態
    finally:
        connection.close()



# 保存補救教材內容
def save_remedial_content(student_id, week, concepts, content, error_data):
    try:
        # print(f"🔹 儲存概念: {concepts}")
        # print(f"🔹 儲存內容: {json.dumps(content, ensure_ascii=False, indent=2)}")
        # print(f"🔹 錯誤資料: {json.dumps(error_data, ensure_ascii=False, indent=2)}")

        connection = get_connection("debugging")
        with connection.cursor() as cursor:
            query = """
            INSERT INTO remedial_content (student_id, week, gpt_concepts, gpt_content, learned_concepts, error_data, created_time)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
            """
            cursor.execute(query, (
                student_id, week, 
                json.dumps(concepts), 
                json.dumps(content), 
                ", ".join(WEEKLY_LEARNED_CONCEPTS.get(week, [])), 
                json.dumps(error_data)
            ))
            connection.commit()
    
    except Exception as e:
        print(f" 資料庫寫入錯誤: {e}")
        return {"error": f"資料庫錯誤: {str(e)}"}
    
    finally:
        connection.close()





#     紀錄passed_threshold變更時間。
def log_passed_threshold_change(student_id, week, passed_threshold):
    connection = get_connection("debugging")
    try:
        with connection.cursor() as cursor:
            query = """
            INSERT INTO passed_threshold_log (student_id, week, passed_threshold)
            VALUES (%s, %s, %s)
            """
            cursor.execute(query, (student_id, week, passed_threshold))
            connection.commit()
    finally:
        connection.close()



# 更新學生反饋
def update_remedial_feedback(student_id, week, feedback):
    connection = get_connection("debugging")
    try:
        with connection.cursor() as cursor:
            query = """
            UPDATE remedial_content
            SET user_feedback = %s
            WHERE student_id = %s AND week = %s
            """
            cursor.execute(query, (feedback, student_id, week))
            connection.commit()
    finally:
        connection.close()

# 更新學生答題情況
def update_answer_status(student_id, week ,passed_threshold):
    connection = get_connection("debugging")
    try:
        with connection.cursor() as cursor:
            query = """
            UPDATE remedial_content
            SET passed_threshold = %s
            WHERE student_id = %s AND week = %s
            """
            cursor.execute(query, (1 if passed_threshold else 0, student_id, week))
            connection.commit()
    finally:
        connection.close()



# 獲取所有補救教材內容
def get_remedial_content(student_id, week):
    connection = get_connection("debugging")
    try:
        with connection.cursor() as cursor:
            query = """
            SELECT gpt_concepts, gpt_content, learned_concepts, error_data
            FROM remedial_content
            WHERE student_id = %s AND week = %s
            """
            cursor.execute(query, (student_id, week))
            result = cursor.fetchone()
            if result:
                result["gpt_concepts"] = json.loads(result["gpt_concepts"])
                result["gpt_content"] = json.loads(result["gpt_content"])
                result["learned_concepts"] = result["learned_concepts"].split(", ")
                result["error_data"] = json.loads(result["error_data"])
                return result
            else:
                return None
    finally:
        connection.close()


# 獲取補救教材的錯誤相關概念
def get_error_related_concepts(student_id, week):
    remedial_content = get_remedial_content(student_id, week)
    if remedial_content:
        # 返回 JSON 字段中的概念列表
        return remedial_content.get("gpt_concepts", [])
    return []

# 獲取獲取補救教材的已學習相關概念
def get_learned_concepts(student_id, week):
    remedial_content = get_remedial_content(student_id, week)
    if remedial_content:
        # 返回 JSON 字段中的概念列表
        return remedial_content.get("learned_concepts", [])
    return WEEKLY_LEARNED_CONCEPTS[week] #無錯誤觀念，單純顯示概念圖

# 獲取補救教材的內容部分
def get_remedial_content_details(student_id, week):
    remedial_content = get_remedial_content(student_id, week)
    if remedial_content:
        # 返回 JSON 字段中的補救內容
        return remedial_content.get("gpt_content", {})
    return {}

# 獲取學生對補救教材的反饋
def get_student_feedback(student_id, week):
    remedial_content = get_remedial_content(student_id, week)
    if remedial_content:
        return remedial_content.get("user_feedback")
    return None

# 統計指定週次的錯誤類型
def get_errors_by_week(student_id, start_time, end_time):
    """
    查詢學生在指定週次內的錯誤訊息統計（按錯誤類型分類）
    """
    oj_db_uri = f"postgresql://{DATABASES['oj']['user']}:{DATABASES['oj']['password']}@{DATABASES['oj']['host']}/{DATABASES['oj']['db']}"
    engine = create_engine(oj_db_uri)
    Session = sessionmaker(bind=engine)
    try:
        # 查詢錯誤次數 (GROUP BY result)
        session = Session()
        error_counts = (
            session.query(Submission.result, func.count(Submission.result))
            .filter(
                Submission.username == student_id,
                Submission.create_time.between(start_time, end_time),
                Submission.result != 0,  # 只統計錯誤，不包含成功提交
                Submission.result != 1,  # 不包含LTE
            )
            .group_by(Submission.result)
            .all()
        )

        # **轉換 result 為可讀的錯誤類型**
        error_stats = {
            RESULT_MAPPING.get(result, f"Unknown Error ({result})"): count
            for result, count in error_counts
        }
        
        return {"error_stats": error_stats}
    
    except Exception as e:
        print(f"Error fetching weekly error stats: {e}")
        return {"error": str(e)}
    
    finally:
        session.close()

# 查詢學生指定週次的錯誤類型及相關程式碼
def get_errors_by_week_with_code(student_id, start_time, end_time):
    """
    查詢學生在指定週內所有的錯誤類型、相關程式碼與題目內容
    """
    oj_db_uri = f"postgresql://{DATABASES['oj']['user']}:{DATABASES['oj']['password']}@{DATABASES['oj']['host']}/{DATABASES['oj']['db']}"
    engine = create_engine(oj_db_uri)
    Session = sessionmaker(bind=engine)

    try:
        session = Session()
        errors = (
            session.query(Submission)
            .filter(
                Submission.username == student_id,
                Submission.create_time.between(start_time, end_time),
                Submission.result != 0,  # 只篩選錯誤紀錄
				Submission.result != 1  # 不包含LTE
            )
            .all()
        )

        if not errors:
            return []
        errors_data = []
        for error in errors:
            # 確保 error 物件的屬性存取正確
            error_type = RESULT_MAPPING.get(error.result, f"Unknown Error ({error.result})")
            code = error.code if hasattr(error, 'code') else "No Code Provided"
            problem_id = error.problem_id if hasattr(error, 'problem_id') else None
            
            # 使用函式 get_problem_by_problem_id 來查詢題目內容
            problem_data = get_problem_by_problem_id(problem_id) if problem_id else {"title": "Unknown Problem", "description": "No problem data found."}
            
            errors_data.append({
                "problem_id": problem_id,
                "problem_content": problem_data,
                "error_type": error_type,
                "code": code                
            })
        
        # 遍歷 errors_data
        # print("[DEBUG] 錯誤資料檢查:")
        # for err in errors_data:
        #     print(f"error_type: {err['error_type']}, code: {err['code']}, problem_id: {err['problem_id']}, problem_content: {err['problem_content']}")

        return errors_data
    
    except Exception as e:
        print(f"Error fetching weekly errors with code: {e}")
        return []
    
    finally:
        session.close()



#     計算該學生是否達到 70% 的正確率，並更新 `remedial_content.passed_threshold` 欄位。
def update_passed_threshold(student_id, week):
    connection = get_connection("debugging")
    try:
        with connection.cursor() as cursor:
            # 取得該週的補救教材內容
            remedial_content = get_remedial_content(student_id, week)
            
            if not remedial_content or "gpt_content" not in remedial_content:
                print(f"[DEBUG] Student {student_id}, Week {week}: No remedial content found.")
                return  # 沒有補救教材，不更新

            exercises = remedial_content["gpt_content"].get("exercises", {})

            # **支援新舊格式**
            if isinstance(exercises, dict) and "questions" in exercises:
                total_questions = len(exercises["questions"])  # 新格式 (single_choice)
            elif isinstance(exercises, list):
                total_questions = len(exercises)  # 舊格式 (fill_in_the_blank)
            else:
                total_questions = 0

            if total_questions == 0:
                print(f"[DEBUG] Student {student_id}, Week {week}: No exercises found.")
                return  # 沒有練習題則不更新

            # 查詢學生已答對的題目數
            query = """
            SELECT COUNT(DISTINCT question_index) AS correct_count
            FROM practice_attempts
            WHERE student_id = %s AND week = %s AND is_correct = 1
            """
            cursor.execute(query, (student_id, week))
            result = cursor.fetchone()
            correct_count = result["correct_count"] if result and result["correct_count"] is not None else 0

            print(f"[DEBUG] Student {student_id}, Week {week}: Total Questions = {total_questions}, Correct Answers = {correct_count}")

            # 計算正確率是否達標（70%）
            passed_threshold = int(correct_count / total_questions >= 0.7)

            # 檢查 `remedial_content` 是否已經存在
            select_query = """
            SELECT passed_threshold FROM remedial_content
            WHERE student_id = %s AND week = %s
            """
            cursor.execute(select_query, (student_id, week))
            current_status = cursor.fetchone()

            if current_status is None:
                print(f"[DEBUG] Student {student_id}, Week {week}: remedial_content does not exist, skipping update.")
                return  # 如果 `remedial_content` 尚未建立，則不更新

            # 只有當 `passed_threshold` 變更時才記錄
            if current_status["passed_threshold"] != passed_threshold:
                update_query = """
                UPDATE remedial_content
                SET passed_threshold = %s
                WHERE student_id = %s AND week = %s
                """
                cursor.execute(update_query, (passed_threshold, student_id, week))
                connection.commit()
                print(f"[DEBUG] Student {student_id}, Week {week}: passed_threshold updated to {passed_threshold}")

                # 記錄變更時間
                log_passed_threshold_change(student_id, week, passed_threshold)
            else:
                print(f"[DEBUG] Student {student_id}, Week {week}: passed_threshold unchanged.")

    finally:
        connection.close()



#     查詢學生某週的 `passed_threshold` 變更歷史記錄
def get_passed_threshold_history(student_id, week):
    connection = get_connection("debugging")
    try:
        with connection.cursor() as cursor:
            query = """
            SELECT passed_threshold, changed_at
            FROM passed_threshold_log
            WHERE student_id = %s AND week = %s
            ORDER BY changed_at DESC
            """
            cursor.execute(query, (student_id, week))
            return cursor.fetchall()
    finally:
        connection.close()
