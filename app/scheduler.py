import asyncio
import logging

async def schedule_task(interval: int, task: callable):
    """주기적으로 작업을 실행하는 스케줄러."""
    while True:
        logging.info("작업 시작.")
        await task()
        logging.info(f"{interval}초 후에 다음 작업을 시작합니다.")
        await asyncio.sleep(interval)
