import os
from dotenv import load_dotenv

load_dotenv()

# PostgreSQL 설정
DBHOST = os.getenv("DB_HOST")
DBUSER = os.getenv("DBUSER")
DBPASSWORD = os.getenv("DBPASSWORD")
DBNAME = os.getenv("DBNAME")
DBPORT = os.getenv("DBPORT")

# RabbitMQ 설정
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST")
RABBITMQ_QUEUE = os.getenv("RABBITMQ_QUEUE")

# API 설정
SERVICE_KEY = os.getenv("SERVICE_KEY")
BASE_URL = os.getenv("BASE_URL")
