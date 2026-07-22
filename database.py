import os
import pymysql

def get_connection():
    try:
        # Render / Production par Environment Variables se values uthayega.
        # Local run karne ke liye default me Clever Cloud ke details set hain.
        connection = pymysql.connect(
            host=os.environ.get("DB_HOST", "bejd3txpqt5xs9yheilo-mysql.services.clever-cloud.com"),
            user=os.environ.get("DB_USER", "uoouedjb6p8ujnu8"),
            password=os.environ.get("DB_PASS", "T2t53hvVUL5v4Iq4yWUT"),
            database=os.environ.get("DB_NAME", "bejd3txpqt5xs9yheilo"),
            port=int(os.environ.get("DB_PORT", 3306)),
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
        print("✅ Database Connected Successfully")
        return connection

    except Exception as e:
        print("❌ Database Connection Error:", e)
        return None

# Test Connection
if __name__ == "__main__":
    conn = get_connection()

    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT DATABASE() AS db")
        print(cursor.fetchone())
        conn.close()
    else:
        print("❌ Connection Failed")