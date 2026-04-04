from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Finance Backend"
    app_version: str = "1.0.0"
    database_url: str = "sqlite:///./finance.db"
    bootstrap_admin_username: str = "admin"
    bootstrap_admin_password: str = "admin123"
    seed_sample_data: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
