from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    adaption_api_key: SecretStr = Field(min_length=1)

    adaption_model: str = Field(min_length=1)

    brand_interpretation_model: str = Field(
        default="deepseek-v4.1-flash-1017",
        min_length=1,
    )

    creator_negotiation_model: str = Field(
        default="gemma-4-31b-it",
        min_length=1,
    )

    adaption_timeout: float = Field(default=60, gt=0)

    adaption_max_retries: int = Field(default=2, ge=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()