"""Превращает событие из брокера в готовое уведомление для пользователя."""
from typing import Any


def format_notification(event: dict[str, Any]) -> dict[str, Any]:
    t = event.get("type", "unknown")
    p = event.get("payload", {})
    who = event.get("username") or "—"

    if t == "position.opened":
        title = "Позиция открыта"
        text = f"{p['symbol']}: вход по цене {p['entry_price']} (позиция #{p['position_id']})"
    elif t == "position.closed":
        sign = "+" if p["profit_percent"] >= 0 else ""
        title = "Позиция закрыта"
        text = (f"{p['symbol']}: выход по {p['exit_price']} ({p['exit_type']}), "
                f"результат {sign}{p['profit_percent']:.2f}%")
    elif t == "coin.subscribed":
        title = "Новая подписка"
        text = f"Вы отслеживаете {p['symbol']} ({p['coin_name']})"
    elif t == "coin.created":
        title = "Добавлена монета"
        text = f"Доступна новая монета {p['symbol']} на бирже {p['exchange']}"
    elif t == "settings.updated":
        changes = ", ".join(f"{k}={v}" for k, v in p.get("changes", {}).items())
        title = "Настройки изменены"
        text = f"Обновлено: {changes}"
    elif t == "user.registered":
        title = "Новый пользователь"
        text = f"Зарегистрирован {who} ({p.get('email')})"
    else:
        title = "Событие"
        text = t

    return {
        "id": event.get("event_id"),
        "type": t,
        "title": title,
        "message": text,
        "username": who,
        "timestamp": event.get("timestamp"),
    }
