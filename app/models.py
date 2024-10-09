# app/models.py
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, String, Float, DateTime

Base = declarative_base()

class DisasterAlert(Base):
    __tablename__ = 'disaster_alerts'

    SN = Column(String, primary_key=True)
    MSG_CN = Column(String)
    RCPTN_RGN_NM = Column(String)
    CRT_DT = Column(DateTime)
    EMRG_STEP_NM = Column(String)
    DST_SE_NM = Column(String)

class GpsLocation(Base):
    __tablename__ = 'gps_locations'

    id = Column(String, primary_key=True)
    user_id = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    address = Column(String)
    timestamp = Column(DateTime)
