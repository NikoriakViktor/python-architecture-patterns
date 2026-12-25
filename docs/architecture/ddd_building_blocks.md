---
title: "DDD на Python: сутність, об'єкт-значення, агрегат"
description: "Будівельні блоки DDD на Python: Entity, Value Object і Aggregate. Рівність, межі узгодженості й приклад замовлення."
---

# DDD на Python: сутність, об'єкт-значення, агрегат

**DDD** (Domain-Driven Design, Ерік Еванс, 2003) — підхід, у якому код говорить мовою бізнесу. Три базові блоки:

| Блок | Тотожність визначає | Змінність | У Python | У «Смачно + Таксі» |
|---|---|---|---|---|
| **Entity** (сутність) | **ідентифікатор** — два замовлення з однаковими стравами різні | змінюється протягом життя | клас з `id`; `__eq__` за `id` | `Order`, `Driver` |
| **Value Object** (об'єкт-значення) | **усі атрибути** — дві суми «120 грн» однакові | незмінний; «зміна» = новий об'єкт | `@dataclass(frozen=True)` | `Money`, `Address`, `Item` |
| **Aggregate** (агрегат) | корінь-сутність | змінюється лише через корінь | клас-корінь, що тримає внутрішні об'єкти | `Order` з позиціями: додати позицію можна лише через `order.add(...)` |

**Агрегат** — межа узгодженості: усе всередині змінюється разом, в одній транзакції, і правила (наприклад, «не більше 20 позицій», «оплачене замовлення не змінюється») перевіряє корінь. Ззовні агрегат дістають і зберігають **цілим** через репозиторій.

```mermaid
classDiagram
    direction LR
    class Order {
        <<aggregate root>>
        +str ref
        +str status
        -list~Item~ _items
        +list events
        +add(item)
        +pay()
        +total() Money
    }
    class Item {
        <<value object>>
        +str dish
        +Money price
    }
    class Money {
        <<value object>>
        +int amount
        +__add__(other) Money
    }
    Order "1" *-- "1..20" Item
    Item --> Money
```

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Money:                                    # Value Object
    amount: int

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("сума не може бути від'ємною")

    def __add__(self, other):
        return Money(self.amount + other.amount)


@dataclass(frozen=True)
class Item:                                     # Value Object
    dish: str
    price: Money


@dataclass(eq=False)
class Order:                                    # Entity + корінь агрегату
    ref: str
    status: str = "new"
    _items: list = field(default_factory=list)

    MAX_ITEMS = 20

    def add(self, item):
        if self.status != "new":
            raise ValueError("оплачене замовлення не змінюють")
        if len(self._items) >= self.MAX_ITEMS:
            raise ValueError("забагато позицій")
        self._items.append(item)

    def pay(self):
        self.status = "paid"

    def total(self):
        return sum((i.price for i in self._items), Money(0))

    def __eq__(self, other):                    # тотожність — за ref
        return isinstance(other, Order) and self.ref == other.ref

    def __hash__(self):
        return hash(self.ref)


print(Money(120) == Money(120), Order("A-1") == Order("A-1"), Order("A-1") == Order("A-2"))
order = Order("A-1")
order.add(Item("борщ", Money(120)))
order.add(Item("узвар", Money(35)))
order.pay()
print(order.total())
try:
    order.add(Item("пампушки", Money(40)))
except ValueError as error:
    print("ValueError:", error)
```

```text
True True False
Money(amount=155)
ValueError: оплачене замовлення не змінюють
```

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Repository на Python: база даних за портом](repository.md) · [Unit of Work на Python: усе або нічого](unit_of_work.md) · [Service Layer на Python: один сценарій для всіх входів](service_layer.md) · [Будівельник (Builder) на Python](../creational/builder.md)
- **Python Fundamentals:** [Патерн: об'єкт-значення — Money](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_value_object/) · [Патерн: сервіс і агрегат — DeliveryService](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_service_aggregate/)
- **Документація Python:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Додатково:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
