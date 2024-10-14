# app/log_file.py
import logging
from datetime import datetime
import os


async def save_to_log_file(message: str):
    """메시지를 로그 파일에 저장하고 주기적으로 전송."""
    try:
        file_name = "message_log.txt"
        with open(file_name, "a") as f:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{current_time}] {message}\n")
            logging.info(f"메시지를 로그 파일에 저장: {message}")

    except Exception as e:
        logging.error(f"로그 파일 저장 또는 전송 중 오류 발생: {e}")
