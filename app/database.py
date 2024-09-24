from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.config import DBHOST, DBUSER, DBPASSWORD, DBNAME, DBPORT
from app.models import DisasterAlert
from sqlalchemy import select

# 비동기 엔진 생성
DATABASE_URL = f"postgresql+asyncpg://{DBUSER}:{DBPASSWORD}@{DBHOST}:{DBPORT}/{DBNAME}"
engine = create_async_engine(DATABASE_URL, echo=True)

# 세션 생성
async_session = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def insert_data(data: dict):
    """데이터를 비동기로 삽입."""
    async with async_session() as session:
        alert = DisasterAlert(**data)
        session.add(alert)
        await session.commit()

async def check_new_data(sn: str) -> bool:
    """데이터베이스에 새로운 데이터가 있는지 확인."""
    async with async_session() as session:
        result = await session.execute(select(DisasterAlert).where(DisasterAlert.sn == sn))
        alert = result.scalars().first()
        return alert is not None
