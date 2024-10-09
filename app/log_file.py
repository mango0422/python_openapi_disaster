# app/log_file.py
import asyncssh
import logging
from datetime import datetime
import os
from app.config import REMOTE_HOST, REMOTE_PORT, REMOTE_USERNAME, REMOTE_PASSWORD, REMOTE_PATH

async def save_to_log_file(message: str):
    """메시지를 로그 파일에 저장하고 주기적으로 전송."""
    try:
        file_name = 'message_log.txt'
        with open(file_name, 'a') as f:
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"[{current_time}] {message}\n")
            logging.info(f"메시지를 로그 파일에 저장: {message}")

        await send_log_to_remote(file_name)

    except Exception as e:
        logging.error(f"로그 파일 저장 또는 전송 중 오류 발생: {e}")

async def send_log_to_remote(file_name):
    """로그 파일을 SFTP로 외부 서버에 전송 (비동기 방식)."""
    try:
        async with asyncssh.connect(REMOTE_HOST, port=REMOTE_PORT, username=REMOTE_USERNAME, password=REMOTE_PASSWORD) as conn:
            async with conn.start_sftp_client() as sftp:
                await sftp.put(file_name, os.path.join(REMOTE_PATH, file_name))
                logging.info(f"로그 파일 전송 완료: {file_name}")

    except Exception as e:
        logging.error(f"SFTP 전송 중 오류 발생: {e}")
