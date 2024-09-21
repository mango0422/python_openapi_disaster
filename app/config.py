import os
from dotenv import load_dotenv

# .env 파일에서 환경변수 로드
load_dotenv()

# API 및 DB 설정
SERVICE_KEY = os.getenv("SERVICE_KEY")
BASE_URL = os.getenv("BASE_URL")

# PostgreSQL 설정
DBHOST = os.getenv("DB_HOST")
DBUSER = os.getenv("DBUSER")
DBPASSWORD = os.getenv("DBPASSWORD")
DBNAME = os.getenv("DBNAME")
DBPORT = os.getenv("DBPORT")  # 기본 포트는 5432로 설정
