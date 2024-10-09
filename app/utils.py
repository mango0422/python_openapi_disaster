# app/utils.py
from datetime import datetime, timedelta
import logging
import aiohttp
from app.config import NAVER_CLIENT_ID, NAVER_CLIENT_SECRET, NAVER_MAP_API_URL

# KST 시간 계산 함수
def get_kst_time():
    utc_now = datetime.utcnow()
    kst_time = utc_now + timedelta(hours=9)
    return kst_time.strftime('%Y-%m-%d %H:%M:%S')

# GPS 데이터 검증 함수
def validate_gps_data(data):
    latitude = data.get('latitude')
    longitude = data.get('longitude')

    if latitude is None or longitude is None:
        return False, "Missing latitude or longitude"
    
    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except ValueError:
        return False, "Invalid latitude or longitude format"

    return True, None

# 좌표를 주소로 변환하는 함수
async def get_address_from_coordinates(latitude, longitude):
    headers = {
        "X-NCP-APIGW-API-KEY-ID": NAVER_CLIENT_ID,
        "X-NCP-APIGW-API-KEY": NAVER_CLIENT_SECRET
    }
    params = {
        "coords": f"{longitude},{latitude}",
        "orders": "legalcode,admcode",
        "output": "json"
    }

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(NAVER_MAP_API_URL, headers=headers, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    region = data.get('results')[0].get('region', {})
                    area1 = region.get('area1', {}).get('name', '')
                    area2 = region.get('area2', {}).get('name', '')
                    area3 = region.get('area3', {}).get('name', '')
                    full_address = f"{area1} {area2} {area3}"
                    return full_address
                else:
                    logging.error(f"Failed to convert coordinates to address: {response.status}")
                    return None
        except Exception as e:
            logging.error(f"Error during address conversion: {e}")
            return None
