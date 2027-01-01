import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
    # Sites allowed to call the API. A full page address is reduced to its origin.
    FRONTEND_ORIGIN = ["/".join(u.strip().split("/")[:3]) for u in
                       os.getenv("FRONTEND_ORIGIN", "http://localhost:5173").split(",") if u.strip()]
    # The /api/projects REST API lists every project, so it is off on a public host
    ENABLE_PROJECT_API = os.getenv("ENABLE_PROJECT_API", "0" if os.getenv("RENDER") else "1") == "1"
    DAILY_ANALYSIS_LIMIT = int(os.getenv("DAILY_ANALYSIS_LIMIT", "200"))
    AI_MODE = os.getenv("AI_MODE", "module")
    AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "")
    AI_TIMEOUT = int(os.getenv("AI_TIMEOUT", "60"))
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_UPLOAD_MB", "2")) * 1024 * 1024
