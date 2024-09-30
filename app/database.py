from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.config import DBHOST, DBUSER, DBPASSWORD, DBNAME, DBPORT
from app.models import DisasterAlert, Base
from sqlalchemy import select
import logging

# 비동기 엔진 생성
DATABASE_URL = f"postgresql+asyncpg://{DBUSER}:{DBPASSWORD}@{DBHOST}:{DBPORT}/{DBNAME}"
engine = create_async_engine(DATABASE_URL, echo=True)

# 세션 생성
async_session = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def create_tables():
    """DB 테이블이 없으면 생성"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        logging.info("데이터베이스 테이블이 생성되었습니다.")

async def insert_data(data: dict):
    """데이터를 비동기로 삽입."""
    async with async_session() as session:
        # 'SN' 필드를 문자열로 변환
        data['SN'] = str(data['SN'])

        # 'CRT_DT'를 datetime 형식으로 변환
        try:
            data['CRT_DT'] = datetime.strptime(data['CRT_DT'], '%Y/%m/%d %H:%M:%S')
        except ValueError as e:
            logging.error(f"날짜 변환 오류: {e}, 데이터: {data['CRT_DT']}")
            return

        # DisasterAlert 모델에 없는 필드 제거
        valid_data = {key: data[key] for key in ['SN', 'MSG_CN', 'RCPTN_RGN_NM', 'CRT_DT', 'EMRG_STEP_NM', 'DST_SE_NM']}

        alert = DisasterAlert(**valid_data)
        session.add(alert)
        await session.commit()
        logging.info(f"데이터 삽입 완료: SN={data['SN']}")

async def check_new_data(sn: str) -> bool:
    """데이터베이스에 새로운 데이터가 있는지 확인."""
    async with async_session() as session:
        # 'sn'이 정수로 처리된 것 같으므로, 문자열로 비교되도록 수정
        result = await session.execute(select(DisasterAlert).where(DisasterAlert.SN == str(sn)))
        alert = result.scalars().first()
        exists = alert is not None
        logging.info(f"데이터베이스에 기존 데이터 존재 여부: {exists} (SN={sn})")
        return exists
