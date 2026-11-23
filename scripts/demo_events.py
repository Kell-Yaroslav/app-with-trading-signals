"""Сценарий для демонстрации: ivan совершает действия через REST API,
а клиенты (ivan, admin) получают уведомления.

Запуск (когда уже работают API, Notification Service и клиенты):
    python -m scripts.demo_events
"""
import json
import time
import urllib.parse
import urllib.request

API = "http://localhost:8000"


def call(method, path, token=None, json_body=None, form=None):
    data, headers = None, {}
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
    elif json_body is not None:
        data = json.dumps(json_body).encode()
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=10) as r:
        body = r.read()
        return json.loads(body) if body else None


def step(text):
    print(f"\n[DEMO] {text}", flush=True)
    time.sleep(1.5)


def main():
    step("ivan логинится")
    ivan = call("POST", "/api/auth/login", form={"username": "ivan", "password": "1234"})["access_token"]

    step("ivan меняет настройки (settings.updated)")
    call("PUT", "/api/settings/me", ivan, {"ema_period": 30, "target_pct": 4.0})

    step("ivan открывает позицию по первой подписке (position.opened)")
    uc = call("GET", "/api/user-coins/me", ivan)[0]
    pos = call("POST", "/api/positions/me", ivan,
               {"usercoin_id": uc["id"], "entry_price": 61000})

    step("ivan закрывает позицию по TARGET (position.closed)")
    call("POST", f"/api/positions/{pos['id']}/close", ivan,
         {"exit_price": 63500, "exit_type": "TARGET"})

    step("admin добавляет монету (coin.created — всем)")
    admin = call("POST", "/api/auth/login", form={"username": "admin", "password": "1234"})["access_token"]
    call("POST", "/api/coins", admin,
         {"symbol": f"XRP{int(time.time()) % 10000}USDT", "name": "Ripple", "exchange": "bybit"})

    print("\n[DEMO] готово", flush=True)


if __name__ == "__main__":
    main()
