---
title: "Патерн Будівельник (Builder) на Python: приклад і UML"
description: "Патерн Будівельник (Builder) на Python: складний об'єкт крок за кроком, перевірка цілісності, UML і випадки, коли досить dataclass."
---

# Патерн Будівельник (Builder) на Python: приклад і UML

**Коротко.** Будівельник збирає складний об'єкт крок за кроком і віддає його лише тоді, коли він цілісний. Він корисний, коли полів багато, а кроки справді розтягнуті в часі. Для трьох-п'яти полів у Python простіше взяти `@dataclass` з іменованими аргументами.

Замовлення обростає полями: ресторан, страви, адреса, промокод, коментар, «без контакту». Анна додає їх у конструктор одне за одним.

```python
class SimpleOrder:
    def __init__(self, restaurant, items, address=None, promo=None, comment=None):
        self.restaurant, self.items = restaurant, items
        self.address, self.promo, self.comment = address, promo, comment


order = SimpleOrder("Піца Поділ", [("Маргарита", 210)], "SMACHNO50", "Хорива, 5")
print("кур'єр їде за адресою:", order.address)
```

```text
кур'єр їде за адресою: SMACHNO50
```

Два рядки переплутано місцями, і кур'єр шукає вулицю SMACHNO50. Перша думка: називати аргументи. Це справді лікує плутанину:

```python
order = SimpleOrder("Піца Поділ", items=[], promo="SMACHNO50")
print("страв:", len(order.items), "| адреса:", order.address)
```

```text
страв: 0 | адреса: None
```

> 🤔 **Як думаєш:** імена аргументів тепер правильні, а замовлення без страв і без адреси все одно існує. Клієнт справді обирає страви поступово. Коли саме можна перевірити, що замовлення повне?

Не на початку, бо тоді ще нічого немає, і не після кожного кроку. Лише тоді, коли клієнт каже «оформити». Тож потрібні дві речі: чернетка, яку можна наповнювати, і готове замовлення, яке вже не змінюється.

## Чернетка окремо, замовлення окремо

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    restaurant: str
    items: tuple
    address: str
    discount: int = 0

    def total(self):
        return sum(price for _, price in self.items) - self.discount


class OrderBuilder:
    PROMOS = {"SMACHNO50": 50}

    def __init__(self):
        self._restaurant = None
        self._items = []
        self._address = None
        self._promo = None

    def from_restaurant(self, name):
        self._restaurant = name
        return self                       # повертаємо self → ланцюжок викликів

    def add(self, dish, price):
        self._items.append((dish, price))
        return self

    def deliver_to(self, address):
        self._address = address
        return self

    def with_promo(self, code):
        self._promo = code
        return self

    def build(self):
        missing = [name for name, value in [("ресторан", self._restaurant),
                   ("страви", self._items), ("адреса", self._address)] if not value]
        if missing:
            raise ValueError("бракує: " + ", ".join(missing))
        discount = self.PROMOS.get(self._promo, 0)
        return Order(self._restaurant, tuple(self._items), self._address, discount)


order = (OrderBuilder()
         .from_restaurant("Піца Поділ")
         .add("Маргарита", 210)
         .add("Лимонад", 60)
         .deliver_to("Хорива, 5")
         .with_promo("SMACHNO50")
         .build())
print(order.restaurant, order.total())

def repeat_yesterday(builder):            # Director: готовий рецепт кроків
    return (builder.from_restaurant("Борщ і Ко")
            .add("Борщ", 120).add("Узвар", 35)
            .deliver_to("Січових Стрільців, 12")
            .build())


print(repeat_yesterday(OrderBuilder()).total())

try:
    OrderBuilder().add("Борщ", 120).build()
except ValueError as error:
    print("ValueError:", error)
```

> 🤔 **Як думаєш:** останній виклик додає лише борщ і одразу просить `build()`. Що надрукує програма?

```text
Піца Поділ 220
155
ValueError: бракує: ресторан, адреса
```

<details markdown="1">
<summary>Перевір себе</summary>

`ValueError` з переліком того, чого бракує: ресторану й адреси. Неповного замовлення програма не створила.

</details>

Неповне замовлення не може існувати: до `build()` є лише будівельник, після — цілісний незмінний `Order`. `repeat_yesterday` — роль **Director**: він знає *порядок* кроків, але не знає, як будівельник їх виконує. Метод `build()` тут — це `get_result()` з канонічної схеми.

Об'єкт, що збирає інший об'єкт крок за кроком і віддає його лише готовим, зветься **будівельником**.

## Коли досить dataclass

Якщо всі частини відомі одразу, чернетка не потрібна. Перевірку можна поставити в `__post_init__`, а поля назвати під час виклику:

```python
from dataclasses import dataclass


# лише іменовані аргументи
@dataclass(frozen=True, kw_only=True)
class QuickOrder:
    restaurant: str
    items: tuple
    address: str

    def __post_init__(self):
        if not self.items:
            raise ValueError("бракує: страви")


try:
    QuickOrder(restaurant="Піца Поділ", items=(), address="Хорива, 5")
except ValueError as error:
    print("ValueError:", error)
```

```text
ValueError: бракує: страви
```

## Будівельник: ролі й схема

| Картка | |
|---|---|
| **Намір** | Будувати складний об'єкт **покроково** і отримати його лише в кінці, коли він цілісний |
| **Задача в «Смачно + Таксі»** | Замовлення: ресторан, страви (від однієї до багатьох), адреса, необов'язкові промокод, коментар, «без контакту». Конструктор з 9 параметрами нечитабельний, а замовлення без адреси не має з'явитися взагалі |
| **Учасники** | `Builder` (методи-кроки, що повертають `self`, і `build()`); `Product` (готове незмінне замовлення); `Director` (необов'язково: готовий рецепт кроків, наприклад «повторити вчорашнє») |
| **Коли брати** | багато необов'язкових частин; правила цілісності, які можна перевірити лише в кінці; кілька представлень з одного процесу (замовлення → JSON, → чек) |
| **Коли не брати** | 3–5 полів без складних правил: `@dataclass` з аргументами за замовчуванням і keyword-аргументами вже читабельний |
| **Пітонічно** | `@dataclass(frozen=True)` + `__post_init__` для перевірок; Builder — коли кроки справді покрокові |

**Канонічна структура GoF** — ролі, як їх називають у книгах:

```mermaid
classDiagram
    direction LR
    class Director {
        -Builder builder
        +construct()
    }
    class Builder {
        <<interface>>
        +reset()
        +build_part_a()
        +build_part_b()
    }
    class ConcreteBuilder {
        +build_part_a()
        +build_part_b()
        +get_result() Product
    }
    Director o-- Builder : керує кроками
    Builder <|.. ConcreteBuilder
    ConcreteBuilder ..> Product : конструює
    Client ..> Director
    Client ..> ConcreteBuilder : get_result()
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    direction LR
    class OrderBuilder {
        -str _restaurant
        -list _items
        -str _address
        -str _promo
        +from_restaurant(name) OrderBuilder
        +add(dish, price) OrderBuilder
        +deliver_to(address) OrderBuilder
        +with_promo(code) OrderBuilder
        +build() Order
    }
    class Order {
        <<dataclass frozen>>
        +str restaurant
        +tuple items
        +str address
        +int discount
        +total() int
    }
    OrderBuilder ..> Order : build()
```

```mermaid
sequenceDiagram
    participant C as Клієнт
    participant B as OrderBuilder
    participant O as Order
    C->>B: from_restaurant("Піца Поділ")
    B-->>C: self
    C->>B: add("Маргарита", 210)
    B-->>C: self
    C->>B: deliver_to("Хорива, 5")
    B-->>C: self
    C->>B: build()
    activate B
    B->>B: перевірити цілісність
    B->>O: Order(...)
    O-->>B: замовлення
    B-->>C: готове замовлення
    deactivate B
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Навіщо кожен крок повертає <code>self</code>?</summary>

Щоб наступний крок можна було викликати одразу: `.add(...).add(...).build()`. Без `return self` другий виклик ішов би вже до `None`.

</details>

<details markdown="1">
<summary>Чому <code>build()</code> робить з <code>_items</code> кортеж?</summary>

Інакше готове замовлення ділило б список із будівельником, і наступний `add` змінив би вже оформлене замовлення.

</details>

<details markdown="1">
<summary>Клієнт помилився в промокоді. Що зробить цей код?</summary>

Мовчки порахує без знижки: `PROMOS.get(self._promo, 0)` поверне 0. Для клієнта краще сказати про помилку в `build()`.

</details>

**Зміни одну вимогу.** Мінімальна сума замовлення тепер 150 грн. У який метод поставити перевірку, щоб клієнт не бачив помилки після першої ж страви?

**Далі.** Олена щовівторка замовляє те саме. Навіщо збирати замовлення знову, якщо вчорашнє вже є: [прототип](prototype.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Абстрактна фабрика (Abstract Factory) на Python](abstract_factory.md) · [Патерн Прототип (Prototype) на Python: copy чи deepcopy](prototype.md) · [Factory Method чи Abstract Factory: порівняння на Python](comparison.md)
- **Python Fundamentals:** [@property, декоратори класів, dunder](https://nikoriak.dev/python-fundamentals/05_oop/07_property_dunder/)
- **Документація Python:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/builder)
