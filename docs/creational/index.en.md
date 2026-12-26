---
title: "Creational patterns and Simple Factory in Python"
description: "Creational design patterns in Python: what they solve, where to start and how a Simple Factory with a dictionary works."
---

# Creational patterns and Simple Factory in Python

The dispatch office chooses a vehicle for a delivery:

```python
def deliver(order_km):
    if order_km <= 3:
        transport = "bicycle"
    elif order_km <= 15:
        transport = "car"
    else:
        transport = "truck"
    return f"{order_km} km: {transport}"


print(deliver(2), "|", deliver(9))
```

```text
2 km: bicycle | 9 km: car
```

> 🤔 **Predict first:** the same choice is also needed in the price calculation and in the report. What happens when the limit of "3 km" becomes "4 km"?

While there is only one such `if`, all is well. But when the same choice is repeated in the price calculation, in the report and in the notification, every new kind of vehicle means edits in all of these places. Creational patterns gather the creation of objects in one place.

**The shared idea:** the code that *uses* an object should not have to know *how* the object is created or *which exact class* it belongs to. Then you add a new class in one place, not in every `if` across the project.

## Idiom: Simple Factory

This is not a GoF pattern, but it is the most common first step: **one function that knows what to create**. Head First starts with exactly this idiom.

```python
class Bike:
    speed = 15

    def describe(self):
        return f"bicycle, {self.speed} km/h"


class Car:
    speed = 40

    def describe(self):
        return f"car, {self.speed} km/h"


TRANSPORTS = {"bike": Bike, "car": Car}       # registry: name → class


def make_transport(kind):                     # simple factory
    try:
        return TRANSPORTS[kind]()
    except KeyError:
        raise ValueError(f"unknown transport: {kind}") from None


print(make_transport("bike").describe())
print(make_transport("car").describe())
```

```text
bicycle, 15 km/h
car, 40 km/h
```

A new vehicle is one line in the dictionary. In Python, a simple factory with a registry dictionary covers most of the tasks for which people write a Factory Method in Java.

## Check your understanding

<details markdown="1">
<summary>Why is a dictionary <code>name → class</code> better than a chain of <code>if</code>?</summary>

A new vehicle becomes a new line of data, and the code of the choice does not change. Besides, you can print a dictionary, check it in a test and extend it from another module.

</details>

<details markdown="1">
<summary>When is a simple factory no longer enough?</summary>

When a shared algorithm grows around the creation, when things must fit together, or when an object is put together gradually.

</details>

<details markdown="1">
<summary>Should every constructor call be hidden behind a factory?</summary>

No. If there is one class and no choice, <code>Order(...)</code> is more honest and shorter.

</details>

**What comes next.** Let us start with the case when there is a shared calculation around the creation: [factory method](factory_method.md).

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method pattern in Python](factory_method.md) · [Abstract Factory pattern in Python](abstract_factory.md) · [Creational patterns compared: which one to choose](comparison.md)
- **Python Fundamentals:** [Function factory — configure a discount](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_factory/)
