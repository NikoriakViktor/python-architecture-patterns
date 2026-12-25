---
title: "Стратегія (Strategy) на Python"
description: "Патерн Strategy на Python: взаємозамінні алгоритми замість if/elif, клас чи функція як аргумент."
---

# Стратегія (Strategy) на Python

| Картка | |
|---|---|
| **Намір** | Родина взаємозамінних алгоритмів за одним інтерфейсом; алгоритм обирають і міняють під час роботи |
| **Задача в «Смачно + Таксі»** | Та сама задача з розділу [«Що таке патерн проєктування»](../foundations/what_is_a_pattern.md): вартість доставки за відстанню, фіксована для партнерів, з нічною надбавкою. Новий тариф не повинен чіпати код замовлення |
| **Учасники** | `Context` (замовлення: тримає стратегію і делегує їй розрахунок); `Strategy` (інтерфейс `cost(km)`); `ConcreteStrategy` (тариф) |
| **Коли брати** | кілька варіантів одного алгоритму, обраних за налаштуванням чи даними; `if/elif`, що обирає формулу |
| **Коли не брати** | варіант один — не вигадуй інтерфейс заздалегідь |
| **Пітонічно** | **функція як аргумент**: `key=` у `sorted`, `min`, `max` — це Strategy |
| **Шар** | сутності (правила) |

**State чи Strategy?** Структура однакова: контекст делегує об'єкту. Але **Strategy обирає клієнт** і вона не знає про інші стратегії, а **стан змінює себе сам** (`order.state = Cooking()`) і знає, куди переходити.

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Context {
        -Strategy strategy
        +set_strategy(strategy)
        +do_work()
    }
    class Strategy {
        <<interface>>
        +execute(data)
    }
    Client ..> Context
    Client ..> ConcreteStrategyA : обирає
    Context o-- Strategy
    Strategy <|.. ConcreteStrategyA
    Strategy <|.. ConcreteStrategyB
```

**У «Смачно + Таксі»** — класи і функції поруч:

```python
from typing import Protocol, Callable


class Tariff(Protocol):
    def cost(self, km: float) -> int: ...


class PerKm:
    def cost(self, km):
        return round(km * 12)


class Partner:
    def cost(self, km):
        return 40


class Night:
    def __init__(self, base: Tariff):         # стратегія може загортати іншу
        self.base = base

    def cost(self, km):
        return round(self.base.cost(km) * 1.5)


class Delivery:
    def __init__(self, km, tariff: Tariff):
        self.km, self.tariff = km, tariff

    def price(self):
        return self.tariff.cost(self.km)


for tariff in (PerKm(), Partner(), Night(PerKm())):
    print(type(tariff).__name__, Delivery(7.5, tariff).price())

# пітонічно: стратегія = функція
Rule = Callable[[float], int]
weekend: Rule = lambda km: round(km * 10)
print("weekend", weekend(7.5))

drivers = [("Тарас", 4.9, 3.1), ("Марія", 4.7, 1.2), ("Олексій", 5.0, 6.0)]
print(min(drivers, key=lambda d: d[2])[0])      # стратегія «найближчий»
print(max(drivers, key=lambda d: d[1])[0])      # стратегія «найкращий рейтинг»
```

> 🤔 **Як думаєш:** 7,5 км за тарифом `PerKm` коштують 90 грн. Скільки покаже `Night(PerKm())`, а скільки було б з `Night(Partner())`?

```text
PerKm 90
Partner 40
Night 135
weekend 75
Марія
Олексій
```

<details markdown="1">
<summary>Перевір себе</summary>

135 і 60. `Night` не знає формули всередині, він лише множить чужий результат на 1,5.

</details>

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Хто має вирішувати, що зараз діє нічний тариф?</summary>

Код, який створює `Delivery`: сценарій або фабрика. Якщо `Delivery` сам дивитиметься на годинник, `if/elif` повернеться.

</details>

<details markdown="1">
<summary>Чи можна передати в <code>Delivery</code> функцію <code>weekend</code>?</summary>

Не в цю версію: вона викликає `self.tariff.cost(...)`, і з функцією буде `AttributeError`. Для функцій `price` мав би викликати `self.tariff(self.km)`.

</details>

<details markdown="1">
<summary>Де ти вже користувався стратегією, не називаючи її?</summary>

У `sorted(..., key=...)`: сортування те саме, а правило порівняння передаєш ти.

</details>

<!-- links -->

## Далі за темою

- **У цій книзі:** [Стан (State) на Python: скінченний автомат](state.md) · [Шаблонний метод (Template Method) на Python](template_method.md) · [Функція замість класу: функціональні інтерфейси в Python](../foundations/functions_instead_of_classes.md)
- **Python Fundamentals:** [Патерн: стратегія — способи оплати і знижки](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_strategy/)
- **Документація Python:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol) · [функціональне програмування](https://docs.python.org/3/howto/functional.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/strategy)
