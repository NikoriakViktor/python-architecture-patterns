---
title: "Патерн Фабричний метод (Factory Method) на Python: приклад"
description: "Патерн Фабричний метод (Factory Method) на Python: приклад із доставкою, UML, класичний код, коротша версія і коли він не потрібен."
---

# Патерн Фабричний метод (Factory Method) на Python: приклад

## Середа після обіду. Де поставити штамп? { #partner }

[Коробка B7 нарешті поїхала.](index.md#labels) За обідом Соломія скинула Анні вправу з інструкції до партнерської системи друку.

— Ти казала, що нам вистачить функції. А покажеш, куди її тут вставити?

— Зараз. Де вони приймають номер партії?

У вправі партнер уже постачав програму. Вона перевіряла номер, створювала наліпку, додавала номер сторінки. Партнер дозволяв підключити власний підклас. Змінювати саму програму було не можна.

— Передам нашу функцію, як учора передавала замір дверей.

У місці, де Анна сподівалася побачити ще один аргумент, стояло тільки `run(batch)`.

— Тоді напишу свій `run`. Там роботи на три рядки.

Соломія мовчки подала їй порожній клаптик паперу. Анна написала на ньому «МАШИНА» і вже потяглася за штампом.

— А де номер партії? — спитала Соломія.

Анна завмерла. У власному варіанті вона пропустила перевірку.

— От тобі й три рядки. Перепишу все — доведеться ще й стежити, що вони змінять у наступній версії. Залишу їхній порядок — звідки він візьме мою наліпку?

> Уяви, що під час друку можна зупинити час лише один раз. У яку мить ти простягнеш свій штамп?

Соломія розклала три клаптики. «Перевірити номер». «Взяти наліпку». «Додати номер сторінки». Середній перевернула.

— А що там у них на другому рядку?

— `self.create_label()`. Зачекай. А хто в цю мить `self`?

Анна підписала середній клаптик «Мій варіант». Решту двох посунула назад до Соломії.

— Якщо запускаю їхню процедуру на своєму об’єкті, вона ж у нього й запитає, яку наліпку створити. Я можу відповісти на одне питання. І коли на вході порожньо, до мене воно навіть не дійде.

Це **Фабричний метод (Factory Method)**. Базовий клас визначає, коли потрібен об’єкт. Підклас перевизначає метод, що його створює. У вправі `PrintJob` зображає партнерський код. Запускай окремо.

```python
class PrintJob:
    def run(self, batch):
        if not batch.strip():
            raise ValueError("missing batch")
        label = self.create_label()
        return label.render(batch.strip()) + " | 1/1"

    def create_label(self):
        raise NotImplementedError


class VanLabel:
    def render(self, batch):
        return f"VAN {batch}"


class VanJob(PrintJob):
    def create_label(self):
        return VanLabel()


first = VanJob().run(" B7 ")
assert first == "VAN B7 | 1/1"
try:
    VanJob().run(" ")
except ValueError:
    print("rejected")
else:
    raise AssertionError("blank batch accepted")
print(VanJob().run("B7"))
```

```text
rejected
VAN B7 | 1/1
```

**Спробуй зламати здогадку Анни.** Постав `print("created")` на початку `VanJob.create_label`. Скільки разів побачиш напис за три виклики? Додай підклас для стелажа й перевір, чи він відхиляє порожній номер без власної перевірки.

— Тоді й наш ранковий друк переробимо? — спитала Соломія.

— А хто в нас забороняє передати функцію? Я заради одного штампа ще й друкарню собі збудую.

**Перенеси рішення.** Фотолабораторія сама керує програмою проявлення й може передати функцію створення рамки. У музейній програмі порядок дій фіксований, а для рамки дозволено перевизначити один метод. Де ти залишиш функцію? Яка зміна умов змусить тебе передумати?

## Зі старого зошита Анни. Куди зникли п’ять хвилин?

У «Смачно» возили їжу велосипедом і машиною. У зошиті збереглися дві функції й прохання Ірини додати п’ять хвилин на передачу замовлення. Для шести кілометрів спочатку порахуй час самостійно. Перевір, чи обидва кур’єри отримали ці хвилини.

```python
def plan_bike(km):
    return f"велосипед: {km} км за {round(km / 15 * 60)} хв"


def plan_city(km):
    return f"авто: {km} км за {round(km / 40 * 60) + 5} хв"


print(plan_bike(6))
print(plan_city(6))
```

```text
велосипед: 6 км за 24 хв
авто: 6 км за 14 хв
```

> 🤔 **Як думаєш:** п'ять хвилин потрібні всім, а додали їх лише для авто. Що в цих двох функціях однакове, а що справді різне?

Однаковий розрахунок. Різний лише транспорт. Отже, розрахунок має жити в одному місці й **не знати**, який саме транспорт йому дадуть. Хтось інший мусить його створити.

## Розрахунок один, а транспорт створює підклас

```python
from abc import ABC, abstractmethod


class Bike:
    name, speed = "велосипед", 15


class Car:
    name, speed = "авто", 40


class Delivery(ABC):
    def plan(self, km):                       # загальний алгоритм — однаковий
        transport = self.create_transport()   # фабричний метод
        minutes = round(km / transport.speed * 60) + 5
        return f"{transport.name}: {km} км за {minutes} хв"

    @abstractmethod
    def create_transport(self): ...


class BikeDelivery(Delivery):
    def create_transport(self):
        return Bike()


class CityDelivery(Delivery):
    def create_transport(self):
        return Car()


for service in (BikeDelivery(), CityDelivery()):
    print(service.plan(6))
```

> 🤔 **Як думаєш:** у методі `plan` немає ні `Bike`, ні `Car`. Звідки він дізнається, яким транспортом їхати?

```text
велосипед: 6 км за 29 хв
авто: 6 км за 14 хв
```

<details markdown="1">
<summary>Перевір себе</summary>

`self` тут — об'єкт підкласу. `self.create_transport()` викликає метод `BikeDelivery` або `CityDelivery`, і транспорт обирає саме підклас.

</details>

`plan` не знає жодного конкретного класу транспорту. Додати самокат — новий підклас `ScooterDelivery`, без правок у `Delivery`.

Метод `create_transport`, який підклас визначає по-своєму, і зветься **фабричним методом**. П'ять хвилин Ірини тепер дописують один раз, у `plan`.

## Чи потрібні тут підкласи

> 🤔 **Як думаєш:** у кожному підкласі один метод, і той лише створює об’єкт. Чи не можна передати цей клас прямо?

**Пітонічно** — та сама гнучкість без ієрархії служб:

```python
class Bike:
    name, speed = "велосипед", 15


class Delivery:
    def __init__(self, transport_factory):    # клас — теж «фабрика»
        self.transport_factory = transport_factory

    def plan(self, km):
        transport = self.transport_factory()
        return f"{transport.name}: {round(km / transport.speed * 60) + 5} хв"


print(Delivery(Bike).plan(6))
```

```text
велосипед: 29 хв
```

## Фабричний метод: ролі й схема

| Картка | |
|---|---|
| **Намір** | Батьківський клас задає *коли* створити об'єкт, а підкласи вирішують *який* |
| **Задача в «Смачно + Таксі»** | Служби доставки однаково приймають замовлення (знайти транспорт → розрахувати час), але Велодоставка використовує велосипед, а Міська — авто |
| **Учасники** | `Creator` (служба: загальний алгоритм + абстрактний `create_transport`); `ConcreteCreator` (конкретна служба); `Product` (інтерфейс транспорту); `ConcreteProduct` (велосипед, авто) |
| **Коли брати** | загальний алгоритм однаковий, а різниться лише клас одного об'єкта всередині; бібліотека дає базовий клас, а користувач підставляє свої продукти |
| **Коли не брати** | вибір класу — це просто «назва → клас»: проста фабрика з реєстром коротша |
| **Пітонічно** | передати клас чи функцію-фабрику параметром: `Delivery(transport_factory=Bike)` |

**Канонічна структура GoF** — ролі, як їх називають у книгах:

```mermaid
classDiagram
    direction LR
    class Creator {
        <<abstract>>
        +an_operation()
        +factory_method()* Product
    }
    class ConcreteCreator {
        +factory_method() Product
    }
    class Product {
        <<interface>>
        +do_stuff()
    }
    Creator <|-- ConcreteCreator
    Product <|.. ConcreteProduct
    Creator ..> Product : працює з
    ConcreteCreator ..> ConcreteProduct : створює
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    direction LR
    class Delivery {
        <<abstract>>
        +plan(km) str
        +create_transport()* Transport
    }
    class BikeDelivery {
        +create_transport() Transport
    }
    class CityDelivery {
        +create_transport() Transport
    }
    class Transport {
        <<interface>>
        +speed int
        +name str
    }
    Delivery <|-- BikeDelivery
    Delivery <|-- CityDelivery
    Transport <|.. Bike
    Transport <|.. Car
    Delivery ..> Transport : використовує
    BikeDelivery ..> Bike : створює
    CityDelivery ..> Car : створює
```

```mermaid
sequenceDiagram
    participant C as Клієнтський код
    participant D as BikeDelivery
    participant B as Bike
    C->>D: plan(6)
    activate D
    D->>D: create_transport()
    D->>B: Bike()
    B-->>D: велосипед
    D-->>C: "велосипед: 6 км за 29 хв"
    deactivate D
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Служба купила самокати. Які класи з'являться, а який не зміниться?</summary>

З'являться `Scooter` і `ScooterDelivery`. Базовий `Delivery` з його розрахунком часу лишається як був.

</details>

<details markdown="1">
<summary>Що станеться, якщо написати <code>Delivery()</code> у першому прикладі?</summary>

`TypeError`: у класу лишився абстрактний метод `create_transport`. Python не дає створити службу, яка не знає свого транспорту.

</details>

<details markdown="1">
<summary>Коли вистачить передати клас параметром?</summary>

Коли служби різняться лише транспортом. Окремі підкласи виправдані, якщо в кожної служби є ще й своя поведінка.

</details>

**Зміни одну вимогу.** Велосипеду потрібен ще й рюкзак, а машині короб, і плутати їх не можна. Скільки фабричних методів стане в службі?

**Далі.** Коли речей, які мають пасувати одна одній, стає кілька, їх створює [абстрактна фабрика](abstract_factory.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Породжувальні патерни на Python і проста фабрика](index.md) · [Патерн Абстрактна фабрика (Abstract Factory) на Python](abstract_factory.md) · [Патерн Шаблонний метод (Template Method) на Python: приклад](../behavioral/template_method.md)
- **Python Fundamentals:** [Патерн: фабричний метод — Order.from_line](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_factory_method/) · [Патерн 2: Function Factory (Фабрика функцій)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_factory/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/factory-method)
