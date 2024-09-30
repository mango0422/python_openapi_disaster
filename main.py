import asyncio
import logging
from app.api import fetch_disaster_data
from app.producer import send_to_rabbitmq
from app.database import insert_data, check_new_data, create_tables
from app.scheduler import schedule_task

async def process_data():
    """데이터 수집 후 RabbitMQ로 전송하는 비동기 프로세스."""
    data = await fetch_disaster_data()

    if not data:
        logging.warning("API에서 수신된 데이터가 없습니다.")
        return

    for alert in data:
        # 새로운 데이터인지 확인
        if not await check_new_data(alert['SN']):
            # 데이터베이스에 데이터 삽입
            await insert_data(alert)
            # RabbitMQ로 메시지 전송
            await send_to_rabbitmq(alert)
        else:
            logging.info(f"이미 처리된 데이터입니다: SN={alert['SN']}")

async def main():
    """스케줄러로 90초마다 데이터를 처리하는 메인 함수."""
    # 테이블 생성
    await create_tables()
    await schedule_task(90, process_data)

if __name__ == "__main__":
    logging.info("프로그램이 시작되었습니다.")
    asyncio.run(main())
