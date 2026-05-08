"""
app/config.py — ScriptDrop typed settings via pydantic-settings.
Single source of truth for every environment variable.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    gumroad_access_token: str = ""
    gumroad_product_id: str = ""
    gumroad_product_url: str = "https://app.gumroad.com/l/scriptdrop"

    debug: bool = False
    allowed_hosts: str = "scriptdrop.vamimi.com,localhost,127.0.0.1"

    @property
    def allowed_hosts_list(self) -> list[str]:
        return [h.strip() for h in self.allowed_hosts.split(",")]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    s = Settings()
    if not s.groq_api_key:
        raise ValueError("GROQ_API_KEY is required but not set.")
    if not s.gumroad_access_token:
        raise ValueError("GUMROAD_ACCESS_TOKEN is required but not set.")
    if not s.gumroad_product_id:
        raise ValueError("GUMROAD_PRODUCT_ID is required but not set.")
    return s
