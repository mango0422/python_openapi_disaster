import os
import requests
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

# API 및 DB 설정
SERVICE_KEY = os.getenv("SERVICE_KEY")
BASE_URL = os.getenv("BASE_URL")
DBHOST = os.getenv("DB_HOST")
DBUSER = os.getenv("DBUSER")
DBPASSWORD = os.getenv("DBPASSWORD")
DBNAME = os.getenv("DBNAME")
DBPORT = os.getenv("DBPORT", 5432)  # 기본 포트 5432

# HTTP 세션 설정 (재사용 가능)
SESSION = requests.Session()
