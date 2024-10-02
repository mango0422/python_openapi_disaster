import aio_pika
import json
import logging
from app.config import RABBITMQ_HOST, RABBITMQ_QUEUE, RABBITMQ_PORT, RABBITMQ_LOGIN, RABBITMQ_PASSWORD

async def send_to_rabbitmq(alert_data: dict):
    """RabbitMQ로 메시지를 비동기적으로 전송하고 ACK 확인."""
    try:
        # RabbitMQ 연결
        connection = await aio_pika.connect_robust(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            login=RABBITMQ_LOGIN,
            password=RABBITMQ_PASSWORD
        )

        async with connection:
            channel = await connection.channel()

            # Quorum Queue 선언
            queue = await channel.declare_queue(
                RABBITMQ_QUEUE, 
                durable=True, 
                arguments={"x-queue-type": "quorum"}  # Quorum Queue 설정
            )

            # 메시지 전송 후 확인 (mandatory=True로 설정하여 전송 실패시 예외 발생)
            message = aio_pika.Message(
                body=json.dumps(alert_data).encode(), 
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT
            )

            await channel.default_exchange.publish(
                message, 
                routing_key=queue.name, 
                mandatory=True
            )

            # 전송 후 RabbitMQ의 ACK를 기다림
            logging.info(f"RabbitMQ로 메시지 전송 완료 및 ACK 수신 (SN={alert_data['SN']})")

    except aio_pika.exceptions.DeliveryError as e:
        # 전송 실패 시 처리
        logging.error(f"RabbitMQ 메시지 전송 실패 (SN={alert_data['SN']}): {e}")
    except Exception as e:
        logging.error(f"RabbitMQ 전송 중 예기치 못한 오류 발생: {e}")
