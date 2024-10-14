# app/database.py
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.config import (
    POSTGRES_HOST,
    POSTGRES_USER,
    POSTGRES_PASSWORD,
    POSTGRES_DB,
    POSTGRES_PORT,
)
from app.models import DisasterAlert, Base, GpsLocation
from app.cache import cache_data, get_cached_data
from sqlalchemy import select
import logging

DATABASE_URL = f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

engine = create_async_engine(DATABASE_URL, echo=True)
async_session = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


async def create_tables():
    """DB 테이블이 없으면 생성."""
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            logging.info("데이터베이스 테이블이 생성되었습니다.")
    except Exception as e:
        logging.error(f"데이터베이스 테이블 생성 중 오류 발생: {e}")


async def insert_data(data: dict):
    """데이터를 비동기로 삽입."""
    async with async_session() as session:
        try:
            data["SN"] = str(data["SN"])
            data["CRT_DT"] = datetime.strptime(data["CRT_DT"], "%Y/%m/%d %H:%M:%S")

            valid_data = {
                key: data[key]
                for key in [
                    "SN",
                    "MSG_CN",
                    "RCPTN_RGN_NM",
                    "CRT_DT",
                    "EMRG_STEP_NM",
                    "DST_SE_NM",
                ]
            }
            alert = DisasterAlert(**valid_data)
            session.add(alert)
            await session.commit()
            logging.info(f"데이터 삽입 완료: SN={data['SN']}")
        except Exception as e:
            logging.error(f"데이터 삽입 중 오류 발생: {e}")
            logging.debug(f"삽입 실패 데이터: {data}")


async def check_new_data(sn: str) -> bool:
    """데이터베이스에 새로운 데이터가 있는지 확인."""
    cached_data = await get_cached_data(sn)
    if cached_data:
        logging.info(f"캐시에서 데이터 존재 확인: SN={sn}")
        return True

    async with async_session() as session:
        try:
            result = await session.execute(
                select(DisasterAlert).where(DisasterAlert.SN == str(sn))
            )
            alert = result.scalars().first()
            exists = alert is not None

            if exists:
                await cache_data(sn, {"exists": True})
            logging.info(f"데이터베이스에 기존 데이터 존재 여부: {exists} (SN={sn})")
            return exists
        except Exception as e:
            logging.error(f"데이터 확인 중 오류 발생: {e}")
            return False


async def save_location(user_id: str, latitude: float, longitude: float):
    """사용자의 위치 데이터를 데이터베이스에 저장."""
    async with async_session() as session:
        try:
            # 새로운 위치 데이터를 저장하는 로직
            location_data = {
                "user_id": user_id,
                "latitude": latitude,
                "longitude": longitude,
                "timestamp": datetime.utcnow(),  # 현재 시간을 UTC로 저장
            }

            # GPS 데이터를 삽입
            location = GpsLocation(**location_data)
            session.add(location)
            await session.commit()
            logging.info(
                f"위치 데이터 저장 완료: user_id={user_id}, latitude={latitude}, longitude={longitude}"
            )
        except Exception as e:
            logging.error(f"위치 데이터 저장 중 오류 발생: {e}")
