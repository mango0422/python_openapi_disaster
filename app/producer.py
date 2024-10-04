import asyncio
import aio_pika
import json
import logging
from app.config import (
    RABBITMQ_HOST,
    RABBITMQ_QUEUE,
    RABBITMQ_PORT,
    RABBITMQ_LOGIN,
    RABBITMQ_PASSWORD,
)
from app.cache import cache_data


async def send_to_rabbitmq(alert_data: dict):
    """RabbitMQ로 메시지를 비동기적으로 전송하고 ACK 확인."""
    retry_count = 0
    max_retries = 5

    while retry_count < max_retries:
        try:
            # RabbitMQ 연결
            connection = await aio_pika.connect_robust(
                host=RABBITMQ_HOST,
                port=RABBITMQ_PORT,
                login=RABBITMQ_LOGIN,
                password=RABBITMQ_PASSWORD,
            )

            async with connection:
                channel = await connection.channel()

                # Quorum Queue 선언
                queue = await channel.declare_queue(
                    RABBITMQ_QUEUE,
                    durable=True,
                    arguments={"x-queue-type": "quorum"},  # Quorum Queue 설정 유지
                )

                # 메시지 전송 후 확인 (mandatory=True로 설정하여 전송 실패 시 예외 발생)
                message = aio_pika.Message(
                    body=json.dumps(alert_data).encode(),
                    delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
                )

                await channel.default_exchange.publish(
                    message, routing_key=queue.name, mandatory=True
                )

                logging.info(
                    f"RabbitMQ로 메시지 전송 완료 및 ACK 수신 (SN={alert_data['SN']})"
                )
                return  # 성공 시 종료

        except aio_pika.exceptions.DeliveryError as e:
            logging.error(f"RabbitMQ 메시지 전송 실패 (SN={alert_data['SN']}): {e}")
        except Exception as e:
            logging.error(f"RabbitMQ 전송 중 예기치 못한 오류 발생: {e}")

        retry_count += 1
        logging.info(f"RabbitMQ 재시도 {retry_count}/{max_retries}")
        await asyncio.sleep(5)  # 5초 후 재시도

    # 최대 재시도 횟수 초과 시 Redis에 메시지 저장
    await cache_data(f"rabbitmq_failed_{alert_data['SN']}", alert_data)
    logging.error(f"RabbitMQ 전송 실패 후 Redis에 캐싱됨: SN={alert_data['SN']}")
