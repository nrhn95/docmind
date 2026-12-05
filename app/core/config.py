from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    secret_key: str = "dev-only-change-me"
    algorithm: str = "HS256"
    access_token_minutes: int = 60
    database_url: str = "postgresql+asyncpg://docmind:docmind@localhost:5432/docmind"
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()