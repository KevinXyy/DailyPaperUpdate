from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://user:password@localhost/paper_collection"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_cors_origins: str = "http://localhost:3000"
    scheduler_enabled: bool = True
    scheduler_timezone: str = "UTC"
    log_level: str = "INFO"
    arxiv_api_base_url: str = "http://export.arxiv.org/api/query"

    class Config:
        env_file = ".env"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.api_cors_origins.split(",")]


settings = Settings()
