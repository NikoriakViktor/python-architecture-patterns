---
title: "Стан (State) на Python: скінченний автомат"
description: "Патерн State на Python: статуси замовлення без if у кожному методі, класи станів і таблиця переходів."
---

# Стан (State) на Python: скінченний автомат

| Картка | |
|---|---|
| **Намір** | Об'єкт змінює поведінку разом зі станом — ніби змінюється його клас |
| **Задача в «Смачно + Таксі»** | Замовлення (діаграма станів з розділу [«UML для програміста: діаграми класів, послідовності, станів»](../foundations/uml.md)): `cancel()` у стані «нове» — безкоштовно, у «готується» — зі штрафом, у «в дорозі» — заборонено. У кожному методі `if status == ...` на п'ять гілок |
| **Учасники** | `Context` (замовлення: тримає поточний стан і делегує йому); `State` (інтерфейс дій); `ConcreteState` (поведінка в одному стані + рішення, куди перейти) |
| **Коли брати** | багато методів з однаковим `if/elif` по статусу; життєвий цикл із чіткими переходами |
| **Коли не брати** | станів 2–3 і поведінка майже не відрізняється — словник дозволених переходів простіший |
| **Пітонічно** | словник `{(стан, подія): новий_стан}` або `Enum`; бібліотека `transitions` |
| **Шар** | сутності |

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Context {
        -State state
        +request()
        +transition_to(state)
    }
    class State {
        <<interface>>
        +handle(context)
    }
    Context o-- State
    State <|.. ConcreteStateA
    State <|.. ConcreteStateB
    ConcreteStateA ..> ConcreteStateB : перехід
```

**У «Смачно + Таксі»:**

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Cooking : next()
    New --> Cancelled : cancel() безкоштовно
    Cooking --> OnTheWay : next()
    Cooking --> Cancelled : cancel() штраф 50%
    OnTheWay --> Delivered : next()
    OnTheWay --> OnTheWay : cancel() заборонено
    Delivered --> [*]
    Cancelled --> [*]
```

```python
class State:
    name = "?"

    def next(self, order):
        raise ValueError(f"із «{self.name}» далі нікуди")

    def cancel(self, order):
        raise ValueError(f"у стані «{self.name}» скасувати не можна")


class New(State):
    name = "нове"

    def next(self, order):
        order.state = Cooking()

    def cancel(self, order):
        order.state = Cancelled()
        return 0


class Cooking(State):
    name = "готується"

    def next(self, order):
        order.state = OnTheWay()

    def cancel(self, order):
        order.state = Cancelled()
        return order.total // 2


class OnTheWay(State):
    name = "в дорозі"

    def next(self, order):
        order.state = Delivered()


class Delivered(State):
    name = "доставлене"


class Cancelled(State):
    name = "скасоване"


class Order:                                 # Context — жодного if по статусу
    def __init__(self, total):
        self.total, self.state = total, New()

    def next(self):
        self.state.next(self)

    def cancel(self):
        fee = self.state.cancel(self)
        return f"скасовано, штраф {fee} грн"


a = Order(300)
a.next()
print(a.state.name, "|", a.cancel())

b = Order(300)
b.next()
b.next()
try:
    b.cancel()
except ValueError as error:
    print("ValueError:", error)
```

```text
готується | скасовано, штраф 150 грн
ValueError: у стані «в дорозі» скасувати не можна
```

**Пітонічно** — для простих правил достатньо таблиці переходів:

```python
TRANSITIONS = {("нове", "next"): "готується", ("нове", "cancel"): "скасоване",
               ("готується", "next"): "в дорозі", ("готується", "cancel"): "скасоване",
               ("в дорозі", "next"): "доставлене"}


def move(status, event):
    try:
        return TRANSITIONS[(status, event)]
    except KeyError:
        raise ValueError(f"{event} у стані «{status}» заборонено") from None


print(move("нове", "next"))
try:
    move("в дорозі", "cancel")
except ValueError as error:
    print("ValueError:", error)
```

```text
готується
ValueError: cancel у стані «в дорозі» заборонено
```

<!-- links -->

## Далі за темою

- **У цій книзі:** [Стратегія (Strategy) на Python](strategy.md) · [Порівняння поведінкових патернів](comparison.md) · [UML для програміста: діаграми класів, послідовності, станів](../foundations/uml.md)
- **Python Fundamentals:** [Патерн: скінченний автомат та інкапсуляція — SafeOrder](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_state_machine/)
- **Документація Python:** [`enum`](https://docs.python.org/3/library/enum.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/state)
