from flask import Flask, jsonify  
from flask_cors import CORS
from routes.problems import problems_bp
from routes.student_code import student_code_bp
from routes.feedback import feedback_bp
from routes.auth import auth_bp
from routes.recommendation import recommendation_bp 

app = Flask(__name__)
CORS(app)  # 啟用跨域請求

# 註冊路由模組
app.register_blueprint(auth_bp)
app.register_blueprint(problems_bp, url_prefix='/problems')
app.register_blueprint(student_code_bp, url_prefix='/student_code')
app.register_blueprint(feedback_bp, url_prefix='/feedback')
app.register_blueprint(recommendation_bp, url_prefix='/recommendation')

@app.route("/", methods=["GET"])
def home():
    return "Flask API is running!", 200

@app.route("/api/test", methods=["GET"])
def test_api():
    return jsonify({"message": "API is working"}), 200

if __name__ == "__main__":
    # app.run(host="0.0.0.0", port=7001)  # 讓 Flask 監聽 7001 Port
    app.run(debug=True)     # 本地端測試
