from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    API_KEY: str = "secretkey123"
    DATABASE_URL: str = "sqlite:///./org_directory.db"

    class Config:
        env_file = ".env"


settings = Settings()
