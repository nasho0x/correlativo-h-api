import psycopg
from config import Config


def get_connection():
    return psycopg.connect(
        dbname=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        host=f"/cloudsql/{Config.INSTANCE_CONNECTION_NAME}"
    )
