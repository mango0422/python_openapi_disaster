# app/validator.py
from pydantic import BaseModel, ValidationError
import logging

class DisasterAlertValidator(BaseModel):
    SN: str
    MSG_CN: str
    RCPTN_RGN_NM: str
    CRT_DT: str
    EMRG_STEP_NM: str
    DST_SE_NM: str

def validate_data(data: dict):
    try:
        validated_data = DisasterAlertValidator(**data)
        return validated_data.dict()
    except ValidationError as e:
        logging.error(f"Data validation failed: {e}")
        return None
