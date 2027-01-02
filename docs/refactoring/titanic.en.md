---
title: "Specification Pattern in Python: Filters You Can Combine"
description: "The Specification pattern in Python: conditions combined with &, | and ~ on Titanic data. Refactoring copied filters step by step."
---

# Specification Pattern in Python: Filters You Can Combine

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

There are two numbers. A colleague asks for a third: "And the children?" Anna copies the block and changes the condition.

```python
try:
    kids = [p for p in passengers if p.age < 12]
    print("children:", sum(p.survived for p in kids) / len(kids))
except TypeError as error:
    print("TypeError:", error)
```

```text
TypeError: '<' not supported between instances of 'NoneType' and 'int'
```

> 🤔 **Predict first:** one passenger has no age. It is easy to add a check here. And in the next copied block, where the age appears again?

Anna compared passenger IDs in the two samples.

“One report made the passenger with missing age an adult. Another lost them. Where can I fix ‘child’ once for both?”

> Can two familiar conditions answer a question about children in third class?

“I’ll define the age rule once and combine it with the class rule. I’ll check missing ages separately before computing a proportion.”

**In short.** Specification turns a condition into an object that can be combined with `&`, `|` and `~`. A rule such as “a child” is described once, and a complex filter is built from ready parts. When there are only two questions, a plain filter is shorter.

The pain: the parsing of a row lives outside the class; each new question ("children under 12 in class 3") is one more copied block "filter → compute the share". Together, these patterns remove both pains:

| Pain | Pattern | What we do |
|---|---|---|
| a row is parsed outside the class | **Factory Method** (an alternative constructor) | `Passenger.from_row(dict)`, a `@classmethod` |
| the file is read into memory as a whole | **Iterator** (a generator) | `read_passengers(lines)` gives passengers one by one |
| copied filters | **Specification** (a small **Interpreter** / Composite) | condition objects that combine through `&`, `\|`, `~` |
| different metrics | **Strategy** | a metric function as a parameter of the report |

## A condition you can combine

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

> 🤔 **Predict first:** `woman | child` joins two conditions. How many people are in this group if there are three women and the only child is also a girl?

```text
women: survival = 1.0 (n=3)
class 1: survival = 0.5 (n=2)
women or children: survival = 1.0 (n=3)
not women and not class 1: avg_fare = 7.65 (n=2)
```

<details markdown="1">
<summary>Check yourself</summary>

Three. `or` does not count a person twice: the condition is checked once for each passenger.

</details>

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

## Check your understanding

<details markdown="1">
<summary>Why <code>&amp;</code>, <code>|</code> and <code>~</code> here, and not <code>and</code>, <code>or</code> and <code>not</code>?</summary>

The operators `and`, `or`, `not` cannot be redefined. A class can describe only `__and__`, `__or__` and `__invert__`. Pandas does the same.

</details>

<details markdown="1">
<summary>What happens in <code>survival</code> if the group is empty?</summary>

A `ZeroDivisionError`. The metric has to decide what to return for zero people, for example `None`.

</details>

<details markdown="1">
<summary>When is this flexibility too much?</summary>

When there are two questions and no new ones will come. Then the first version is shorter and easier to read.

</details>

**Change one requirement.** Now we are interested in passengers over 60, or those whose age is unknown. Build the condition from ready parts. Which part is missing?

**What comes next.** Both examples started from pain. How to notice it before the code breaks: [clean code](../choosing/clean_code.md).

<!-- links -->

## Related pages and links

- **In this book:** [Refactoring Python Code to Patterns: Step-by-Step Example](smachno_taxi.md) · [Composition over Inheritance in Python: a Car Example](cars.md)
- **Python Fundamentals:** [Titanic lab — from a row to a passenger](https://nikoriak.dev/python-fundamentals/en/05_oop/02_classes_titanic_lab/) · [Passenger objects and a manifest](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/titanic_uml_classes/)
