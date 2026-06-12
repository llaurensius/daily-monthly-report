from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

class Settings(BaseSettings):
    PRTG_HOST: str
    PRTG_USERNAME: str
    PRTG_PASSWORD: str
    PRTG_PASSHASH: str
    PRTG_VERIFY_SSL: bool = False
    
    APP_PORT: int = 8000
    DEBUG: bool = True
    
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    DOWNLOADS_DIR: Path = BASE_DIR / "downloads"
    SCREENSHOTS_DIR: Path = BASE_DIR / "screenshots"
    
    # Retention period for cleanup background task
    FILE_RETENTION_MINUTES: int = 60

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
