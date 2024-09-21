import logging
from app.db import get_db_connection

def create_table():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS disaster_alerts (
                id SERIAL PRIMARY KEY,
                sn VARCHAR(50) UNIQUE,
                message TEXT,
                region TEXT,
                created_at TIMESTAMP,
                emergency_level VARCHAR(50),
                alert_type VARCHAR(50)
            )
        """)
        conn.commit()
        logging.info("Table 'disaster_alerts' ensured to exist.")
    except Exception as e:
        logging.error(f"Error creating table: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()
