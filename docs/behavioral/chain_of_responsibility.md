---
title: "Патерн Ланцюжок обов'язків (Chain of Responsibility) на Python"
description: "Патерн Ланцюжок обов'язків (Chain of Responsibility) на Python: незалежні перевірки по черзі, зупинка ланцюжка, UML і список функцій."
---

# Патерн Ланцюжок обов'язків (Chain of Responsibility) на Python

**Коротко.** Ланцюжок обов'язків передає запит від обробника до обробника. Кожен або відповідає сам, або передає далі, тому перевірки можна додавати й переставляти, не чіпаючи інших. У Python це часто просто список функцій і цикл, який зупиняється на першій помилці.

Перш ніж прийняти замовлення, «Смачно» перевіряє, чи відчинено ресторан і чи недалеко адреса. Анна вклала перевірки одну в одну. Потім Ірина попросила додати оплату.

```python
def accept_nested(order):
    if 10 <= order["hour"] < 22:
        if order["km"] <= 15:
            if order["paid"]:
                return "прийнято"
            return "оплата не пройшла"
        return "адреса поза зоною"


print(accept_nested({"hour": 13, "km": 4, "paid": False}))
print(accept_nested({"hour": 23, "km": 4, "paid": True}))
```

```text
оплата не пройшла
None
```

> 🤔 **Як думаєш:** уночі клієнт замість відповіді отримав `None`. Що треба зробити, щоб переставити перевірку оплати на перше місце? Скільки рядків зміниться?

Майже всі: у вкладених `if` порядок записано відступами. А перевірки між собою не пов'язані. Кожна могла б бути окремою ланкою: або зупиняє замовлення, або передає його далі.

## Кожна перевірка окремо, порядок окремо

```python
class Check:
    def __init__(self):
        self.next = None

    def then(self, handler):                  # будуємо ланцюжок: a.then(b).then(c)
        self.next = handler
        return handler

    def handle(self, order):
        problem = self.check(order)
        if problem:
            return f"відмова: {problem}"
        return self.next.handle(order) if self.next else "прийнято"


class RestaurantOpen(Check):
    def check(self, order):
        return None if 10 <= order["hour"] < 22 else "ресторан зачинено"


class InZone(Check):
    def check(self, order):
        return None if order["km"] <= 15 else "адреса поза зоною"


class Paid(Check):
    def check(self, order):
        return None if order["paid"] else "оплата не пройшла"


chain = RestaurantOpen()
chain.then(InZone()).then(Paid())

print(chain.handle({"hour": 13, "km": 4, "paid": True}))
print(chain.handle({"hour": 23, "km": 4, "paid": True}))
print(chain.handle({"hour": 13, "km": 30, "paid": False}))
```

> 🤔 **Як думаєш:** у третього замовлення дві біди: адреса поза зоною і оплата не пройшла. Скільки причин побачить клієнт?

```text
прийнято
відмова: ресторан зачинено
відмова: адреса поза зоною
```

<details markdown="1">
<summary>Перевір себе</summary>

Одну. `InZone` повертає відмову, і до `Paid` запит уже не доходить.

</details>

Це **ланцюжок обов'язків**. Порядок перевірок тепер видно в одному рядку, де ланки з'єднують.

## Коротше: список функцій

> 🤔 **Як думаєш:** кожна ланка зберігає лише посилання на наступну. Що в Python уже вміє тримати речі по порядку?

**Пітонічно** — список функцій:

```python
CHECKS = [
    lambda o: None if 10 <= o["hour"] < 22 else "ресторан зачинено",
    lambda o: None if o["km"] <= 15 else "адреса поза зоною",
]


def accept(order):
    for check in CHECKS:
        if problem := check(order):
            return f"відмова: {problem}"
    return "прийнято"


print(accept({"hour": 13, "km": 30}))
```

```text
відмова: адреса поза зоною
```

## Ланцюжок обов'язків: ролі й схема

| Картка | |
|---|---|
| **Намір** | Передати запит по ланцюжку обробників; кожен сам вирішує — обробити, відхилити чи передати далі |
| **Задача в «Смачно + Таксі»** | Перед прийняттям замовлення: ресторан відкритий? адреса в зоні доставки? оплата пройшла? Перевірки додаються й міняються місцями |
| **Учасники** | `Handler` (інтерфейс `handle(request)` + посилання на наступного); `ConcreteHandler` (одна перевірка); клієнт (знає лише перший обробник) |
| **Коли брати** | кілька незалежних кроків обробки, порядок і склад яких змінюється: валідація, middleware у Django/FastAPI, фільтри логування |
| **Коли не брати** | кроків два і вони не змінюються — звичайні `if` |
| **Пітонічно** | список функцій і цикл; перша, що повернула помилку, зупиняє ланцюжок |
| **Шар** | адаптери (middleware) і сценарії (валідація) |

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Handler {
        <<abstract>>
        -Handler next
        +set_next(handler) Handler
        +handle(request)
    }
    Client --> Handler
    Handler --> Handler : next
    Handler <|-- ConcreteHandlerA
    Handler <|-- ConcreteHandlerB
```

**У «Смачно + Таксі»:**

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    R["замовлення"] --> H1{"ресторан<br>відкритий?"}
    H1 -- так --> H2{"адреса<br>в зоні?"}
    H2 -- так --> H3{"оплата<br>пройшла?"}
    H3 -- так --> OK["прийнято"]
    H1 -- ні --> X["відмова"]
    H2 -- ні --> X
    H3 -- ні --> X

    class R step
    class H1,H2,H3 decision
    class OK success
    class X error
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Як показати всі причини одразу?</summary>

Не зупинятися на першій: пройти весь список перевірок і зібрати відповіді, що не дорівнюють `None`.

</details>

<details markdown="1">
<summary>Чому <code>then</code> повертає <code>handler</code>, а не <code>self</code>?</summary>

Щоб наступний `then` чіплявся до останньої ланки. З `self` третя перевірка перезаписала б другу.

</details>

<details markdown="1">
<summary>Що не так у рядку <code>chain = RestaurantOpen().then(InZone())</code>?</summary>

`then` повертає `InZone`, тож у `chain` опиниться друга ланка, а перевірка годин роботи загубиться. Перший обробник зберігають окремо.

</details>

**Зміни одну вимогу.** Постійним клієнтам дозволено платити після доставки. Нова ланка чи зміна в `Paid`?

**Далі.** Тут запит іде від ланки до ланки. А якщо саму дію треба зберегти й потім скасувати: [команда](command.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Декоратор на Python: обгортки і різниця з @decorator](../structural/decorator.md) · [Патерн Команда (Command) на Python: undo і журнал дій](command.md)
- **Python Fundamentals:** [Патерн 4: Pipeline (Пайплайн)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_04_pipeline/)
- **News Hub (FastAPI):** [Middleware: шари навколо застосунку](https://nikoriak.dev/news_hub/06_middleware_cache_jobs/middleware/)
- **Документація Python:** [функціональне програмування](https://docs.python.org/3/howto/functional.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/chain-of-responsibility)
