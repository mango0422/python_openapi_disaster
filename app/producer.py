import asyncio
import aio_pika
import json
import logging
import os
from datetime import datetime
from app.config import (
    RABBITMQ_HOST,
    RABBITMQ_QUEUE,
    RABBITMQ_PORT,
    RABBITMQ_LOGIN,
    RABBITMQ_PASSWORD,
)
from app.cache import cache_data, save_to_local_cache
from app.database import insert_data
from app.cache import get_redis_connection

LOG_FILE_PATH = "rabbitmq_logs.json"

def default_serializer(obj):
    """datetime 객체를 직렬화 가능하도록 변환"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Object of type {obj.__class__.__name__} is not JSON serializable")

def log_rabbitmq_message(alert_data: dict, status: str):
    """RabbitMQ 메시지를 로컬 파일에 기록."""
    if not os.path.exists(LOG_FILE_PATH):
        with open(LOG_FILE_PATH, "w") as f:
            json.dump({}, f)

    with open(LOG_FILE_PATH, "r") as f:
        try:
            logs = json.load(f)
        except json.JSONDecodeError:
            logs = {}

    logs[alert_data["SN"]] = {
        "data": alert_data,
        "status": status,
        "timestamp": datetime.now(),
    }

    with open(LOG_FILE_PATH, "w") as f:
        json.dump(logs, f, indent=4, default=default_serializer)

async def send_to_rabbitmq(alert_data: dict):
    """RabbitMQ로 메시지를 비동기적으로 전송하고 ACK 확인."""
    retry_count = 0
    max_retries = 5

    log_rabbitmq_message(alert_data, "PENDING")

    while retry_count < max_retries:
        try:
            connection = await aio_pika.connect_robust(
                host=RABBITMQ_HOST,
                port=RABBITMQ_PORT,
                login=RABBITMQ_LOGIN,
                password=RABBITMQ_PASSWORD,
            )

            async with connection:
                channel = await connection.channel()

                queue = await channel.declare_queue(
                    RABBITMQ_QUEUE,
                    durable=True,
                    arguments={"x-queue-type": "quorum"},
                )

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

                log_rabbitmq_message(alert_data, "SUCCESS")
                return

        except aio_pika.exceptions.DeliveryError as e:
            logging.error(f"RabbitMQ 메시지 전송 실패 (SN={alert_data['SN']}): {e}")
        except Exception as e:
            logging.error(f"RabbitMQ 전송 중 예기치 못한 오류 발생: {e}")

        retry_count += 1
        logging.info(f"RabbitMQ 재시도 {retry_count}/{max_retries}")
        await asyncio.sleep(5)

    logging.error(f"RabbitMQ 전송 실패 후 캐싱 시도: SN={alert_data['SN']}")

    # Redis 연결 확인 및 예외 처리 추가
    try:
        redis_conn = await get_redis_connection()
        if redis_conn:  # Redis 연결에 성공했을 때만 처리
            await cache_data(f"rabbitmq_failed_{alert_data['SN']}", alert_data)
        else:
            raise ConnectionError("Redis 연결 실패")

    except (ConnectionError, Exception) as e:  # 예외 처리 범위를 넓혀 모든 오류에 대해 처리
        logging.error(f"Redis 연결 실패 또는 다른 오류 발생: {e}")
        save_to_local_cache(f"rabbitmq_failed_{alert_data['SN']}", alert_data)

        logging.info(
            f"PostgreSQL과 Redis가 다운 상태입니다. 로컬 캐시에 데이터를 저장했습니다. SN={alert_data['SN']}"
        )

    # 전송 실패 시 로그 파일에 실패 상태 업데이트
    log_rabbitmq_message(alert_data, "FAILED")
