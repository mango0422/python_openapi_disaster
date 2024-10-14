# app/cache.py
from datetime import datetime
import redis.asyncio as redis
import json
import logging
from redis.exceptions import ConnectionError

from app.config import REDIS_HOST, REDIS_PORT, REDIS_DB

redis_conn = None  # 전역 redis 연결 객체


async def get_redis_connection():
    """비동기 Redis 연결을 생성하고, 이미 연결이 있으면 재사용."""
    global redis_conn
    if redis_conn is None:
        try:
            redis_conn = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB)
            await redis_conn.ping()  # 연결 테스트
            logging.info("Redis 연결 성공")
        except ConnectionError as e:
            logging.error(f"Redis 연결 실패: {e}")
            redis_conn = None  # 연결 실패 시 None으로 설정
    return redis_conn


async def cache_data(key: str, value: dict, expiration: int = 3600):
    """Redis에 데이터를 캐싱."""
    redis_conn = await get_redis_connection()
    if redis_conn:
        try:
            await redis_conn.set(key, json.dumps(value), ex=expiration)
            logging.info(f"Redis 캐시에 데이터 저장: {key}")
        except Exception as e:
            logging.error(f"Redis에 데이터 저장 중 오류 발생: {e}")
    else:
        logging.warning("Redis 연결 실패")


async def get_cached_data(key: str):
    """Redis에서 데이터를 조회."""
    redis_conn = await get_redis_connection()
    if redis_conn:
        try:
            data = await redis_conn.get(key)
            if data:
                logging.info(f"Redis 캐시에서 데이터 조회: {key}")
                return json.loads(data)
            else:
                logging.info(f"Redis 캐시에 데이터 없음: {key}")
                return None
        except Exception as e:
            logging.error(f"Redis에서 데이터 조회 중 오류 발생: {e}")
            return None
    else:
        logging.warning("Redis 연결 실패")
        return None


async def cache_location(
    user_id: str, latitude: float, longitude: float, expiration: int = 3600
):
    """GPS 데이터를 Redis에 캐싱."""
    redis_conn = await get_redis_connection()
    if redis_conn:
        try:
            location_data = {
                "user_id": user_id,
                "latitude": latitude,
                "longitude": longitude,
                "timestamp": datetime.now(datetime.timezone.utc).strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),  # UTC 타임스탬프
            }
            await redis_conn.set(
                f"user:{user_id}:location", json.dumps(location_data), ex=expiration
            )
            logging.info(f"위치 데이터 캐시 저장 완료: user_id={user_id}")
        except Exception as e:
            logging.error(f"위치 데이터를 Redis에 캐시하는 중 오류 발생: {e}")
    else:
        logging.warning("Redis 연결 실패로 위치 데이터를 캐싱할 수 없습니다.")
