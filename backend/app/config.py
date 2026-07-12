from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Postgres - stores user accounts
    database_url: str = "postgresql+psycopg://taskuser:taskpass@postgres:5432/taskdb"

    # MongoDB - stores tasks
    mongo_url: str = "mongodb://mongodb:27017"
    mongo_db_name: str = "taskdb"

    # JWT service - issues and verifies tokens
    jwt_service_url: str = "http://jwt-service:9000"

    class Config:
        env_file = ".env"


settings = Settings()