import asyncio
import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.gps import app as gps_app
from app.redis_listener import listen_for_alerts  # Redis에서 이벤트 수신
from app.api import fetch_disaster_data  # API 호출
from app.background_tasks import redis_publish  # Redis에 알림 게시
from app.database import check_new_data, create_tables, insert_data  # 새로운 데이터 확인
from app.scheduler import schedule_task  # 스케줄러


# FastAPI 애플리케이션
@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.info("Starting lifespan context...")

    try:
        await create_tables()  # 테이블 생성 호출
        logging.info("Database tables creation completed.")
    except Exception as e:
        logging.error(f"Error creating database tables: {e}")

    try:
        asyncio.create_task(listen_for_alerts())  # Redis 알림 수신
        logging.info("Listening for alerts started.")
    except Exception as e:
        logging.error(f"Error starting listen_for_alerts: {e}")

    try:
        asyncio.create_task(
            schedule_task(90, check_for_new_data)
        )  # 90초마다 데이터 확인
        logging.info("Scheduled task for new data checking started.")
    except Exception as e:
        logging.error(f"Error starting schedule_task: {e}")

    yield
    logging.info("Application is shutting down.")


main_app = FastAPI(lifespan=lifespan)

# GPS 엔드포인트를 메인 앱에 마운트
main_app.mount("/gps", gps_app)


async def check_for_new_data():
    """새로운 데이터를 확인하고 있으면 Redis Pub/Sub으로 알림을 발행"""
    data_list = await fetch_disaster_data()  # API 호출
    for data in data_list:
        sn = data.get("SN")
        is_new = await check_new_data(sn)  # 새로운 데이터인지 확인
        if not is_new:
            await insert_data(data)  # 새 데이터인 경우 삽입
            await redis_publish(
                data.get("user_id", "default_user"),  # user_id가 없을 경우 기본값 사용
                data.get("title", "Disaster Alert"),  # 기본 제목 설정
                data.get("body", "New disaster alert received."),  # 기본 본문 설정
                data.get("token", "default_token"),  # 기본 토큰 설정
            )
            logging.info(f"New data found: {sn}, inserted and published to Redis.")


# 메인 실행
if __name__ == "__main__":
    import uvicorn

    logging.basicConfig(level=logging.INFO)
    uvicorn.run(main_app, host="0.0.0.0", port=8000)
