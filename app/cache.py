import redis.asyncio as redis
import json
import pytz
from datetime import datetime, timedelta
import logging
import os
from redis.exceptions import ConnectionError

KST = pytz.timezone("Asia/Seoul")

# 로컬 캐시 저장 경로 설정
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
        raise e


async def cache_data(key: str, value: dict, expiration: int = 3600):
    """Redis에 데이터를 캐싱."""
    try:
        redis_conn = await get_redis_connection()
        await redis_conn.set(key, json.dumps(value), ex=expiration)
        logging.info(f"캐시에 데이터 저장: {key}")
    except Exception as e:
        logging.error(f"Redis에 데이터 저장 중 오류 발생: {e}")
        # Redis 실패 시 로컬 캐시로 저장
        save_to_local_cache(key, value)


async def get_cached_data(key: str):
    """Redis에서 데이터를 조회."""
    try:
        redis_conn = await get_redis_connection()
        data = await redis_conn.get(key)
        if data:
            logging.info(f"캐시에서 데이터 조회: {key}")
            return json.loads(data)
        else:
            logging.info(f"캐시에 데이터가 없음: {key}")
            return None
    except Exception as e:
        logging.error(f"Redis에서 데이터 조회 중 오류 발생: {e}")
        # Redis 조회 실패 시 로컬 캐시에서 조회
        return get_from_local_cache(key)


LOCAL_CACHE_PATH = "local_cache.json"

def default_serializer(obj):
    """datetime 객체를 JSON 직렬화 가능하도록 변환"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")

def save_to_local_cache(key: str, value: dict):
    """로컬 파일에 캐시 데이터를 저장."""
    try:
        # 파일이 없으면 새로 생성
        if not os.path.exists(LOCAL_CACHE_PATH):
            with open(LOCAL_CACHE_PATH, "w") as f:
                json.dump({}, f)

        # 파일이 존재하면 기존 내용을 불러오기
        with open(LOCAL_CACHE_PATH, "r") as f:
            try:
                local_cache = json.load(f)
            except json.JSONDecodeError:
                logging.error("로컬 캐시 파일이 손상되었습니다. 새로 생성합니다.")
                local_cache = {}  # 캐시 파일이 손상되면 빈 딕셔너리로 재생성

        # 새로운 데이터 추가
        local_cache[key] = value

        # 캐시 파일 저장 (datetime 직렬화 처리 포함)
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