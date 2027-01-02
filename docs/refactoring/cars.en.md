---
title: "Composition over Inheritance in Python: a Car Example"
description: "Composition over inheritance in Python: refactoring car classes so that the engine becomes a separate object, with a descriptor, Strategy, Adapter."
---

# Composition over Inheritance in Python: a Car Example

In the chapters [Cars as objects](https://nikoriak.dev/python-fundamentals/en/05_oop/06_cars_lab/) and [Descriptors](https://nikoriak.dev/python-fundamentals/en/05_oop/08_descriptors_lab/) the class `Car` from the `mpg` dataset went all the way from `set_mpg()` to the descriptor `PositiveNumber`, and polymorphism was shown with subclasses for each type of engine. A shortened version:

```python
class Car:
    def __init__(self, name, mpg, weight, origin):
        if mpg <= 0:
            raise ValueError("mpg must be > 0")
        self.name, self._mpg, self.weight, self.origin = name, mpg, weight, origin

    def __lt__(self, other):
        return self.efficiency() < other.efficiency()


class GasolineCar(Car):
    def efficiency(self):
        return round(self._mpg * 1.0, 2)


class DieselCar(Car):
    def efficiency(self):
        return round(self._mpg * 1.2, 2)


class ElectricCar(Car):
    def efficiency(self):
        return round(self._mpg * 2.5, 2)


class CarFleet:
    def __init__(self, cars):
        self.cars = list(cars)

    def most_efficient(self):
        return max(self.cars)


fleet = CarFleet([GasolineCar("ford torino", 17.0, 3449, "usa"),
                  DieselCar("vw rabbit", 29.0, 1937, "europe"),
                  ElectricCar("nissan leaf", 30.0, 3300, "japan")])
for car in fleet.cars:
    print(car.name, car.efficiency())
print("most efficient:", fleet.most_efficient().name)
```

```text
ford torino 17.0
vw rabbit 34.8
nissan leaf 75.0
most efficient: nissan leaf
```

The code works. Then the car fleet of "Smachno + Taxi" arrives.

New requirements from the "Smachno + Taxi" car fleet:

1. a hybrid (×1.7), and a car can **change its engine** after a refit (gasoline → gas);
2. Europe counts **liters per 100 km**, but the dataset gives miles per gallon;
3. the fleet must be sorted by efficiency, by weight or by origin;
4. go through the fleet with `for` and filter it without copying lists.

Anna starts with the first requirement: a new engine, so a new subclass. `ford torino` was refitted as a hybrid, and she creates it again.

```python
class HybridCar(Car):
    def efficiency(self):
        return round(self._mpg * 1.7, 2)


torino = fleet.cars[0]
# collected over a year
torino.trips = 120
refitted = HybridCar(torino.name, torino._mpg, torino.weight, torino.origin)

print("the same car:", refitted is torino)
print("the trips are kept:", hasattr(refitted, "trips"))
print("still in the fleet:", type(fleet.cars[0]).__name__)
```

```text
the same car: False
the trips are kept: False
still in the fleet: GasolineCar
```

> 🤔 **Predict first:** the workshop replaced one part, and the program made us buy a new car. What in the class `GasolineCar` is really a separate thing?

Anna checked which car the old reference now pointed to.

“If I create a new car, where does its history go? Keep the old one and why does it still use the old fuel calculation?”

> What papers would you bring home from the workshop? Has ownership changed?

“I’ll keep the car and replace its engine. I’ll check consumption through the original reference.”

**In short.** If subclasses differ in only one detail, move this detail into a separate object. A car has an engine, it is not an engine, so the engine can be replaced without creating the car again. While the detail does not change, subclasses are fine too.

Try the remaining requests. Which property should vary independently in each case? Compare your prediction with the table.

| Pain | Pattern | What we do |
|---|---|---|
| a subclass for each engine; the engine of an object cannot be replaced | **Strategy** (composition) | `Engine` is a component of the car: `car.engine = HYBRID` |
| mpg ↔ L/100 km all over the code | **Adapter** | `EuroConsumption` gives the familiar interface `liters_per_100km()` |
| `most_efficient()`, `heaviest()`, `lightest()`…: a method for each question | **Strategy** through `key=` | `fleet.best(key=...)` |
| `fleet.cars` is exposed; loops over the inner list | **Iterator** | `__iter__` + a generator filter |
| the check `mpg > 0` in every class | a descriptor: a reusable validation **policy** | `mpg = PositiveNumber()` once |

## The engine as a part, not as a class of car

```python
from dataclasses import dataclass


class PositiveNumber:                              # the descriptor from the chapter on descriptors
    def __set_name__(self, owner, name):
        self.name, self.storage = name, "_" + name

    def __get__(self, instance, owner):
        return self if instance is None else getattr(instance, self.storage)

    def __set__(self, instance, value):
        if value <= 0:
            raise ValueError(f"{self.name} must be > 0, got {value}")
        setattr(instance, self.storage, value)


@dataclass(frozen=True)
class Engine:                                      # Strategy: the engine is a rule
    kind: str
    factor: float

    def efficiency(self, mpg):
        return round(mpg * self.factor, 2)


GASOLINE, DIESEL = Engine("gasoline", 1.0), Engine("diesel", 1.2)
ELECTRIC, HYBRID = Engine("electric", 2.5), Engine("hybrid", 1.7)


class Car:
    mpg = PositiveNumber()
    weight = PositiveNumber()

    def __init__(self, name, mpg, weight, origin, engine):
        self.name, self.mpg, self.weight, self.origin = name, mpg, weight, origin
        self.engine = engine                       # it has an engine, it is not an engine

    def efficiency(self):
        return self.engine.efficiency(self.mpg)


class EuroConsumption:                             # Adapter: mpg → L/100 km
    def __init__(self, car):
        self.car = car

    def liters_per_100km(self):
        return round(235.2 / self.car.efficiency(), 1)


class CarFleet:
    def __init__(self, cars):
        self._cars = list(cars)

    def __iter__(self):                            # Iterator
        return iter(self._cars)

    def where(self, test):                         # a lazy filter: a generator
        return (car for car in self if test(car))

    def best(self, key):                           # Strategy through key=
        return max(self, key=key)


fleet = CarFleet([Car("ford torino", 17.0, 3449, "usa", GASOLINE),
                  Car("vw rabbit", 29.0, 1937, "europe", DIESEL),
                  Car("nissan leaf", 30.0, 3300, "japan", ELECTRIC)])
for car in fleet:
    print(car.name, car.efficiency())
print("most efficient:", fleet.best(key=Car.efficiency).name)

torino = next(fleet.where(lambda c: c.origin == "usa"))
torino.engine = HYBRID                             # refitted: still the same object
print(torino.name, torino.engine.kind, torino.efficiency())
print("L/100 km:", EuroConsumption(torino).liters_per_100km())
print("heaviest:", fleet.best(key=lambda c: c.weight).name)
try:
    torino.mpg = -5
except ValueError as error:
    print("ValueError:", error)
```

> 🤔 **Predict first:** the consumption of a hybrid is calculated through `efficiency()`. Do you have to change `EuroConsumption` when the car gets another engine?

```text
ford torino 17.0
vw rabbit 34.8
nissan leaf 75.0
most efficient: nissan leaf
ford torino hybrid 28.9
L/100 km: 8.1
heaviest: ford torino
ValueError: mpg must be > 0, got -5
```

<details markdown="1">
<summary>Check yourself</summary>

No. The adapter asks the car, and the car asks its engine. That is why 8.1 l came out by itself.

</details>

The first four lines match the starting code. The hybrid appeared as one line, `HYBRID = Engine("hybrid", 1.7)`, without a separate class `HybridCar`. Compare: in the starting code `ford torino` is a `GasolineCar` for as long as it exists, because replacing the class of a living object is not something you do in normal code, but an engine strategy is easy to replace.

```mermaid
classDiagram
    direction LR
    class Car {
        +str name
        +PositiveNumber mpg$
        +PositiveNumber weight$
        +Engine engine
        +efficiency() float
    }
    class Engine {
        <<frozen>>
        +str kind
        +float factor
        +efficiency(mpg) float
    }
    class CarFleet {
        -list _cars
        +__iter__() Iterator
        +where(test) Iterator
        +best(key) Car
    }
    class EuroConsumption {
        -Car car
        +liters_per_100km() float
    }
    class PositiveNumber {
        <<descriptor>>
        +__get__()
        +__set__()
    }
    Car o-- Engine : Strategy
    CarFleet o-- "0..*" Car : Iterator
    EuroConsumption --> Car : Adapter
    Car ..> PositiveNumber : validation
```

## Check your understanding

<details markdown="1">
<summary>Why is <code>Engine</code> immutable (<code>frozen</code>)?</summary>

All the hybrids of the fleet share one object, `HYBRID`. If it could be changed, editing one car would change them all.

</details>

<details markdown="1">
<summary>Why have <code>best(key=...)</code> if there is <code>max(fleet, key=...)</code>?</summary>

There is almost no reason: thanks to `__iter__` the built-in `max` works too. The method pays off when it gets a rule of the fleet, for example "without the written-off cars".

</details>

<details markdown="1">
<summary>Was the starting code bad?</summary>

No. While nobody changes an engine, the subclasses are easy to read. They became a flaw together with the new requirement.

</details>

Try it yourself: the state of a car (in service → at maintenance → under repair → written off) as State; notifications to the dispatch office and the accounting department when a car goes to maintenance as Observer; a fleet report in CSV and in PDF as Strategy exporters.

**What comes next.** Here the refactoring fitted into one step. And when there are five requirements and the service is bigger: [the delivery service, step by step](smachno_taxi.md).

**Try another case.** A bicycle changes riders and gets a new battery. Which references change and which ID still retrieves its entire repair history?

<!-- links -->

## Related pages and links

- **In this book:** [Refactoring Python Code to Patterns: Step-by-Step Example](smachno_taxi.md) · [Specification Pattern in Python: Filters You Can Combine](titanic.md)
- **Python Fundamentals:** [Cars lab — protect a measurement](https://nikoriak.dev/python-fundamentals/en/05_oop/06_cars_lab/) · [Cars lab — from a property to a descriptor](https://nikoriak.dev/python-fundamentals/en/05_oop/08_descriptors_lab/)
- **Python documentation:** [descriptor guide](https://docs.python.org/3/howto/descriptor.html)
