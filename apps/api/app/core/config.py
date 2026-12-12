from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Scientific Fitness API"
    app_env: str = "development"
    cors_origins: str = "*"

    # Defaults to local SQLite for zero-config dev; switch to postgresql+psycopg:// in prod
    database_url: str = "sqlite:///./scientific_fitness.db"

    # OpenAI-compatible LLM & Embedding settings (DeepSeek, Qwen, OpenAI, Gemini, etc.)
    llm_api_key: str = ""
    llm_base_url: str = "https://api.deepseek.com/v1"
    llm_model: str = "deepseek-chat"
    embedding_model: str = ""
    embedding_dim: int = 1536

    # Optional WeChat Mini-Program AppID & Secret for production jscode2session
    wechat_appid: str = ""
    wechat_secret: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
