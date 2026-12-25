---
title: "Composition Root і bootstrap.py на Python"
description: "Composition Root на Python: де збирати залежності, bootstrap.py і заміна адаптерів для тестів."
---

# Composition Root і bootstrap.py на Python

У великому проєкті поліморфізм — це вже не «`describe()` у трьох підкласах», а спосіб **підмінити цілу частину системи**. Таких рівнів чотири:

| Рівень | Механізм | Приклад |
|---|---|---|
| **Класи** | наслідування, перевизначення методів | `TaxiDelivery.fare()` |
| **Структурний** | `Protocol` — форма без наслідування, перевіряє mypy/pyright у CI | `Notifier` з методом `send` |
| **Функціональний** | `Callable`, `partial`, замикання | тариф як функція, `send_mail` як параметр |
| **Архітектурний** | порти й адаптери + збирання в одному місці | `SqlRepository` у продакшені, `FakeRepository` у тестах |

Останній рівень потребує місця, де деталі **з'єднуються**: **Composition Root**. У Cosmic Python це модуль `bootstrap.py`: його викликає точка входу (FastAPI, CLI, воркер Celery), він за налаштуваннями створює адаптери й «вшиває» їх у обробники через `partial`. Бізнес-код про це нічого не знає.

```python
from functools import partial
from typing import Protocol, runtime_checkable


@runtime_checkable
class Notifier(Protocol):                         # порт
    def send(self, recipient: str, message: str) -> bool: ...


class TelegramNotifier:                           # адаптер для продакшену
    def send(self, recipient, message):
        print(f"[telegram → {recipient}] {message}")
        return True


class FakeNotifier:                               # адаптер для тестів
    def __init__(self):
        self.sent = []

    def send(self, recipient, message):
        self.sent.append((recipient, message))
        return True


def driver_assigned(order_ref, driver, customer, notifier: Notifier):  # обробник
    notifier.send(customer, f"{order_ref}: вас везе {driver}")


def bootstrap(env="prod", notifier=None):         # Composition Root
    notifier = notifier or (TelegramNotifier() if env == "prod" else FakeNotifier())
    assert isinstance(notifier, Notifier)         # @runtime_checkable: перевірка форми
    return {"driver_assigned": partial(driver_assigned, notifier=notifier)}


handlers = bootstrap("prod")
handlers["driver_assigned"]("A-1", "Тарас", "Олена")

fake = FakeNotifier()
handlers = bootstrap("test", notifier=fake)       # той самий код, інший адаптер
handlers["driver_assigned"]("A-2", "Марія", "Ігор")
print(fake.sent)
```

```text
[telegram → Олена] A-1: вас везе Тарас
[('Ігор', 'A-2: вас везе Марія')]
```

`isinstance(x, Notifier)` з `@runtime_checkable` перевіряє лише **наявність** методів, а не їхні сигнатури — повну перевірку робить mypy. У FastAPI роль composition root грає `Depends(...)` з `app.dependency_overrides` у тестах, у Django — налаштування в `settings.py`.

<!-- links -->

## Далі за темою

- **У цій книзі:** [Чиста архітектура на Python: шари, порти, адаптери](../foundations/clean_architecture.md) · [Одинак (Singleton) на Python: п'ять способів](../creational/singleton.md)
- **Python Fundamentals:** [Патерн: впровадження залежності і тестовий двійник — SmsGateway](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_dependency_injection/)
- **News Hub (FastAPI):** [Залежності: Depends](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/)
- **Документація Python:** [`unittest.mock`](https://docs.python.org/3/library/unittest.mock.html)
- **Додатково:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
