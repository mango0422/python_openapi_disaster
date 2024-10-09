# app/producer.py
import aiohttp
import logging
import asyncio

SPRING_BOOT_URL = "http://spring-boot-service/api/receive-data"
RETRY_LIMIT = 3
RETRY_DELAY = 5

# Spring Boot로 데이터를 전송하는 함수
async def send_data_to_spring_boot(data):
    """Spring Boot로 데이터를 전송하며 실패 시 재시도."""
    for attempt in range(RETRY_LIMIT):
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(SPRING_BOOT_URL, json=data) as response:
                    if response.status == 200:
                        logging.info(f"Successfully sent data to Spring Boot: {data}")
                        return
                    else:
                        logging.error(f"Failed to send data, status: {response.status}")
                        if attempt < RETRY_LIMIT - 1:
                            await asyncio.sleep(RETRY_DELAY)
            except aiohttp.ClientError as e:
                logging.error(f"HTTP request failed: {e}")
                if attempt < RETRY_LIMIT - 1:
                    await asyncio.sleep(RETRY_DELAY)

    logging.error(f"Failed to send data after {RETRY_LIMIT} attempts: {data}")
