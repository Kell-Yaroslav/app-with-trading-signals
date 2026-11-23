"""Потребитель очереди RabbitMQ (Notification Service = consumer)."""
import asyncio
import json

import aio_pika

from notification_service import config
from notification_service.formatter import format_notification
from notification_service.manager import ConnectionManager


def log(msg: str) -> None:
    print(f"[NOTIFY] {msg}", flush=True)


async def run_consumer(manager: ConnectionManager) -> None:
    """Подключается к брокеру (с повторами) и обрабатывает сообщения."""
    while True:
        try:
            connection = await aio_pika.connect_robust(config.RABBITMQ_URL)
            async with connection:
                channel = await connection.channel()
                await channel.set_qos(prefetch_count=10)
                exchange = await channel.declare_exchange(
                    config.EXCHANGE, aio_pika.ExchangeType.TOPIC, durable=True
                )
                queue = await channel.declare_queue(config.QUEUE, durable=True)
                await queue.bind(exchange, routing_key="#")
                log(f"подписан на очередь '{config.QUEUE}', жду события...")

                async with queue.iterator() as it:
                    async for message in it:
                        await handle_message(message, manager)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            log(f"RabbitMQ недоступен ({e}), повтор через 3 с")
            await asyncio.sleep(3)


async def handle_message(message: aio_pika.IncomingMessage,
                         manager: ConnectionManager) -> None:
    async with message.process(requeue=False):   # ack при успехе
        try:
            event = json.loads(message.body.decode("utf-8"))
        except ValueError:
            log("<- получено битое сообщение, отброшено")
            return

        log(f"<- из очереди: '{event.get('type')}' "
            f"(user={event.get('username')}, event_id={str(event.get('event_id'))[:8]})")

        notification = format_notification(event)
        delivered = await manager.dispatch(event.get("user_id"), notification)

        if delivered:
            log(f"-> WebSocket: «{notification['title']}» доставлено: {', '.join(delivered)}")
        else:
            log("-> нет подключённых получателей, уведомление не доставлено")
