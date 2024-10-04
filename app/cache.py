import redis.asyncio as redis
import json
import pytz
from datetime import datetime
import logging
import os
from redis.exceptions import ConnectionError
from app.config import REDIS_HOST, REDIS_PORT, REDIS_DB

KST = pytz.timezone("Asia/Seoul")
LOCAL_CACHE_PATH = "local_cache.json"


async def get_redis_connection():
    """비동기 Redis 연결을 생성."""
    try:
        redis_conn = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB)
        await redis_conn.ping()  # 연결 테스트
        logging.info("Redis 연결 성공")
        return redis_conn
    except ConnectionError as e:
        logging.error(f"Redis 연결 실패: {e}")
        return None  # 실패 시 None을 반환하도록 수정


async def cache_data(key: str, value: dict, expiration: int = 3600):
    """Redis에 데이터를 캐싱."""
    try:
        redis_conn = await get_redis_connection()
        await redis_conn.set(key, json.dumps(value), ex=expiration)
        logging.info(f"캐시에 데이터 저장: {key}")
    except Exception as e:
        logging.error(f"Redis에 데이터 저장 중 오류 발생: {e}")
        save_to_local_cache(key, value)  # 실패 시 로컬 캐시에 저장


async def get_cached_data(key: str):
    """Redis에서 데이터를 조회."""
    try:
        redis_conn = await get_redis_connection()
        data = await redis_conn.get(key)
        if data is not None:  # None이 아닌 경우에만 처리
            logging.info(f"캐시에서 데이터 조회: {key}")
            return json.loads(data)
        else:
            logging.info(f"캐시에 데이터가 없음: {key}")
            return None
    except Exception as e:
        logging.error(f"Redis에서 데이터 조회 중 오류 발생: {e}")
        # Redis 조회 실패 시 로컬 캐시에서 조회
        return get_from_local_cache(key)

def default_serializer(obj):
    """datetime 객체를 직렬화 가능하도록 변환"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")


def save_to_local_cache(key: str, value: dict):
    """로컬 파일에 캐시 데이터를 저장."""
    try:
        if not os.path.exists(LOCAL_CACHE_PATH):
            with open(LOCAL_CACHE_PATH, "w") as f:
                json.dump({}, f)

        with open(LOCAL_CACHE_PATH, "r") as f:
            try:
                local_cache = json.load(f)
            except json.JSONDecodeError:
                logging.error("로컬 캐시 파일이 손상되었습니다. 새로 생성합니다.")
                local_cache = {}  # 손상된 경우 빈 캐시로 생성

        local_cache[key] = value

        with open(LOCAL_CACHE_PATH, "w") as f:
            json.dump(local_cache, f, default=default_serializer)

        logging.info(f"로컬 캐시에 데이터 저장: {key}")

    except Exception as e:
        logging.error(f"로컬 캐시에 데이터 저장 중 오류 발생: {e}")


def get_from_local_cache(key: str):
    """로컬 파일에서 캐시 데이터를 조회."""
    try:
        if not os.path.exists(LOCAL_CACHE_PATH):
            return None

        with open(LOCAL_CACHE_PATH, "r") as f:
            local_cache = json.load(f)
            return local_cache.get(key)

    except json.JSONDecodeError:
        logging.error("로컬 캐시 파일이 손상되었습니다. 데이터를 읽을 수 없습니다.")
        return None

    except Exception as e:
        logging.error(f"로컬 캐시에서 데이터 조회 중 오류 발생: {e}")
        return None
