---
title: "Декоратор (Decorator) як патерн на Python"
description: "Патерн Decorator на Python: додавати поведінку обгортками, порядок обгорток і різниця з синтаксисом @decorator."
---

# Декоратор (Decorator) як патерн на Python

| Картка | |
|---|---|
| **Намір** | Динамічно додати об'єкту обов'язки, загорнувши його в обгортку з **тим самим інтерфейсом** |
| **Задача в «Смачно + Таксі»** | Ціна поїздки: базовий тариф, а поверх — нічна надбавка, дитяче крісло, «тварина в салоні». Комбінацій десятки; класу на кожну не напишеш |
| **Учасники** | `Component` (інтерфейс: `cost()`, `describe()`); `ConcreteComponent` (базова поїздка); `Decorator` (тримає інший `Component` і має той самий інтерфейс); `ConcreteDecorator` (надбавка) |
| **Коли брати** | поведінку треба додавати й комбінувати під час роботи; наслідування дало б вибух класів |
| **Коли не брати** | добавка одна й постійна — додай її в клас |
| **Пітонічно** | для **функцій** — декоратори `@` ([Декоратори](https://nikoriak.dev/python-fundamentals/03_functions/05_decorators/)): логування, кеш, повтори, перевірка доступу |

!!! note "Два «декоратори»"

    Патерн Decorator загортає **об'єкт** в об'єкт з тим самим інтерфейсом. Синтаксис `@decorator` у Python загортає **функцію** у функцію. Ідея одна — обгортка, що додає поведінку й делегує решту, — але це різні механізми. `@` можна застосувати й до класу, а патерн реалізувати й без `@`.

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Component {
        <<interface>>
        +operation()
    }
    class Decorator {
        -Component wrapped
        +operation()
    }
    Component <|.. ConcreteComponent
    Component <|.. Decorator
    Decorator o-- Component : загортає
    Decorator <|-- ConcreteDecoratorA
    Decorator <|-- ConcreteDecoratorB
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    direction LR
    class Ride {
        <<interface>>
        +cost() int
        +describe() str
    }
    class BaseRide {
        +int km
    }
    class Extra {
        -Ride ride
    }
    Ride <|.. BaseRide
    Ride <|.. Extra
    Extra o-- Ride
    Extra <|-- Night
    Extra <|-- ChildSeat
    Extra <|-- Pet
```

```mermaid
sequenceDiagram
    participant C as Клієнт
    participant P as Pet
    participant N as Night
    participant B as BaseRide
    C->>P: cost()
    P->>N: cost()
    N->>B: cost()
    B-->>N: 120
    N-->>P: 180 (×1.5)
    P-->>C: 230 (+50)
```

```python
class BaseRide:
    def __init__(self, km):
        self.km = km

    def cost(self):
        return self.km * 12

    def describe(self):
        return f"поїздка {self.km} км"


class Extra:                                    # базовий декоратор
    def __init__(self, ride):
        self.ride = ride                        # той самий інтерфейс усередині


class Night(Extra):
    def cost(self):
        return round(self.ride.cost() * 1.5)

    def describe(self):
        return self.ride.describe() + " + ніч"


class ChildSeat(Extra):
    def cost(self):
        return self.ride.cost() + 30

    def describe(self):
        return self.ride.describe() + " + крісло"


class Pet(Extra):
    def cost(self):
        return self.ride.cost() + 50

    def describe(self):
        return self.ride.describe() + " + тварина"


ride = Pet(Night(BaseRide(10)))                 # порядок обгорток впливає на ціну
print(ride.describe(), "=", ride.cost())
print(ChildSeat(BaseRide(10)).cost())
```

> 🤔 **Як думаєш:** `Pet(Night(BaseRide(10)))` коштує 230. А скільки коштуватиме `Night(Pet(BaseRide(10)))`?

```text
поїздка 10 км + ніч + тварина = 230
150
```

<details markdown="1">
<summary>Перевір себе</summary>

255\. Тепер нічний коефіцієнт множить і доплату за тварину: (120 + 50) × 1,5. Обгортки можна міняти місцями, але порядок змінює ціну.

</details>

**Пітонічно:** декоратор-функція додає поведінку **функції** — тут повтори при збої зовнішнього API:

```python
from functools import wraps


def retry(times):
    def decorator(func):
        @wraps(func)                            # зберегти ім'я і docstring
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ConnectionError as error:
                    print(f"спроба {attempt}: {error}")
            raise RuntimeError("спроби вичерпано")
        return wrapper
    return decorator


calls = iter([ConnectionError("таймаут"), ConnectionError("таймаут"), "7 водіїв поруч"])


@retry(times=3)
def free_drivers():
    result = next(calls)
    if isinstance(result, Exception):
        raise result
    return result


print(free_drivers(), "|", free_drivers.__name__)
```

```text
спроба 1: таймаут
спроба 2: таймаут
7 водіїв поруч | free_drivers
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>Night</code> тримає поїздку в собі, а не наслідує <code>BaseRide</code>?</summary>

Так вона обгортає будь-що з методами `cost` і `describe`: базову поїздку чи вже загорнуту. Наслідування вимагало б класу на кожну комбінацію.

</details>

<details markdown="1">
<summary>Чи можна прочитати <code>ride.km</code> у загорнутої поїздки?</summary>

Ні, буде `AttributeError`: `Extra` передає лише `cost` і `describe`. Решту можна делегувати через `__getattr__`.

</details>

<details markdown="1">
<summary>Що буде з <code>Night(Night(BaseRide(10)))</code>?</summary>

270: надбавка порахується двічі. Сам патерн від цього не захищає, таке правило треба перевіряти там, де збирають обгортки.

</details>

<!-- links -->

## Далі за темою

- **У цій книзі:** [Заступник (Proxy) на Python](proxy.md) · [Adapter, Decorator, Proxy, Facade: у чому різниця](comparison.md) · [Ланцюжок обов'язків (Chain of Responsibility) на Python](../behavioral/chain_of_responsibility.md)
- **Python Fundamentals:** [Патерн 3: Decorator (Декоратор)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_decorator/) · [Декоратори](https://nikoriak.dev/python-fundamentals/03_functions/05_decorators/)
- **News Hub (FastAPI):** [Middleware: шари навколо застосунку](https://nikoriak.dev/news_hub/06_middleware_cache_jobs/middleware/)
- **Документація Python:** [декоратор](https://docs.python.org/3/glossary.html#term-decorator) · [`functools`](https://docs.python.org/3/library/functools.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/decorator)
