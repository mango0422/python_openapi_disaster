import os
import time
import logging
import psutil
from app.db import save_alerts_to_db
from app.models import create_table
from app.config import SESSION
from app.api import fetch_disaster_data

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)


# 리소스 사용량 출력 함수
def print_resource_usage():
    process = psutil.Process(os.getpid())
    mem_info = process.memory_info()
    cpu_percent = process.cpu_percent(interval=1)  # CPU 사용률(%)

    logging.info(
        f"Memory usage: {mem_info.rss / (1024 * 1024):.2f} MB"
    )  # 메모리 사용량(MB)
    logging.info(f"CPU usage: {cpu_percent:.2f} %")  # CPU 사용률(%)


if __name__ == "__main__":
    create_table()  # 최초 실행 시 테이블 생성
    while True:
        start_time = time.time()
        logging.info("Job started.")

        # 리소스 사용량 측정
        print_resource_usage()

        alerts = fetch_disaster_data(SESSION)
        save_alerts_to_db(alerts)

        end_time = time.time()
        elapsed_time = end_time - start_time
        logging.info(f"Job finished. Elapsed time: {elapsed_time:.2f} seconds")

        # 리소스 사용량 다시 측정
        print_resource_usage()

        time.sleep(90)
