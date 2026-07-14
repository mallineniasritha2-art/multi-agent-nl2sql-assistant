import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    """
    Establishes and returns a connection to the PostgreSQL database.
    """
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "ecommerce_ai"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "ASRITHAACHI@1312")
        )
        return conn
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")
        raise e