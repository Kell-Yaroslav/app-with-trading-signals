"""Конфигурация API Service."""
import os
from dotenv import load_dotenv

# load_dotenv() безопасно оставит: в Docker он просто не найдет .env файл
# и будет использовать переменные из docker-compose.yml или значения по умолчанию.
load_dotenv(override=False)


class Settings:
    """Настройки приложения, читаются из переменных окружения."""

    # Добавлен дефолт на случай локального запуска без .env
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg2://postgres:1234@localhost:5432/crypto_monitor"
    )
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "super_secret_local_key")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "30"))

    RABBITMQ_URL: str = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")

    # ДОБАВЛЕНО: Настройки для gRPC клиента (соответствуют docker-compose.yml)
    GRPC_SERVER_HOST: str = os.getenv("GRPC_SERVER_HOST", "localhost")
    GRPC_SERVER_PORT: int = int(os.getenv("GRPC_SERVER_PORT", "50051"))


settings = Settings()