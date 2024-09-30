# app/producer.py
import aio_pika
import json
import logging
from app.config import RABBITMQ_HOST, RABBITMQ_QUEUE, RABBITMQ_PORT, RABBITMQ_LOGIN, RABBITMQ_PASSWORD

async def send_to_rabbitmq(alert_data: dict):
    """RabbitMQ로 메시지를 비동기적으로 전송."""
    try:
        connection = await aio_pika.connect_robust(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            login=RABBITMQ_LOGIN,
            password=RABBITMQ_PASSWORD
        )
        
        async with connection:
            channel = await connection.channel()
            
            # 큐 선언 (큐 이름은 .env 파일에서 설정한 RABBITMQ_QUEUE 값 사용)
            queue = await channel.declare_queue(RABBITMQ_QUEUE, durable=True)
            
            # 메시지 전송
            await channel.default_exchange.publish(
                aio_pika.Message(body=json.dumps(alert_data).encode()),
                routing_key=queue.name
            )
            logging.info(f"RabbitMQ로 메시지 전송 완료: {alert_data['SN']}")
    except Exception as e:
        logging.error(f"RabbitMQ 연결 오류: {e}")
