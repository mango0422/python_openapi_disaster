import aio_pika
import logging
from app.config import RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_LOGIN, RABBITMQ_PASSWORD, RABBITMQ_QUEUE

async def delete_all_messages():
    """RabbitMQ 큐에서 모든 메시지를 삭제."""
    try:
        connection = await aio_pika.connect_robust(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            login=RABBITMQ_LOGIN,
            password=RABBITMQ_PASSWORD
        )
        
        async with connection:
            channel = await connection.channel()
            queue = await channel.declare_queue(
                RABBITMQ_QUEUE,
                durable=True,
                arguments={"x-queue-type": "quorum"}
            )
            
            await queue.purge()  # 큐 비우기
            logging.info("RabbitMQ 큐가 성공적으로 비워졌습니다.")
    
    except Exception as e:
        logging.error(f"RabbitMQ 큐 삭제 중 오류 발생: {e}")
