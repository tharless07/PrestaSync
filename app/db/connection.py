import psycopg2
from app.core.config import DB_CONFIG

def conectar_db():
    return psycopg2.connect(**DB_CONFIG)