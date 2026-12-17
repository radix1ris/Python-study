from dotenv import load_dotenv
import os
import psycopg

load_dotenv()
password = os.getenv("DB_PASSWORD")
def connect_psycopg():
    return psycopg.connect(
        host = "localhost",
        port = 5432,
        dbname = "inventry",
        user = "postgres",
        password = password
    )
