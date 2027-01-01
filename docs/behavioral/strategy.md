---
title: "Патерн Стратегія (Strategy) на Python: приклад замість if/elif"
description: "Патерн Стратегія (Strategy) на Python: взаємозамінні алгоритми замість if/elif, клас чи функція як аргумент, UML і різниця зі State."
---

# Патерн Стратегія (Strategy) на Python: приклад замість if/elif

**Коротко.** Стратегія виносить кожен спосіб щось порахувати в окрему функцію або клас з однаковим викликом. Потрібний спосіб передають ззовні, тому новий додається без правок у старому коді. У Python стратегія – це часто функція, як `key=` у `sorted`.

Через місяць після [першої зміни тарифу](../foundations/what_is_a_pattern.md) Марта Петрівна принесла Анні погоджений із перевізником додаток до договору фонду.

— Пам’ятаєте ті п’ять кілометрів уночі під дощем? Скільки у вас вийшло? — спитала Анна.

— За дощ тридцять гривень у будь-яку пору. Нічна надбавка тільки за дорогу. Отже, сімдесят дві плюс тридцять.

— Добре, що я спитала. У мене було сто вісім.

Тепер Марта Петрівна хотіла, щоб нічна надбавка діяла **поверх будь-якого** базового тарифу. Для перевірки Анна взяла два базові тарифи, а доплату за дощ поки відклала. У прикладі навмисне змінила числа. Для партнера взяла фіксовані 40 гривень, для нічної надбавки — 50 %. Чи витримає код ще одну зміну цих чисел? Ось як це виглядало б зі старими розгалуженнями.

```python
def cost(kind, km):
    if kind == "per_km":
        return round(km * 12)
    elif kind == "partner":
        return 40
    elif kind == "per_km_night":
        return round(km * 12 * 1.5)
    elif kind == "partner_night":
        return 60
    raise ValueError(kind)


print(cost("per_km_night", 7.5), cost("partner_night", 7.5))
tariffs, surcharges = 4, 3
print("гілок для всіх поєднань:", tariffs * surcharges)
```

```text
135 60
гілок для всіх поєднань: 12
```

> 🤔 **Як думаєш:** чому «партнерський уночі» довелося порахувати на папері й записати як 60? Що мав би отримати нічний тариф, щоб порахувати це сам?

Інший тариф. Якщо кожен тариф є річчю з однаковим методом `cost`, його можна передати замовленню, підмінити й навіть загорнути в інший.

## Тариф, який можна передати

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

Взаємозамінні способи зробити те саме звуться **стратегіями**. Замовлення не питає, який це тариф. Воно просить порахувати.

## Стратегія чи стан

**State чи Strategy?** Структура однакова: контекст делегує об'єкту. Але **Strategy обирає клієнт** і вона не знає про інші стратегії, а **стан змінює себе сам** (`order.state = Cooking()`) і знає, куди переходити.

## Стратегія: ролі й схема

| Картка | |
|---|---|
| **Намір** | Родина взаємозамінних алгоритмів за одним інтерфейсом; алгоритм обирають і міняють під час роботи |
| **Задача в «Смачно + Таксі»** | Та сама задача з розділу [«Патерни проєктування: що це простими словами, 23 патерни GoF»](../foundations/what_is_a_pattern.md): вартість доставки за відстанню, фіксована для партнерів, з нічною надбавкою. Новий тариф не повинен чіпати код замовлення |
| **Учасники** | `Context` (замовлення: тримає стратегію і делегує їй розрахунок); `Strategy` (інтерфейс `cost(km)`); `ConcreteStrategy` (тариф) |
| **Коли брати** | кілька варіантів одного алгоритму, обраних за налаштуванням чи даними; `if/elif`, що обирає формулу |
| **Коли не брати** | варіант один — не вигадуй інтерфейс заздалегідь |
| **Пітонічно** | **функція як аргумент**: `key=` у `sorted`, `min`, `max` — це Strategy |
| **Шар** | сутності (правила) |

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

**Зміни одну вимогу.** Тариф має залежати ще й від погоди, яку знає чужий сервіс. Передати погоду в `cost`, у конструктор чи питати сервіс усередині?

**Далі.** Стратегія замінює весь спосіб. А якщо спільний порядок кроків, а різні лише деталі: [шаблонний метод](template_method.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Стан (State) на Python: скінченний автомат](state.md) · [Патерн Шаблонний метод (Template Method) на Python: приклад](template_method.md) · [Функція замість класу в Python: Callable, partial, замикання](../foundations/functions_instead_of_classes.md)
- **Python Fundamentals:** [Патерн: стратегія — способи оплати і знижки](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_strategy/)
- **Документація Python:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol) · [функціональне програмування](https://docs.python.org/3/howto/functional.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/strategy)
