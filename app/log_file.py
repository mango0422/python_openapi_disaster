import paramiko
import logging
from datetime import datetime
import os
from app.config import REMOTE_HOST, REMOTE_PORT, REMOTE_USERNAME, REMOTE_PASSWORD, REMOTE_PATH

async def save_to_log_file(message: str):
    """메시지를 로그 파일에 저장하는 함수."""
    try:
        file_name = 'message_log.txt'
        with open(file_name, 'a') as f:
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"[{current_time}] {message}\n")
            logging.info(f"메시지를 로그 파일에 저장: {message}")

        # SFTP로 로그 파일을 외부 서버로 전송
        await send_log_to_remote(file_name)

    except Exception as e:
        logging.error(f"로그 파일 저장 또는 전송 중 오류 발생: {e}")


async def send_log_to_remote(file_name):
    """로그 파일을 SFTP로 외부 서버에 전송하는 함수."""
    try:
        transport = paramiko.Transport((REMOTE_HOST, REMOTE_PORT))
        transport.connect(username=REMOTE_USERNAME, password=REMOTE_PASSWORD)

        sftp = paramiko.SFTPClient.from_transport(transport)
        sftp.put(file_name, os.path.join(REMOTE_PATH, file_name))
        logging.info(f"로그 파일 전송 완료: {file_name}")

        sftp.close()
        transport.close()
    except Exception as e:
        logging.error(f"SFTP 전송 중 오류 발생: {e}")
