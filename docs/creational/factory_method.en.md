---
title: "Factory Method Pattern in Python: Example and UML"
description: "The Factory Method pattern in Python: a delivery example, UML, the classic code, a shorter version and when you do not need it."
---

# Factory Method Pattern in Python: Example and UML

**In short.** A factory method is a method that creates an object and that a subclass can override. The shared algorithm stays in the base class, and the child decides which object to create. In Python it is often enough to pass a class as a parameter.

"Smachno" delivers food by bicycle and by car. The time is counted almost the same way, so Anna wrote two similar functions. Then Iryna asked: "Add five minutes, so that the courier has time to hand the order over."

```python
def plan_bike(km):
    return f"bicycle: {km} km in {round(km / 15 * 60)} min"


def plan_city(km):
    return f"car: {km} km in {round(km / 40 * 60) + 5} min"


print(plan_bike(6))
print(plan_city(6))
```

```text
bicycle: 6 km in 24 min
car: 6 km in 14 min
```

> 🤔 **Predict first:** everybody needs the five minutes, but only the car got them. What is the same in these two functions, and what is really different?

The calculation is the same. Only the transport is different. So the calculation should live in one place and **not know** which transport it will get. Somebody else has to create it.

## One calculation, and the subclass creates the transport

```python
from abc import ABC, abstractmethod


class Bike:
    name, speed = "bicycle", 15


class Car:
    name, speed = "car", 40


class Delivery(ABC):
    def plan(self, km):                       # the shared algorithm, the same for all
        transport = self.create_transport()   # factory method
        minutes = round(km / transport.speed * 60)
        return f"{transport.name}: {km} km in {minutes} min"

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

> 🤔 **Predict first:** the method `plan` mentions neither `Bike` nor `Car`. How does it learn which transport to use?

```text
bicycle: 6 km in 24 min
car: 6 km in 9 min
```

<details markdown="1">
<summary>Check yourself</summary>

Here `self` is an object of a subclass. `self.create_transport()` calls the method of `BikeDelivery` or `CityDelivery`, so the subclass chooses the transport.

</details>

`plan` does not know a single concrete vehicle class. To add a scooter, you write a new subclass `ScooterDelivery` and change nothing in `Delivery`.

The method `create_transport`, which every subclass defines in its own way, is called a **factory method**. Iryna's five minutes are now added once, in `plan`.

## Do you need the subclasses

> 🤔 **Predict first:** every subclass has one method, and all it does is return a class. Can you not pass that class directly?

**The Pythonic way** gives the same flexibility without a hierarchy of services:

```python
class Bike:
    name, speed = "bicycle", 15


class Delivery:
    def __init__(self, transport_factory):    # a class is a "factory" too
        self.transport_factory = transport_factory

    def plan(self, km):
        transport = self.transport_factory()
        return f"{transport.name}: {round(km / transport.speed * 60)} min"


print(Delivery(Bike).plan(6))
```

```text
bicycle: 24 min
```

## Factory Method: roles and diagram

| Card | |
|---|---|
| **Intent** | The parent class decides *when* to create an object, and the subclasses decide *which one* |
| **Task in "Smachno + Taxi"** | All delivery services handle an order in the same way (find a vehicle → calculate the time), but the Bike service uses a bicycle and the City service uses a car |
| **Participants** | `Creator` (the service: the shared algorithm + the abstract `create_transport`); `ConcreteCreator` (a particular service); `Product` (the vehicle interface); `ConcreteProduct` (bicycle, car) |
| **When to use it** | the overall algorithm is the same, and only the class of one object inside it differs; a library provides a base class, and its user plugs in their own products |
| **When not to use it** | choosing the class is simply "name → class": a simple factory with a registry is shorter |
| **The Pythonic way** | pass a class or a factory function as a parameter: `Delivery(transport_factory=Bike)` |

**The canonical GoF structure**, with the roles named as in the books:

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
    Creator ..> Product : works with
    ConcreteCreator ..> ConcreteProduct : creates
```

**In "Smachno + Taxi":**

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
    Delivery ..> Transport : uses
    BikeDelivery ..> Bike : creates
    CityDelivery ..> Car : creates
```

```mermaid
sequenceDiagram
    participant C as Client code
    participant D as BikeDelivery
    participant B as Bike
    C->>D: plan(6)
    activate D
    D->>D: create_transport()
    D->>B: Bike()
    B-->>D: bicycle
    D-->>C: "bicycle: 6 km in 24 min"
    deactivate D
```

## Check your understanding

<details markdown="1">
<summary>The service has bought scooters. Which classes appear, and which one does not change?</summary>

`Scooter` and `ScooterDelivery` appear. The base class `Delivery` with its time calculation stays as it was.

</details>

<details markdown="1">
<summary>What happens if you write <code>Delivery()</code> in the first example?</summary>

`TypeError`: the class still has the abstract method `create_transport`. Python does not let you create a service that does not know its transport.

</details>

<details markdown="1">
<summary>When is it enough to pass a class as a parameter?</summary>

When the services differ only in the transport. Separate subclasses pay off if each service also has behaviour of its own.

</details>

**Change one requirement.** A bicycle also needs a backpack and a car needs a box, and they must not be mixed up. How many factory methods will the service have?

**What comes next.** When there are several things that must fit together, an [abstract factory](abstract_factory.md) creates them.

<!-- links -->

## Related pages and links

- **In this book:** [Creational Patterns in Python and the Simple Factory](index.md) · [Abstract Factory Pattern in Python: Example and UML](abstract_factory.md) · [Template Method Pattern in Python: Example and UML](../behavioral/template_method.md)
- **Python Fundamentals:** [Factory method — construct an order from text](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_factory_method/) · [Function factory — configure a discount](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_factory/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/factory-method)
