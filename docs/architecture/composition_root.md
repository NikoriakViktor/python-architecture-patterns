---
title: "Dependency Injection на Python: Composition Root, приклад"
description: "Dependency Injection на Python без фреймворка: Composition Root у bootstrap.py, Protocol, підміна адаптера в тестах і пастка Service Locator."
---

# Dependency Injection на Python: Composition Root, приклад

У навчальному сценарії Анни о третій ночі Олена отримує повідомлення: «T-1: вас везе тест». Це Анна запустила тести перед сном. «Тест перевіряв текст повідомлення», каже вона. «А надіслав його хто?» питає Максим. «І хто вирішив, що надсилати треба саме в Telegram?»

Анна набрала `test=True` і зупинилась.

— Додам прапорець «тест». Якщо забути його в одному місці, Олена знову прокинеться. Як перевірити відправлення без можливості написати людині?

> Дай тесту чистий аркуш. Що ти хотіла б на ньому прочитати після виклику?

— Адресата й текст. Передам об’єкт, який тільки записує їх. Справжній відправник з’явиться лише під час складання робочої програми.

**Коротко.** Dependency Injection означає, що функція отримує залежності параметрами, а не створює їх сама. Composition Root – це одне місце, де справжні залежності створюють і передають, зазвичай файл `bootstrap.py`. Тести передають підставні, тому не надсилають справжніх повідомлень. Бібліотека для цього не потрібна.

**Composition Root** — одне місце в програмі, де створюють справжні залежності й передають їх коду, який ними користується. У книзі Cosmic Python це модуль `bootstrap.py`.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу.

## Наївна спроба: функція сама створює, що їй треба

```python
class TelegramNotifier:
    def send(self, recipient, message):
        print(f"[telegram → {recipient}] {message}")       # у житті тут запит у мережу
        return True


def driver_assigned(order_ref, driver, customer):
    notifier = TelegramNotifier()                           # рішення сховане всередині
    notifier.send(customer, f"{order_ref}: вас везе {driver}")


driver_assigned("T-1", "тест", "Олена")     # це «тест»
```

```text
[telegram → Олена] T-1: вас везе тест
```

Функція вирішила дві різні речі: *що* сказати клієнту і *чим* це надіслати. Тест хотів перевірити лише перше, а отримав і друге.

Перша думка — додати `if TESTING:` усередину. Тоді такий `if` з'явиться в кожній функції, що щось надсилає, і бойовий код знатиме про тести.

> 🤔 **Як думаєш:** якщо функція не створює сповіщувач сама, звідки він у неї візьметься? І скільки місць у програмі мають знати слово `Telegram`?

## Рішення: порт, адаптери й одне місце збирання

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Entry["точка входу<br>FastAPI · CLI · тест"] --> Boot["bootstrap()"]
    Boot -->|"створює"| Real["TelegramNotifier"]
    Boot -->|"або"| Fake["FakeNotifier"]
    Boot -->|"partial(..., notifier=...)"| Handler["driver_assigned"]
    Handler -->|"знає лише порт"| Port["Notifier"]

    class Entry step
    class Boot warning
    class Real,Fake decision
    class Handler,Port success
```

```python
from functools import partial
from typing import Protocol, runtime_checkable


@runtime_checkable
class Notifier(Protocol):                         # порт
    def send(self, recipient: str, message: str) -> bool: ...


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
    assert isinstance(notifier, Notifier)         # перевірка форми
    return {"driver_assigned": partial(driver_assigned, notifier=notifier)}


handlers = bootstrap("prod")
handlers["driver_assigned"]("A-1", "Тарас", "Олена")

fake = FakeNotifier()
handlers = bootstrap("test", notifier=fake)       # той самий код, інший адаптер
handlers["driver_assigned"]("T-1", "тест", "Олена")
print(fake.sent)
```

```text
[telegram → Олена] A-1: вас везе Тарас
[('Олена', 'T-1: вас везе тест')]
```

Тест тепер читає `fake.sent` і нікого не будить. Слово `Telegram` знає одне місце: `bootstrap`. Його викликає точка входу (FastAPI, CLI, воркер Celery, тест), а бізнес-код про вибір адаптера нічого не знає.

## Чотири рівні поліморфізму

У великому проєкті поліморфізм — це вже не «`describe()` у трьох підкласах», а спосіб **підмінити цілу частину системи**:

| Рівень | Механізм | Приклад |
|---|---|---|
| **Класи** | наслідування, перевизначення методів | `TaxiDelivery.fare()` |
| **Структурний** | `Protocol`: форма без наслідування, перевіряє mypy чи pyright у CI | `Notifier` з методом `send` |
| **Функціональний** | `Callable`, `partial`, замикання | тариф як функція, `send_mail` як параметр |
| **Архітектурний** | порти й адаптери + збирання в одному місці | `SqlRepository` у продакшені, `FakeRepository` у тестах |

Останній рівень і потребує Composition Root: хтось має з'єднати деталі.

## Пастка: перевірка, яка дивиться лише на назву

> 🤔 **Як думаєш:** у нового адаптера метод `send` не приймає аргументів. Чи зупинить його `assert isinstance(notifier, Notifier)` у `bootstrap`?

```python
class BrokenNotifier:
    def send(self):                               # не та сигнатура
        return True


print(isinstance(BrokenNotifier(), Notifier), isinstance(object(), Notifier))
handlers = bootstrap("prod", notifier=BrokenNotifier())
try:
    handlers["driver_assigned"]("A-2", "Тарас", "Олена")
except TypeError as error:
    print("TypeError:", error)
```

```text
True False
TypeError: BrokenNotifier.send() takes 1 positional argument but 3 were given
```

Не зупинить. `isinstance` з `@runtime_checkable` перевіряє лише **наявність** методу, а не його параметри. Об'єкт зовсім без `send` він відсіє, а помилку в сигнатурі ти побачиш аж під час виклику. Повну перевірку робить mypy або pyright до запуску, тому їх ставлять у CI.

## Пастка: Service Locator

Є спокуса зробити простіше: покласти залежності в глобальний словник і брати їх звідти, де треба.

```python
import inspect

CONTAINER = {}


def driver_assigned_locator(order_ref, driver, customer):
    CONTAINER["notifier"].send(customer, f"{order_ref}: вас везе {driver}")


print(list(inspect.signature(driver_assigned).parameters))
print(list(inspect.signature(driver_assigned_locator).parameters))
try:
    driver_assigned_locator("A-3", "Тарас", "Олена")
except KeyError as error:
    print("KeyError:", error)
```

```text
['order_ref', 'driver', 'customer', 'notifier']
['order_ref', 'driver', 'customer']
KeyError: 'notifier'
```

Перша сигнатура чесно каже, що функції потрібен `notifier`. Друга це приховує, і про забуту залежність ти дізнаєшся під час виклику, можливо, вже в клієнта. До того ж два тести, які пишуть в один глобальний словник, заважатимуть один одному.

| | Передати аргументом | Service Locator |
|---|---|---|
| Залежність видно в сигнатурі | так | ні |
| Забута залежність | помилка під час збирання | помилка під час виклику |
| Тести поруч | кожен зі своїм адаптером | ділять глобальний стан |

## У справжніх проєктах

- **FastAPI.** Роль Composition Root грає `Depends(...)`, а в тестах адаптер підміняє [`app.dependency_overrides`](https://fastapi.tiangolo.com/advanced/testing-dependencies/). Як влаштовано `Depends`, пояснює [News Hub](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/).
- **Django.** Адаптер вибирають налаштування. `EMAIL_BACKEND` — саме цей патерн: у програмі SMTP, а під час тестів Django сам ставить [сховище в пам'яті](https://docs.djangoproject.com/en/stable/topics/testing/tools/#email-services), і листи збираються в `mail.outbox`.
- **Не лише сповіщення.** Так само передають усе, що живе за межами програми: базу, платіжний сервіс, годинник, мовну модель.

## Коли це зайве

Сценарій на сто рядків з одним зовнішнім сервісом не потребує `bootstrap.py`: вистачить параметра функції зі значенням за замовчуванням. Окремий модуль збирання виправданий, коли точок входу кілька і кожна збирала б ті самі залежності по-своєму.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>bootstrap</code> повертає <code>partial</code>, а не просить точку входу передавати <code>notifier</code> у кожен виклик?</summary>

Тоді маршрут мусив би знати про сповіщувач і сам його зберігати. З `partial` він отримує готову функцію з трьома бізнес-аргументами.

</details>

<details markdown="1">
<summary>Де ще, крім <code>bootstrap</code>, можна імпортувати <code>TelegramNotifier</code>?</summary>

У тестах самого адаптера. Якщо його імпортує сценарій чи модель, межа зникла, і наступний тест знову когось розбудить.

</details>

<details markdown="1">
<summary>Нічний тариф залежить від години. Як перевірити його вдень?</summary>

Годинник — така сама залежність. Функція отримує `now` або `clock` параметром, `bootstrap` передає справжній годинник, а тест будь-яку годину.

</details>

**Зміни одну вимогу.** Клієнти з Польщі мають отримувати SMS, а не Telegram. Що зміниться в `driver_assigned`, а що в `bootstrap`?

**Далі.** Досі класи й таблиці вже були готові, і ми з'єднували їх між собою. Звідки вони беруться, показують наступні чотири розділи, і починаються вони з [таблиць](schema_design.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Чиста архітектура на Python: шари, порти, адаптери](../foundations/clean_architecture.md) · [Усе разом](all_together.md) · [Одинак (Singleton)](../creational/singleton.md)
- **Python Fundamentals:** [Впровадження залежності і тестовий двійник](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_dependency_injection/)
- **News Hub (FastAPI):** [Залежності: Depends](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/)
- **Документація Python:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol) · [`functools.partial`](https://docs.python.org/3/library/functools.html#functools.partial) · [`unittest.mock`](https://docs.python.org/3/library/unittest.mock.html)
- **Додатково:** [Architecture Patterns with Python: Dependency Injection (and Bootstrapping)](https://www.cosmicpython.com/book/chapter_13_dependency_injection.html)
