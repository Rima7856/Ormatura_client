from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    TESTING: bool = False
    DEBUG: bool = False
    ID_TG_BOT: str = None
    SECRET_KEY_FOR_REGISTRATION: str = None
    IF_TESTING_SERVER: bool = True
    bot_proxy: str | None = None
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8"
    )


settings = Settings()
