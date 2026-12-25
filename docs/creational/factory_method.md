---
title: "Фабричний метод (Factory Method) на Python"
description: "Патерн Factory Method на Python: задача, UML, класичний код, пітонічна версія і коли він не потрібен."
---

# Фабричний метод (Factory Method) на Python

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
    D-->>C: "велосипед: 6 км за 24 хв"
    deactivate D
```

```python
from abc import ABC, abstractmethod


class Bike:
    name, speed = "велосипед", 15


class Car:
    name, speed = "авто", 40


class Delivery(ABC):
    def plan(self, km):                       # загальний алгоритм — однаковий
        transport = self.create_transport()   # фабричний метод
        minutes = round(km / transport.speed * 60)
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
велосипед: 6 км за 24 хв
авто: 6 км за 9 хв
```

<details markdown="1">
<summary>Перевір себе</summary>

`self` тут — об'єкт підкласу. `self.create_transport()` викликає метод `BikeDelivery` або `CityDelivery`, і транспорт обирає саме підклас.

</details>

`plan` не знає жодного конкретного класу транспорту. Додати самокат — новий підклас `ScooterDelivery`, без правок у `Delivery`.

**Пітонічно** — та сама гнучкість без ієрархії служб:

```python
class Bike:
    name, speed = "велосипед", 15


class Delivery:
    def __init__(self, transport_factory):    # клас — теж «фабрика»
        self.transport_factory = transport_factory

    def plan(self, km):
        transport = self.transport_factory()
        return f"{transport.name}: {round(km / transport.speed * 60)} хв"


print(Delivery(Bike).plan(6))
```

```text
велосипед: 24 хв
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

<!-- links -->

## Далі за темою

- **У цій книзі:** [Породжувальні патерни і проста фабрика](index.md) · [Абстрактна фабрика (Abstract Factory) на Python](abstract_factory.md) · [Шаблонний метод (Template Method) на Python](../behavioral/template_method.md)
- **Python Fundamentals:** [Патерн: фабричний метод — Order.from_line](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_factory_method/) · [Патерн 2: Function Factory (Фабрика функцій)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_factory/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/factory-method)
