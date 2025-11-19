from models.oj_models import Problem
from sqlalchemy import Column, Integer, Text, JSON, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from sqlalchemy import and_, or_
from config import DATABASES
import re
from datetime import datetime

RESULT_MAPPING = {
            0: "Accepted",
            -1: "Wrong Answer",
            -2: "Compiler Error",
            4: "RunTime Error",
            1: "Time Limit Exceeded",
        }

Base = declarative_base()

# 建立連接
oj_db_uri = f"postgresql://{DATABASES['oj']['user']}:{DATABASES['oj']['password']}@{DATABASES['oj']['host']}/{DATABASES['oj']['db']}"
engine = create_engine(oj_db_uri)
Session = sessionmaker(bind=engine)

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Submission(Base):
    __tablename__ = 'submission'

    id = Column(Text, primary_key=True)
    contest_id = Column(Integer)
    problem_id = Column(Integer)
    create_time = Column(DateTime(timezone=True))
    user_id = Column(Integer)
    code = Column(Text)
    result = Column(Integer)
    info = Column(JSON)
    language = Column(Text)
    shared = Column(Boolean)
    statistic_info = Column(JSON)
    username = Column(Text)
    ip = Column(Text)
    
    def to_dict(self):
        return {
            "id": self.id,
            "contest_id": self.contest_id,
            "problem_id": self.problem_id,
            "create_time": self.create_time.isoformat() if self.create_time else None,
            "user_id": self.user_id,
            "code": self.code,
            "result": self.result,
            "info": self.info,
            "language": self.language,
            "shared": self.shared,
            "statistic_info": self.statistic_info,
            "username": self.username,
            "ip": self.ip
        }



def get_latest_student_code(stu_id, problem_id):
    session = Session()
    try:
        # 結果對應表
        

        # 透過 oj_model 找到對應的題目內部 id
        problem = session.query(Problem).filter(Problem._id == problem_id).first()
        if not problem:
            return None  # 若問題不存在則返回None

        # 查詢學生最新提交的程式碼與結果
        submission = session.query(Submission) \
            .filter(Submission.username == stu_id, Submission.problem_id == problem.id) \
            .order_by(Submission.create_time.desc()) \
            .first()

        if submission:
            # 轉換 result 成對應文字
            result_text = RESULT_MAPPING.get(submission.result, "Unknown Error")
            return {
                'code': submission.code,
                'result': result_text  # 回傳對應的文字
            }
        else:
            return None

    finally:
        session.close()


