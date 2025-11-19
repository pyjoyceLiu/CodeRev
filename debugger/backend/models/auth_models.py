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

def verify_credentials(stu_id, password):
    """
    驗證學生帳號與密碼是否正確
    """
    connection = get_connection("user")  # 使用 user 資料
    try:
        with connection.cursor() as cursor:
            query = "SELECT stu_id,stu_name FROM user_info WHERE stu_id = %s AND stu_pwd = %s"
            cursor.execute(query, (stu_id, password))
            result = cursor.fetchone()
            if result:
                print(result)
                return {"stu_id": result["stu_id"], "name": result["stu_name"]}
            return None
    finally:
        connection.close()