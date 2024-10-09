# app/scheduler.py
import asyncio
import logging

async def schedule_task(interval, task):
    """주기적으로 작업을 실행하는 스케줄러."""
    while True:
        logging.info(f"Starting scheduled task: {task.__name__}")
        await task()
        await asyncio.sleep(interval)
