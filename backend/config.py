from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    supabase_url: str
    supabase_anon_key: str
    supabase_service_role_key: str
    database_url: str
    secret_key: str
    allowed_origins: list[str] = ["http://localhost:3000"]
    # Fernet key — generate with: from cryptography.fernet import Fernet; Fernet.generate_key()
    encryption_key: str = ""
    # Resend API key — leave empty to skip email in dev
    resend_api_key: str = ""
    redis_url: str = "redis://localhost:6379/0"
    anthropic_api_key: str = ""

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
