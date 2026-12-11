from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Intelligent Notification Service"
    app_port: int = 5000

    provider_base_url: str = "http://provider:3001"
    provider_api_key: str = "test-dev-2026"

    http_timeout_seconds: float = 10.0
    max_concurrent_tasks: int = 50
    max_ai_retries: int = 2

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
