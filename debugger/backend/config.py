# config.py
import pymysql.cursors

DATABASES = {
    "viscode": {
        "host": "140.115.53.151",
        "user": "kslab",
        "password": "Kslab35356!",
        "db": "viscode_v2",
        "cursorclass": pymysql.cursors.DictCursor  
    },
    "user": {
        "host": "140.115.53.151",
        "user": "kslab",
        "password": "Kslab35356!",
        "db": "CodeFlowGen",
        "cursorclass": pymysql.cursors.DictCursor  
    },
    "oj": {
        "host": "140.115.53.149",
        "user": "kslab",
        "password": "Kslab35356!",
        "db": "onlinejudge",
    },
    "debugging": {
        "host": "140.115.53.151",
        "user": "kslab",
        "password": "Kslab35356!",
        "db": "debugging",
        "cursorclass": pymysql.cursors.DictCursor,
    },
    
}
# OpenAI 配置
OPENAI_API_KEY = ""
