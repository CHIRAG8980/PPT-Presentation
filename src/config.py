from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import Optional

BASE_DIR = Path(__file__).resolve().parent.parent

class Config(BaseSettings):
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    
    # Generation Settings
    MAX_CONCURRENCY: int = 5
    CHUNK_SIZE: int = 3000
    CHUNK_OVERLAP: int = 300
    
    # Paths
    INPUT_DIR: Path = BASE_DIR / "inputs"
    OUTPUT_DIR: Path = BASE_DIR / "outputs"
    
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

config = Config()

# Ensure directories exist
config.INPUT_DIR.mkdir(parents=True, exist_ok=True)
config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
