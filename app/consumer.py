import aio_pika
import logging
from app.log_file import save_to_log_file, transfer_log_to_vm
from app.rabbitmq_cleanup import delete_all_messages

async def consume_from_rabbitmq():
    """RabbitMQ에서 메시지를 소비."""
    try:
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
                arguments={"x-queue-type": "quorum"}
            )

            # 메시지 소비 시작 (manual_ack=True)
            async with queue.iterator() as queue_iter:
                async for message in queue_iter:
                    async with message.process(requeue=False):
                        logging.info(f"RabbitMQ로부터 메시지 수신: {message.body.decode()}")
                        # 메시지를 파일로 저장
                        await save_to_log_file(message.body.decode())
                        await message.ack()

    except Exception as e:
        logging.error(f"RabbitMQ 소비 중 오류 발생: {e}")

async def daily_cleanup():
    """RabbitMQ 메시지를 로그 파일로 저장하고 전송 후 큐에서 삭제하는 작업."""
    try:
        # RabbitMQ에서 메시지 소비하고 로그 파일로 저장
        await consume_from_rabbitmq()
        # 로그 파일을 외부 VM으로 전송
        await transfer_log_to_vm()
        # 메시지 전송 후 큐 비우기
        await delete_all_messages()
        logging.info("RabbitMQ 큐 메시지 삭제 및 로그 전송 성공.")
    except Exception as e:
        logging.error(f"로그 전송 및 큐 삭제 작업 중 오류 발생: {e}")
        # 오류 발생 시 5초 후 재시도
        await asyncio.sleep(5)
        await daily_cleanup()
