# app/background_tasks.py
import logging
from redis import Redis
import json

# Redis Pub/Sub 알림 게시 함수
async def redis_publish(user_id: str, title: str, body: str):
    redis_client = Redis(host='localhost', port=6379, db=0)
    alert_data = {
        "user_id": user_id,
        "title": title,
        "body": body
    }
    redis_client.publish('alerts', json.dumps(alert_data))
    logging.info(f"Published message to Redis: {alert_data}")