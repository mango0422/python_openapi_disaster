# Dockerfile
FROM python:3.12.6-slim

WORKDIR /app

# 필요 라이브러리 설치
COPY requirements.txt .
RUN pip install -r requirements.txt

# 애플리케이션 파일 복사
COPY . .

# main.py 실행
CMD ["python", "main.py"]
