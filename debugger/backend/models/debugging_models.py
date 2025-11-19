import pymysql
from config import DATABASES

def get_connection(db_name):
    """
    建立資料庫連線
    :param db_name: 資料庫名稱
    :return: pymysql.Connection
    """
    db_config = DATABASES.get(db_name)
    if not db_config:
        raise ValueError(f"Database configuration for {db_name} not found")
    
    return pymysql.connect(
        host=db_config["host"],
        user=db_config["user"],
        password=db_config["password"],
        db=db_config["db"],
        cursorclass=pymysql.cursors.DictCursor  # 返回字典格式的結果
    )

def save_gpt_feedback(student_id, problem_id, system_prompt, user_prompt, gpt_feedback):
    """
    新增 GPT 回饋記錄
    """
    connection = get_connection("debugging")
    try:
        with connection.cursor() as cursor:
            query = """
            INSERT INTO gpt_feedback (student_id, problem_id, system_prompt, user_prompt, gpt_feedback, created_time)
            VALUES (%s, %s, %s, %s, %s, NOW())
            """
            cursor.execute(query, (student_id, problem_id, system_prompt, user_prompt, gpt_feedback))
            connection.commit()
    finally:
        connection.close()

def save_user_feedback(student_id, problem_id, user_feedback):
    """
    更新學生反饋
    """
    connection = get_connection("debugging")
    try:
        with connection.cursor() as cursor:
            query = """
            UPDATE gpt_feedback
            SET user_feedback = %s
            WHERE student_id = %s AND problem_id = %s
            ORDER BY created_time DESC
            LIMIT 1
            """
            cursor.execute(query, (user_feedback, student_id, problem_id))
            connection.commit()
    finally:
        connection.close()

def get_feedback(student_id, problem_id):
    """
    查詢 GPT 回饋與學生反饋
    """
    connection = get_connection("debugging")
    try:
        with connection.cursor() as cursor:
            query = """
            SELECT system_prompt, user_prompt, gpt_feedback, user_feedback
            FROM gpt_feedback
            WHERE student_id = %s AND problem_id = %s
            ORDER BY created_time DESC
            LIMIT 1
            """
            cursor.execute(query, (student_id, problem_id))
            result = cursor.fetchone()
        return result
    finally:
        connection.close()
