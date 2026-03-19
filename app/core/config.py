import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "prestasync"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "1234"),
    "port": os.getenv("DB_PORT", "5432"),
}

API_KEY = os.getenv("API_KEY", "supersecreta123")

PRESTA_CONFIG = {
    "api_key": os.getenv("PRESTA_API_KEY"),
    "base_url": "https://distri-kb.com/api/products",
    "stock_url": "https://distri-kb.com/api/stock_availables"
}

print(PRESTA_CONFIG["api_key"])