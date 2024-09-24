import pika
import json
from app.config import RABBITMQ_HOST, RABBITMQ_QUEUE

async def send_to_rabbitmq(alert_data: dict):
    """RabbitMQ로 메시지를 비동기적으로 전송."""
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
    channel = connection.channel()

    channel.queue_declare(queue=RABBITMQ_QUEUE)
    channel.basic_publish(exchange='', routing_key=RABBITMQ_QUEUE, body=json.dumps(alert_data))
    connection.close()
