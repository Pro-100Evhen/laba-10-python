import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

try:
    connection = psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
    )

    cursor = connection.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()

    print("Підключення успішне")
    print("PostgreSQL version:", version[0])

    cursor.close()
    connection.close()

except Exception as error:
    print("Помилка підключення до БД:")
    print(error)