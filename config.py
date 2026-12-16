
import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "StartupSetu AI"
APP_DESCRIPTION = (
    "AI-Enabled Startup and Incubator "
    "Facilitation Platform"
)

DATABASE_URL = os.getenv("DATABASE_URL")