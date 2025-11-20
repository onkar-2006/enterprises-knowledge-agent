from functools import lru_cache
from pydantic import Field, SecretStr, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


# Define nested models for cleaner organization (Partial example)
class LLMSettings(BaseSettings):
    groq_api_key: SecretStr = Field(..., env="GROQ_API_KEY")
    model_name: str = "openai/gpt-oss-120b"


class DatabaseSettings(BaseSettings): # <-- NEW CLASS
    """Settings for the MySQL Database connection."""
    database_url: str = Field(..., env="DATABASE_URL")


class VectorDBSettings(BaseSettings):
    # Ensure these names match the environment variables you use
    url: SecretStr = Field(..., env="QDRANT_URL")
    api_key: SecretStr = Field(..., env="QDRANT_API_KEY")
    collection_name: str = Field("enterprise_knowledge", env="QDRANT_COLLECTION_NAME")


# Main settings class
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=True
    )

    app_name: str = "Enterprise Knowledge Agent"
    environment: str = Field("development", env="ENVIRONMENT")
    backend_cors_origins: List[str] = ["http://localhost:3000"]

    llm: LLMSettings = LLMSettings()
    vector_db: VectorDBSettings = VectorDBSettings()
    database: DatabaseSettings = DatabaseSettings()
    # Add other settings like tool, finance, etc.



@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()