from pathlib import Path
from dotenv import load_dotenv
import os

_ENV_PATH = Path(__file__).resolve().parent / '.env'
load_dotenv(_ENV_PATH)

DATABASE_URL = os.getenv('DATABASE_URL', '')
CREDENTIALS_JSON = os.getenv('CREDENTIALS_JSON', '')
