
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv(override=True)

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

def test_connection():
    try:
        with engine.connect():
            print("PostgreSQL connection successful!")
    except Exception as e:
        print("Database connection failed:", e)

if __name__ == "__main__":
    test_connection()