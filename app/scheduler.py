import asyncio
import logging
from datetime import datetime, timedelta
from pytz import timezone
from app.consumer import daily_cleanup

KST = timezone('Asia/Seoul')

async def schedule_task(interval: int, task: callable):
    """주기적으로 작업을 실행하는 스케줄러."""
    while True:
        logging.debug("작업 시작.")
        await task()
        logging.debug(f"{interval}초 후에 다음 작업을 시작합니다.")
        await asyncio.sleep(interval)

async def schedule_daily_task(task: callable):
    """매일 00시에 작업을 실행하는 스케줄러."""
    while True:
        now = datetime.now(KST)
        next_run_time = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        wait_time = (next_run_time - now).total_seconds()

        logging.info(f"다음 작업 실행 예정 시간: {next_run_time}")
        await asyncio.sleep(wait_time)  # 다음 00시까지 대기
        
        # 매일 00시에 작업 실행
        await task()
        logging.info("작업 실행 완료.")
