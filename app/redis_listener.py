# app/redis_listener.py
from redis import Redis
import json
from app.producer import send_data_to_spring_boot  # Spring Boot로 데이터 전송 함수

# Redis 구독 설정
async def listen_for_alerts():
    redis_client = Redis(host='localhost', port=6379, db=0)
    pubsub = redis_client.pubsub()
    pubsub.subscribe('alerts')
    
    for message in pubsub.listen():
        if message['type'] == 'message':
            alert_data = json.loads(message['data'])
            await process_alert(alert_data)

# 알림 처리 함수
async def process_alert(alert_data):
    # Redis에서 수신한 알림을 Spring Boot로 전송
    await send_data_to_spring_boot(alert_data)
    print(f"Processed alert for user_id {alert_data['user_id']}")
