import redis.asyncio as aioredis
import json
import pytz
from datetime import datetime, timedelta
from app.config import REDIS_HOST, REDIS_PORT, REDIS_DB
import logging

KST = pytz.timezone('Asia/Seoul')

async def get_redis_connection():
    """Redis 연결을 생성."""
    return aioredis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB)

async def cache_data(key: str, value: dict, expiration: int = 3600):
    """Redis에 데이터를 캐싱."""
    redis = await get_redis_connection()
    await redis.set(key, json.dumps(value), ex=expiration)
    logging.info(f"캐시에 데이터 저장: {key}")

async def get_cached_data(key: str):
    """Redis에서 데이터를 조회."""
    redis = await get_redis_connection()
    data = await redis.get(key)
    if data:
        logging.info(f"캐시에서 데이터 조회: {key}")
        return json.loads(data)
    return None

async def cache_data_with_kst(key: str, value: dict, days: int = 1):
    """한국 시간 기준으로 Redis에 데이터를 캐싱 (days 단위로 캐싱 기간 설정)."""
    now = datetime.now(KST)
    # 주어진 일수 만큼 캐싱 기간 설정
    expiration_time = int(timedelta(days=days).total_seconds())

    await cache_data(key, value, expiration=expiration_time)
    logging.info(f"한국 시간 기준으로 캐시 데이터 저장: {key}, 만료 시간: {expiration_time}초 후")
