---
title: "Factory Method Pattern in Python: Example and UML"
description: "The Factory Method pattern in Python: a delivery example, UML, the classic code, a shorter version and when you do not need it."
---

# Factory Method Pattern in Python: Example and UML

## Wednesday afternoon. Where does the stamp go? { #partner }

[Box B7 was finally on its way.](index.md#labels) Over lunch Solomiia sent Anna an exercise from a partner’s printing manual.

“You said one function would do. Can you show me where it goes here?”

“Sure. Where do they take the batch ID?”

In the exercise the partner supplied a program that checked the ID, created a label and added a page number. You could plug in a subclass of your own. The program itself was off limits.

“I’ll pass in our function, like I passed in the door measurement yesterday.”

Where Anna expected another argument she found just `run(batch)`.

“I’ll write my own `run`, then. Three lines of work.”

Solomiia quietly handed her a blank slip. Anna wrote VAN on it and reached for the stamp.

“Where’s the batch ID?” Solomiia asked.

Anna stopped. She’d left out the check.

“So much for three lines. Copy the whole thing and I’ll have to track every change they make in the next version. Keep their procedure and how will it ever get hold of my label?”

> Imagine you can stop time just once during printing. At what instant would you hand over your stamp?

Solomiia laid out three slips. “Check the ID.” “Get a label.” “Add the page number.” She turned the middle one face down.

“What’s on their second line?”

“`self.create_label()`. Hang on. Who’s `self` at that point?”

Anna wrote “My version” on the middle slip. She slid the other two back to Solomiia.

“If I run their procedure on my object, that’s the very object it’ll ask for a label. I can answer just that one question. And if the ID is blank, I won’t even get asked.”

That’s **Factory Method**. The base class decides when an object is needed. A subclass overrides the method that creates it. Here `PrintJob` stands in for the partner’s code. Run this example on its own.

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

**Challenge Anna’s prediction.** Add `print("created")` at the start of `VanJob.create_label`. How many times will you see it across the three calls? Add a shelf subclass. Does it reject an empty ID without a check of its own?

“Shall we change our morning version too?” Solomiia asked.

“Who’s stopping us from passing a function there? At this rate I’ll build a whole printing works just to get one stamp.”

**Try another setting.** A photo lab controls its own processing software and can pass in a function to create a frame. A museum’s software fixes the sequence and lets you override one method to create the frame. Where would you keep the function? What change would make you reconsider?

## From Anna’s old notebook. Where did the five minutes go?

Smachno delivered by bicycle and car. Anna’s notebook still held two functions and Iryna’s request to allow five minutes for the handover. Work out the times for six kilometres yourself first. Did both couriers get those five minutes?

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
        minutes = round(km / transport.speed * 60) + 5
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
bicycle: 6 km in 29 min
car: 6 km in 14 min
```

<details markdown="1">
<summary>Check yourself</summary>

Here `self` is an object of a subclass. `self.create_transport()` calls the method of `BikeDelivery` or `CityDelivery`, so the subclass chooses the transport.

</details>

`plan` does not know a single concrete vehicle class. To add a scooter, you write a new subclass `ScooterDelivery` and change nothing in `Delivery`.

The method `create_transport`, which every subclass defines in its own way, is called a **factory method**. Iryna's five minutes are now added once, in `plan`.

## Do you need the subclasses

> 🤔 **Predict first:** every subclass has one method, and all it does is create an object. Can you not pass that class directly?

**The Pythonic way** gives the same flexibility without a hierarchy of services:

```python
class Bike:
    name, speed = "bicycle", 15


class Delivery:
    def __init__(self, transport_factory):    # a class is a "factory" too
        self.transport_factory = transport_factory

    def plan(self, km):
        transport = self.transport_factory()
        return f"{transport.name}: {round(km / transport.speed * 60) + 5} min"


print(Delivery(Bike).plan(6))
```

```text
bicycle: 29 min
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
    D-->>C: "bicycle: 6 km in 29 min"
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
