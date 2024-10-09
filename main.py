# main.py
import asyncio
import logging
from urllib.request import Request
from fastapi import FastAPI
from app.gps import app as gps_app
from app.producer import send_data_to_spring_boot  # Spring Boot로 데이터 전송 함수
from app.redis_listener import listen_for_alerts  # Redis에서 이벤트 수신
from app.background_tasks import redis_publish    # Redis에 알림 게시

# FastAPI 애플리케이션
main_app = FastAPI()

# GPS 엔드포인트를 메인 앱에 마운트
main_app.mount("/gps", gps_app)

# 새로운 데이터를 수신하면 Spring Boot로 전송
@main_app.on_event("startup")
async def startup_event():
    asyncio.create_task(listen_for_alerts())

# 알림을 수동으로 발행할 수 있는 API (테스트용)
@main_app.post("/publish-alert/")
async def publish_alert(user_id: str, title: str, body: str):
    await redis_publish(user_id, title, body)
    return {"message": "Alert published successfully"}

# 메인 실행
if __name__ == "__main__":
    import uvicorn
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(main_app, host="0.0.0.0", port=8000)

# Spring Boot에서 ACK 메시지를 받는 엔드포인트
@main_app.post("/ack")
async def receive_ack(request: Request):
    data = await request.json()
    logging.info(f"Received ACK from Spring Boot: {data}")
    return {"status": "ACK logged"}

# 테스트 메시지 발행 API (FastAPI -> Redis -> Spring Boot)
@main_app.post("/publish-test/")
async def publish_test(user_id: str, title: str, body: str):
    await redis_publish(user_id, title, body)
    return {"message": "Test message published to Redis"}