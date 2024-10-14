# app/background_tasks.py
import logging
from redis import Redis
import json


# Redis Pub/Sub 알림 게시 함수 (FCM 형식에 맞게)
async def redis_publish(user_id: str, title: str, body: str, token: str):
    redis_client = Redis(host="localhost", port=6379, db=0)

    # FCM 메시지 형식으로 데이터 구성
    fcm_message = {
        "to": token,  # FCM 토큰 (특정 사용자에게 보낼 때)
        "notification": {"title": title, "body": body},  # 알림 제목  # 알림 본문
        "data": {
            "user_id": user_id,  # 추가 데이터 필드
        },
    }

    # Redis 채널에 FCM 형식의 메시지 발행
    redis_client.publish("alerts", json.dumps(fcm_message))
    logging.info(f"Published FCM message to Redis: {fcm_message}")
