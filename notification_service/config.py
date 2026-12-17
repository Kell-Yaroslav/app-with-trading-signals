"""Настройки Notification Service."""
import os
from dotenv import load_dotenv

load_dotenv(override=False)

# В Docker эти значения будут перезаписаны на amqp://guest:guest@rabbitmq:5672/
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "super_secret_local_key")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

# Названия обменника и очереди (константы, менять не нужно)
EXCHANGE = "crypto.events"
QUEUE = "notifications"