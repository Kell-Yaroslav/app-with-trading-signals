"""Notification Service: RabbitMQ -> WebSocket.

Запуск:
    uvicorn notification_service.main:app --port 8001
Клиент подключается: ws://localhost:8001/ws?token=<JWT из /api/auth/login>
"""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, WebSocket, WebSocketDisconnect
from jose import JWTError, jwt

from notification_service import config
from notification_service.consumer import log, run_consumer
from notification_service.manager import Client, ConnectionManager

manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(run_consumer(manager))   # фоновый consumer
    yield
    task.cancel()


app = FastAPI(title="Notification Service", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "healthy", "connected_clients": len(manager.clients)}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str = Query(...)):
    await websocket.accept()

    # Тот же JWT, что выдаёт API Service
    try:
        payload = jwt.decode(token, config.JWT_SECRET_KEY,
                             algorithms=[config.JWT_ALGORITHM])
        client = Client(websocket, payload["user_id"], payload["sub"],
                        payload.get("role", "trader"))
    except (JWTError, KeyError):
        log("отклонено подключение: неверный токен")
        await websocket.close(code=1008)
        return

    manager.add(client)
    log(f"клиент подключился: {client.username} (role={client.role}), "
        f"всего подключено: {len(manager.clients)}")
    await websocket.send_json({
        "type": "system",
        "title": "Подключено",
        "message": f"Вы подключены как {client.username}",
    })

    try:
        while True:
            await websocket.receive_text()    # держим соединение открытым
    except WebSocketDisconnect:
        pass
    finally:
        manager.remove(client)
        log(f"клиент отключился: {client.username}, "
            f"всего подключено: {len(manager.clients)}")
