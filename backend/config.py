from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "ModelPilot"
    app_env: str = "development"
    database_url: str = "sqlite:///./data/modelpilot.db"
    groq_api_key: str = ""
    groq_api_url: str = "https://api.groq.com/openai/v1/chat/completions"
    groq_timeout_seconds: float = 20.0
    model_mock_mode: bool = True


settings = Settings()
