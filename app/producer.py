import aio_pika
import json
from app.config import RABBITMQ_HOST, RABBITMQ_QUEUE

async def send_to_rabbitmq(alert_data: dict):
    """RabbitMQ로 메시지를 비동기적으로 전송."""
    connection = await aio_pika.connect_robust(RABBITMQ_HOST)
    async with connection:
        channel = await connection.channel()
        
        # 큐 선언
        queue = await channel.declare_queue(RABBITMQ_QUEUE, durable=True)
        
        # 메시지 전송
        await channel.default_exchange.publish(
            aio_pika.Message(body=json.dumps(alert_data).encode()),
            routing_key=queue.name
        )
