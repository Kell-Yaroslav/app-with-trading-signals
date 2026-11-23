"""Реестр WebSocket-подключений и рассылка уведомлений."""
from dataclasses import dataclass

from fastapi import WebSocket


@dataclass
class Client:
    ws: WebSocket
    user_id: int
    username: str
    role: str


class ConnectionManager:
    def __init__(self) -> None:
        self.clients: list[Client] = []

    def add(self, client: Client) -> None:
        self.clients.append(client)

    def remove(self, client: Client) -> None:
        if client in self.clients:
            self.clients.remove(client)

    async def dispatch(self, target_user_id: int | None, notification: dict) -> list[str]:
        """Шлёт уведомление адресату, всем (target_user_id=None) и админам.

        Возвращает имена пользователей, которым доставлено.
        """
        delivered: list[str] = []
        for c in list(self.clients):
            if target_user_id is None or c.user_id == target_user_id or c.role == "admin":
                try:
                    await c.ws.send_json(notification)
                    delivered.append(c.username)
                except Exception:       # сокет умер — убираем из реестра
                    self.remove(c)
        return delivered
