import os
import pymysql

def get_connection():
    try:
        connection = pymysql.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            user=os.environ.get("DB_USER", "root"),
            password=os.environ.get("DB_PASSWORD", "12345"),
            database=os.environ.get("DB_NAME", "jewellery_shop"),
            port=int(os.environ.get("DB_PORT", 3306)),
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection

    except Exception as e:
        print("Database Connection Error:", e)
        return None


# Test Connection
if __name__ == "__main__":
    conn = get_connection()

    if conn:
        print("✅ Database Connected Successfully")

        cursor = conn.cursor()
        cursor.execute("SELECT DATABASE() AS db")
        print(cursor.fetchone())

        conn.close()
    else:
        print("❌ Connection Failed")