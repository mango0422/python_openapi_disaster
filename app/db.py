import psycopg2
from app.config import DBHOST, DBUSER, DBPASSWORD, DBNAME, DBPORT


def get_db_connection():
    conn = psycopg2.connect(
        host=DBHOST, user=DBUSER, password=DBPASSWORD, dbname=DBNAME, port=DBPORT
    )
    return conn


# 기존 데이터 확인 함수
def is_alert_exist(alert_sn):
    conn = get_db_connection()
    cursor = conn.cursor()

    # SN 값을 문자열로 변환해서 쿼리 전달
    cursor.execute(
        "SELECT COUNT(1) FROM disaster_alerts WHERE sn = %s", (str(alert_sn),)
    )
    result = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return result > 0  # 데이터가 존재하면 True 반환


# 새로운 데이터만 추가하는 함수
def save_alerts_to_db(alerts):
    conn = get_db_connection()
    cursor = conn.cursor()

    for alert in alerts:
        # 알림의 고유 식별자(SN)로 중복 여부 확인
        if not is_alert_exist(alert["SN"]):
            cursor.execute(
                """
                INSERT INTO disaster_alerts (sn, message, region, created_at, emergency_level, alert_type)
                VALUES (%s, %s, %s, %s, %s, %s)
            """,
                (
                    alert["SN"],
                    alert["MSG_CN"],
                    alert["RCPTN_RGN_NM"],
                    alert["CRT_DT"],
                    alert["EMRG_STEP_NM"],
                    alert["DST_SE_NM"],
                ),
            )

    conn.commit()
    cursor.close()
    conn.close()

    print("New alerts saved to the database.")
