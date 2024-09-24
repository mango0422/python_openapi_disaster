import asyncio
from app.api import fetch_disaster_data
from app.producer import send_to_rabbitmq
from app.database import insert_data, check_new_data
from app.scheduler import schedule_task

async def process_data():
    """데이터 수집 후 RabbitMQ로 전송하는 비동기 프로세스."""
    data = await fetch_disaster_data()

    if not data:
        return

    for alert in data:
        # 데이터베이스에 데이터 삽입
        await insert_data(alert)

        # 새 데이터 확인 후 RabbitMQ로 메시지 전송
        if await check_new_data(alert['SN']):
            await send_to_rabbitmq(alert)

async def main():
    """스케줄러로 90초마다 데이터를 처리하는 메인 함수."""
    await schedule_task(90, process_data)

if __name__ == "__main__":
    asyncio.run(main())
