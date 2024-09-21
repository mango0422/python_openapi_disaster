from datetime import datetime
import logging

import requests
import urllib3
from app.config import BASE_URL, SERVICE_KEY

ENDPOINT = "/V2/api/DSSP-IF-00247"
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def fetch_disaster_data(session):
    today = datetime.now().strftime("%Y%m%d")
    params = {
        "serviceKey": SERVICE_KEY,
        "numOfRows": "10000",
        "pageNo": "1",
        "crtDt": today,
    }
    try:
        response = session.get(
            BASE_URL + ENDPOINT, params=params, verify=False, timeout=10
        )
        response.raise_for_status()
        data = response.json().get("body", [])
        if data is None:
            logging.error("No data received from API.")
            return []

        logging.info(f"Fetched {len(data)} disaster alerts.")
        return data
    except requests.exceptions.RequestException as e:
        logging.error(f"API request error: {e}")
        return []
