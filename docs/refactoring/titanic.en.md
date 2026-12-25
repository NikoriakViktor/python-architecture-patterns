---
title: "Refactoring to patterns: the Titanic analysis"
description: "A second refactoring example in Python: the classes for Titanic passengers and the patterns that simplify the analysis."
---

# Refactoring to patterns: the Titanic analysis

In the chapter [OOP on real data: the Titanic passengers](https://nikoriak.dev/python-fundamentals/en/05_oop/02_classes_titanic_lab/) the class `Passenger` was built from the rows of a table and used to analyze survival. A typical result of the first attempt:

```python
ROWS = """sex,age,pclass,fare,survived
male,22,3,7.25,0
female,38,1,71.28,1
female,26,3,7.92,1
male,35,1,53.10,0
male,,3,8.05,0
female,4,2,16.70,1"""


class Passenger:
    def __init__(self, sex, age, pclass, fare, survived):
        self.sex, self.age, self.pclass = sex, age, pclass
        self.fare, self.survived = fare, survived


passengers = []
for line in ROWS.splitlines()[1:]:                  # parsing, filtering and reporting are mixed
    sex, age, pclass, fare, survived = line.split(",")
    passengers.append(Passenger(sex, float(age) if age else None, int(pclass),
                                float(fare), survived == "1"))

women = [p for p in passengers if p.sex == "female"]
print("women:", sum(p.survived for p in women) / len(women))
first = [p for p in passengers if p.pclass == 1]
print("class 1:", sum(p.survived for p in first) / len(first))
```

```text
women: 1.0
class 1: 0.5
```

The pain: the parsing of a row lives outside the class; each new question ("children under 12 in class 3") is one more copied block "filter → compute the share". Together, these patterns remove both pains:

| Pain | Pattern | What we do |
|---|---|---|
| a row is parsed outside the class | **Factory Method** (an alternative constructor) | `Passenger.from_row(dict)`, a `@classmethod` |
| the file is read into memory as a whole | **Iterator** (a generator) | `read_passengers(lines)` gives passengers one by one |
| copied filters | **Specification** (a small **Interpreter** / Composite) | condition objects that combine through `&`, `\|`, `~` |
| different metrics | **Strategy** | a metric function as a parameter of the report |

```python
import csv
from dataclasses import dataclass

ROWS = """sex,age,pclass,fare,survived
male,22,3,7.25,0
female,38,1,71.28,1
female,26,3,7.92,1
male,35,1,53.10,0
male,,3,8.05,0
female,4,2,16.70,1"""


@dataclass(frozen=True)
class Passenger:
    sex: str
    age: float | None
    pclass: int
    fare: float
    survived: bool

    @classmethod
    def from_row(cls, row):                          # Factory Method
        return cls(row["sex"], float(row["age"]) if row["age"] else None,
                   int(row["pclass"]), float(row["fare"]), row["survived"] == "1")


def read_passengers(lines):                          # Iterator: a lazy generator
    for row in csv.DictReader(lines):
        yield Passenger.from_row(row)


class Spec:                                          # Specification
    def __init__(self, test, name):
        self.test, self.name = test, name

    def __call__(self, p):
        return self.test(p)

    def __and__(self, other):
        return Spec(lambda p: self(p) and other(p), f"{self.name} and {other.name}")

    def __or__(self, other):
        return Spec(lambda p: self(p) or other(p), f"{self.name} or {other.name}")

    def __invert__(self):
        return Spec(lambda p: not self(p), f"not {self.name}")


woman = Spec(lambda p: p.sex == "female", "women")
child = Spec(lambda p: p.age is not None and p.age < 12, "children")
first = Spec(lambda p: p.pclass == 1, "class 1")


def survival(group):                                 # strategies: metrics
    return round(sum(p.survived for p in group) / len(group), 2)


def avg_fare(group):
    return round(sum(p.fare for p in group) / len(group), 2)


def report(passengers, spec, metric=survival):
    group = [p for p in passengers if spec(p)]
    return f"{spec.name}: {metric.__name__} = {metric(group)} (n={len(group)})"


people = list(read_passengers(ROWS.splitlines()))
print(report(people, woman))
print(report(people, first))
print(report(people, woman | child))
print(report(people, ~woman & ~first, avg_fare))
```

```text
women: survival = 1.0 (n=3)
class 1: survival = 0.5 (n=2)
women or children: survival = 1.0 (n=3)
not women and not class 1: avg_fare = 7.65 (n=2)
```

The first two numbers match the starting code. A new question is now **one expression** made of specifications, not a copied block.

```mermaid
classDiagram
    direction LR
    class Passenger {
        <<dataclass frozen>>
        +str sex
        +float age
        +int pclass
        +bool survived
        +from_row(row)$ Passenger
    }
    class Spec {
        +test
        +str name
        +__call__(p) bool
        +__and__(other) Spec
        +__or__(other) Spec
        +__invert__() Spec
    }
    class report {
        <<function>>
    }
    report ..> Spec
    report ..> Passenger
    report ..> metric : Strategy
    Spec o-- Spec : combined from
```

<!-- links -->

## Related pages and links

- **In this book:** [Refactoring to patterns in Python, step by step](smachno_taxi.md) · [Refactoring to patterns: car classes](cars.md)
- **Python Fundamentals:** [Titanic lab — from a row to a passenger](https://nikoriak.dev/python-fundamentals/en/05_oop/02_classes_titanic_lab/) · [Passenger objects and a manifest](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/titanic_uml_classes/)
