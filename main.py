import os
import requests
import time
import urllib3
from dotenv import load_dotenv
from datetime import datetime
from app.db import save_alerts_to_db
from app.config import BASE_URL, SERVICE_KEY

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
load_dotenv()

ENDPOINT = "/V2/api/DSSP-IF-00247"


def fetch_disaster_data():

    today = datetime.now().strftime("%Y%m%d")

    params = {
        "serviceKey": SERVICE_KEY,
        "numOfRows": "10000",
        "pageNo": "1",
        "crtDt": today,
    }

    response = requests.get(BASE_URL + ENDPOINT, params=params, verify=False)
    if response.status_code == 200:
        data = response.json().get("body", [])
        print(f"Fetched {len(data)} disaster alerts.")
        return data
    else:
        print(f"Error: {response.status_code}")
        return None


if __name__ == "__main__":
    while True:
        alerts = fetch_disaster_data()
        if alerts:
            save_alerts_to_db(alerts)
        time.sleep(90)  # 90초마다 API 호출
