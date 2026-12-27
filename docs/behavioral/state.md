---
title: "Патерн Стан (State) на Python: скінченний автомат"
description: "Патерн Стан (State) на Python: статуси замовлення без if у кожному методі. Класи станів, таблиця переходів, приклад і UML."
---

# Патерн Стан (State) на Python: скінченний автомат

**Коротко.** Патерн Стан виносить поведінку кожного статусу в окремий клас, і об'єкт поводиться так, як дозволяє його поточний стан. Довгі `if status == ...` зникають. Якщо поведінка майже однакова, досить словника переходів `{(стан, подія): новий_стан}`.

Скасувати нове замовлення можна безкоштовно, а те, що вже готується, за половину ціни. Анна перевіряє статус у кожному методі. Потім з'явився статус «в дорозі».

```python
class PlainOrder:
    def __init__(self, total):
        self.total, self.status = total, "нове"

    def next(self):
        if self.status == "нове":
            self.status = "готується"
        elif self.status == "готується":
            # новий статус додали тут
            self.status = "в дорозі"

    def cancel(self):
        fee = 0
        # а тут забули
        if self.status == "готується":
            fee = self.total // 2
        self.status = "скасоване"
        return f"скасовано, штраф {fee} грн"


order = PlainOrder(300)
order.next()
order.next()
print(order.status, "→", order.cancel())
```

```text
в дорозі → скасовано, штраф 0 грн
```

> 🤔 **Як думаєш:** їжа вже їде, а її скасували безкоштовно. Щоб відповісти, що можна робити «в дорозі», скільки методів треба прочитати?

Усі. Правила одного статусу розкидано по всіх методах. Перевернімо: зберемо все про один статус в одному місці, і нехай заборонено буде все, чого він не дозволив.

## Кожен статус знає свої правила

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

> 🤔 **Як думаєш:** замовлення на 300 грн скасували, коли кухня вже готує. Який штраф, і де написане це правило?

```text
готується | скасовано, штраф 150 грн
ValueError: у стані «в дорозі» скасувати не можна
```

<details markdown="1">
<summary>Перевір себе</summary>

150 грн. Правило живе в `Cooking.cancel`, а в класі `Order` немає жодного `if` про статус.

</details>

Це патерн **стан**. Забути правило для «в дорозі» вже не вийде: якщо `cancel` не написано, діє заборона з базового класу.

## Коротше: таблиця переходів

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

## Стан: ролі й схема

| Картка | |
|---|---|
| **Намір** | Об'єкт змінює поведінку разом зі станом — ніби змінюється його клас |
| **Задача в «Смачно + Таксі»** | Замовлення (діаграма станів з розділу [«UML діаграма класів і послідовності: зв'язки і приклади»](../foundations/uml.md)): `cancel()` у стані «нове» — безкоштовно, у «готується» — зі штрафом, у «в дорозі» — заборонено. У кожному методі `if status == ...` на п'ять гілок |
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

## 🧭 Перевір розуміння

<details markdown="1">
<summary>У <code>Delivered</code> немає методів. Чому його не можна скасувати?</summary>

Методи успадковані від `State`, а там обидва кидають `ValueError`. Заборонено все, що стан не дозволив явно.

</details>

<details markdown="1">
<summary>Чого не вміє таблиця <code>TRANSITIONS</code> порівняно з класами?</summary>

Вона каже, куди перейти, але не рахує штраф. Якщо в станів є своя поведінка, таблиці замало.

</details>

<details markdown="1">
<summary>Додаємо стан «чекає на кур'єра» між кухнею і дорогою. Що зміниться?</summary>

З'явиться новий клас, а `Cooking.next` поведе до нього. `Order` лишиться без змін.

</details>

**Зміни одну вимогу.** Доставлене замовлення можна повернути протягом 14 днів. Новий стан, новий метод чи обидва?

**Далі.** Стан міняє себе сам. А коли спосіб обирає хтось ззовні: [стратегія](strategy.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Стратегія (Strategy) на Python: приклад замість if/elif](strategy.md) · [Strategy чи State, Observer чи Mediator: порівняння патернів](comparison.md) · [UML діаграма класів і послідовності: зв'язки і приклади](../foundations/uml.md)
- **Python Fundamentals:** [Патерн: скінченний автомат та інкапсуляція — SafeOrder](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_state_machine/)
- **Документація Python:** [`enum`](https://docs.python.org/3/library/enum.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/state)
