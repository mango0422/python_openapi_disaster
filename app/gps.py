# app/gps.py
from fastapi import FastAPI, Request
from app.database import save_location
from app.cache import cache_location
from app.utils import get_kst_time, validate_gps_data
import logging

app = FastAPI()

# GPS 데이터 수신 엔드포인트
@app.post("/gps")
async def receive_gps(request: Request):
    data = await request.json()

    # 데이터 검증
    valid, error = validate_gps_data(data)
    if not valid:
        logging.error(f"Invalid data received: {error}")
        return {"error": error}, 400

    latitude = data['latitude']
    longitude = data['longitude']
    user_id = data.get('user_id', 1)  # 기본값 user_id = 1
    device_id = data.get('device_id')  # 필수 필드로 변경하여 `None`일 경우 오류 처리

    if device_id is None:
        logging.error(f"Device ID missing for user_id {user_id}")
        return {"error": "Device ID is required"}, 400

    # 위치 데이터 저장 및 캐싱
    await save_location(user_id, latitude, longitude)
    await cache_location(user_id, latitude, longitude)

    # KST 시간 계산
    kst_time = get_kst_time()

    # 로그 기록
    logging.info(f"Device ID: {device_id}, Latitude: {latitude}, Longitude: {longitude}, KST: {kst_time}")

    return {"status": "success", "received_at_kst": kst_time}, 200
