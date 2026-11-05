import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "CyberInvestigator AI - Analysis Engine"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://localhost:3000",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "*"
    ]
    MAX_LOG_ENTRIES: int = 5000

settings = Settings()
