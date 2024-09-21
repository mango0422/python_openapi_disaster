import psycopg2
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT


def create_table():
    conn = psycopg2.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASSWORD, dbname=DB_NAME, port=DB_PORT
    )

    cursor = conn.cursor()

    # 테이블 생성 SQL
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS disaster_alerts (
        id SERIAL PRIMARY KEY,
        sn VARCHAR(50) UNIQUE,
        message TEXT,
        region TEXT,
        created_at TIMESTAMP,
        emergency_level VARCHAR(50),
        alert_type VARCHAR(50)
    )
    """
    )

    conn.commit()
    cursor.close()
    conn.close()


if __name__ == "__main__":
    create_table()
