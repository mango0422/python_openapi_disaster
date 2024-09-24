from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, String, DateTime

Base = declarative_base()

class DisasterAlert(Base):
    __tablename__ = 'disaster_alerts'

    SN = Column(String, primary_key=True)
    MSG_CN = Column(String)
    RCPTN_RGN_NM = Column(String)
    CRT_DT = Column(DateTime)
    EMRG_STEP_NM = Column(String)
    DST_SE_NM = Column(String)
