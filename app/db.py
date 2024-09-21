import psycopg2
import logging
from psycopg2.extras import execute_values
from app.config import DBHOST, DBUSER, DBPASSWORD, DBNAME, DBPORT


def get_db_connection():
    print(DBHOST, DBUSER, DBPASSWORD, DBNAME, DBPORT)
    try:
        conn = psycopg2.connect(
            host=DBHOST, user=DBUSER, password=DBPASSWORD, dbname=DBNAME, port=DBPORT
        )
        return conn
    except psycopg2.DatabaseError as e:
        logging.error(f"Database connection error: {e}")
        raise


def save_alerts_to_db(alerts):
    if not alerts:
        logging.info("No new alerts to save.")
        return
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        records = [
            (
                alert.get("SN"),
                alert.get("MSG_CN"),
                alert.get("RCPTN_RGN_NM"),
                alert.get("CRT_DT"),
                alert.get("EMRG_STEP_NM"),
                alert.get("DST_SE_NM"),
            )
            for alert in alerts
        ]
        insert_query = """
            INSERT INTO disaster_alerts (sn, message, region, created_at, emergency_level, alert_type)
            VALUES %s
            ON CONFLICT (sn) DO NOTHING
        """
        execute_values(cursor, insert_query, records)
        conn.commit()
        logging.info(f"Inserted {cursor.rowcount} new alerts into the database.")
    except psycopg2.Error as e:
        logging.error(f"Error saving alerts to database: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()
