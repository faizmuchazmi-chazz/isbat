from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Generator Permohonan Itsbat Nikah PA Rangkasbitung"
    APP_ENV: str = "local"
    SECRET_KEY: str = "dev-secret"
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin"
    DATABASE_URL: str = "sqlite:///./itsbat.db"
    ENCRYPTION_KEY: str = "ganti-dengan-fernet-key"

    class Config:
        env_file = ".env"


settings = Settings()
