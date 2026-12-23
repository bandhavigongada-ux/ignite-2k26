from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    app_name: str = "PolicyPulse AI"
    database_url: str = f"sqlite:///{(BASE_DIR / 'storage' / 'policypulse.db').as_posix()}"
    upload_dir: str = str(BASE_DIR / "storage" / "uploads")
    report_dir: str = str(BASE_DIR / "storage" / "reports")
    max_upload_mb: int = 25
    ollama_enabled: bool = False
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen3:4b"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    model_config = SettingsConfigDict(env_file=str(BASE_DIR.parent / ".env"), extra="ignore")

settings = Settings()
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.report_dir).mkdir(parents=True, exist_ok=True)
