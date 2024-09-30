import aiohttp
import logging
from app.config import BASE_URL, SERVICE_KEY
from datetime import datetime

ENDPOINT = "/V2/api/DSSP-IF-00247"

async def fetch_disaster_data() -> list:
    """행정안전부 API로부터 데이터를 비동기적으로 수집."""
    today = datetime.now().strftime("%Y%m%d")
    params = {
        "serviceKey": SERVICE_KEY,
        "numOfRows": "10000",
        "pageNo": "1",
        "crtDt": today,
    }

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(BASE_URL + ENDPOINT, params=params, ssl=False, timeout=10) as response:
                response.raise_for_status()
                data = await response.json()
                body = data.get("body", [])
                logging.info(f"API 요청 성공: {len(body)}개의 데이터를 수신했습니다.")
                return body
        except aiohttp.ClientError as e:
            logging.error(f"API 요청 실패: {e}")
            return []
