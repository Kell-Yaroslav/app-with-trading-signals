"""Клиентское приложение: получает уведомления по WebSocket и печатает их.

Запуск:
    python -m client.notify_client ivan 1234
"""
import asyncio
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

import websockets

API_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8001/ws"


def login(username: str, password: str) -> str:
    data = urllib.parse.urlencode({"username": username, "password": password}).encode()
    req = urllib.request.Request(f"{API_URL}/api/auth/login", data=data)
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.load(resp)["access_token"]


async def listen(username: str, password: str) -> None:
    while True:
        try:
            token = login(username, password)
            print(f"[CLIENT:{username}] вход выполнен, подключаюсь к {WS_URL}...", flush=True)
            async with websockets.connect(f"{WS_URL}?token={token}") as ws:
                async for raw in ws:
                    n = json.loads(raw)
                    if n.get("type") == "system":
                        print(f"[CLIENT:{username}] * {n['message']}", flush=True)
                        continue
                    print(f"\n[CLIENT:{username}] 🔔 {n['title']}  (от: {n['username']})\n"
                          f"    {n['message']}\n"
                          f"    {n['timestamp']}  id={str(n['id'])[:8]}", flush=True)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                print(f"[CLIENT:{username}] неверный логин/пароль", flush=True)
                return
            print(f"[CLIENT:{username}] ошибка API: {e}", flush=True)
        except (OSError, websockets.ConnectionClosed) as e:
            print(f"[CLIENT:{username}] соединение потеряно ({e}), повтор через 3 с", flush=True)
        await asyncio.sleep(3)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Использование: python -m client.notify_client <username> <password>")
    try:
        asyncio.run(listen(sys.argv[1], sys.argv[2]))
    except KeyboardInterrupt:
        print("\n[CLIENT] остановлен")
