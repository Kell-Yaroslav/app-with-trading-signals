"""Публикация событий в RabbitMQ (API Service = producer).

Топология:
    exchange  crypto.events   (topic, durable)
    queue     notifications   (durable), binding key "#"
routing key = тип события, например "position.closed".

Очередь объявляется и здесь, и в Notification Service: так события не теряются,
даже если сервис уведомлений ещё не запущен — они дождутся его в очереди.
"""
import json
import uuid
from datetime import datetime, timezone
from typing import Any

import pika

from api_service.config import settings

EXCHANGE = "crypto.events"
QUEUE = "notifications"


def publish_event(event_type: str, user_id: int | None, username: str | None,
                  payload: dict[str, Any] | None = None) -> None:
    """Публикует событие. Ошибка брокера НЕ ломает основной запрос API."""
    event = {
        "event_id": str(uuid.uuid4()),
        "type": event_type,
        "user_id": user_id,          # кому адресовано; None = всем
        "username": username,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": payload or {},
    }
    body = json.dumps(event, ensure_ascii=False, default=str)

    connection = None
    try:
        connection = pika.BlockingConnection(pika.URLParameters(settings.RABBITMQ_URL))
        channel = connection.channel()
        channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
        channel.queue_declare(queue=QUEUE, durable=True)
        channel.queue_bind(queue=QUEUE, exchange=EXCHANGE, routing_key="#")
        channel.basic_publish(
            exchange=EXCHANGE,
            routing_key=event_type,
            body=body.encode("utf-8"),
            properties=pika.BasicProperties(
                content_type="application/json",
                delivery_mode=pika.DeliveryMode.Persistent,
            ),
        )
        print(f"[API] -> RabbitMQ: опубликовано '{event_type}' "
              f"(user={username}, event_id={event['event_id'][:8]})", flush=True)
    except Exception as e:  # брокер недоступен — API продолжает работать
        print(f"[API] !! не удалось опубликовать '{event_type}': {e}", flush=True)
    finally:
        if connection is not None and connection.is_open:
            connection.close()
