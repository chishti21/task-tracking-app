from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # IMPORTANT: override this in production via env var. This default is
    # only here so the service doesn't crash if you forget to set it locally.
    jwt_secret_key: str = "change-this-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    class Config:
        env_file = ".env"


settings = Settings()