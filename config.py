import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent


load_dotenv(BASE_DIR / '.env')

class DevelopmentConfig:
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "BsEKbAl0lShskv1CN1P9M1oAksDkE0NSqBCZr8G2Wg9"
    )
    
    DEBUG = True
    
    # cd ./data/database.db3
    DATABASE = BASE_DIR / "data" / "smartdesk.db"
    
class TestingConfig:
    TESTING = True
    
    SECRET_KEY = "chiave-test"
    
    DATABASE = ":memory:" # indica un database SQLite in memoria
    
class ProductionConfig:
    SECRET_KEY = os.getenv("SECRET_KEY")
    
    DEBUG = False
    
    DATABASE = os.getenv(
        "DATABASE_PATH",
        str(BASE_DIR / "data" / "smartdesk.db")
    )