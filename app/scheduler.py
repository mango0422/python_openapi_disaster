import asyncio

async def schedule_task(interval: int, task: callable):
    """주기적으로 작업을 실행하는 스케줄러."""
    while True:
        await task()
        await asyncio.sleep(interval)
