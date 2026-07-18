import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
FUB_API_KEY: str = os.getenv("FUB_API_KEY", "")
FUB_SYSTEM: str = os.getenv("FUB_SYSTEM", "")
FUB_SYSTEM_KEY: str = os.getenv("FUB_SYSTEM_KEY", "")
FUB_WEBHOOK_URL: str = os.getenv("FUB_WEBHOOK_URL", "")
APP_ENV: str = os.getenv("APP_ENV", "development")
APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
