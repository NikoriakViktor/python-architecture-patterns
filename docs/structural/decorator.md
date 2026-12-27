---
title: "Патерн Декоратор на Python: обгортки і різниця з @decorator"
description: "Патерн Декоратор (Decorator) на Python: додати поведінку обгортками, порядок обгорток, UML і чим він відрізняється від синтаксису @decorator."
---

# Патерн Декоратор на Python: обгортки і різниця з @decorator

**Коротко.** Декоратор додає об'єкту поведінку, загортаючи його в інший об'єкт із тим самим інтерфейсом. Обгортки можна складати, і порядок має значення. Синтаксис `@decorator` у Python – та сама ідея для функцій: логування, кеш, повтори.

Нічна поїздка дорожча в півтора раза. За тварину в салоні доплата 50 грн. Анна зробила для кожного випадку підклас, а для обох разом поєднала їх.

```python
class Ride:
    def __init__(self, km):
        self.km = km

    def cost(self):
        return self.km * 12


class PetRide(Ride):
    def cost(self):
        return super().cost() + 50


class NightRide(Ride):
    def cost(self):
        return round(super().cost() * 1.5)


class NightPetRide(NightRide, PetRide):
    pass


print(NightRide(10).cost(), PetRide(10).cost(), NightPetRide(10).cost())
```

```text
180 170 255
```

> 🤔 **Як думаєш:** Ірина чекала 180 + 50 = 230, а вийшло 255. Де записано порядок надбавок? І скільки класів буде, коли додадуть дитяче крісло?

<details markdown="1">
<summary>Перевір себе</summary>

Порядок захований у рядку `class NightPetRide(NightRide, PetRide)`. Три надбавки дають сім сполучень, тобто сім класів, а чотири вже п'ятнадцять.

</details>

Надбавка насправді не є поїздкою. Вона **накладається** на поїздку. Тож нехай кожна тримає поїздку всередині, рахує її ціну й додає своє.

## Обгортки, які можна складати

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

Кожна обгортка має ті самі методи, що й поїздка, тому наступна не помічає різниці. Це **декоратор**. Порядок тепер видно в місці виклику.

## Та сама ідея для функцій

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

!!! note "Два «декоратори»"

    Патерн Decorator загортає **об'єкт** в об'єкт з тим самим інтерфейсом. Синтаксис `@decorator` у Python загортає **функцію** у функцію. Ідея одна — обгортка, що додає поведінку й делегує решту, — але це різні механізми. `@` можна застосувати й до класу, а патерн реалізувати й без `@`.

## Декоратор: ролі й схема

| Картка | |
|---|---|
| **Намір** | Динамічно додати об'єкту обов'язки, загорнувши його в обгортку з **тим самим інтерфейсом** |
| **Задача в «Смачно + Таксі»** | Ціна поїздки: базовий тариф, а поверх — нічна надбавка, дитяче крісло, «тварина в салоні». Комбінацій десятки; класу на кожну не напишеш |
| **Учасники** | `Component` (інтерфейс: `cost()`, `describe()`); `ConcreteComponent` (базова поїздка); `Decorator` (тримає інший `Component` і має той самий інтерфейс); `ConcreteDecorator` (надбавка) |
| **Коли брати** | поведінку треба додавати й комбінувати під час роботи; наслідування дало б вибух класів |
| **Коли не брати** | добавка одна й постійна — додай її в клас |
| **Пітонічно** | для **функцій** — декоратори `@` ([Декоратори](https://nikoriak.dev/python-fundamentals/03_functions/05_decorators/)): логування, кеш, повтори, перевірка доступу |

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

**Зміни одну вимогу.** Промокод знімає 20 грн, але ціна не може стати меншою за 60. Одна обгортка чи дві, і в якому порядку?

**Далі.** Декоратор огортає один об'єкт. А якщо треба сховати одразу п'ять: [фасад](facade.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Проксі (Proxy, Заступник) на Python: кеш і доступ](proxy.md) · [Adapter, Decorator, Proxy, Facade: у чому різниця](comparison.md) · [Патерн Ланцюжок обов'язків (Chain of Responsibility) на Python](../behavioral/chain_of_responsibility.md)
- **Python Fundamentals:** [Патерн 3: Decorator (Декоратор)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_decorator/) · [Декоратори](https://nikoriak.dev/python-fundamentals/03_functions/05_decorators/)
- **News Hub (FastAPI):** [Middleware: шари навколо застосунку](https://nikoriak.dev/news_hub/06_middleware_cache_jobs/middleware/)
- **Документація Python:** [декоратор](https://docs.python.org/3/glossary.html#term-decorator) · [`functools`](https://docs.python.org/3/library/functools.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/decorator)
