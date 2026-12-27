---
title: "Template Method Pattern in Python: Example and UML"
description: "The Template Method pattern in Python: a shared order of steps and different details. An abstract class, UML and a function that takes the steps."
---

# Template Method Pattern in Python: Example and UML

**In short.** A template method keeps the order of steps in the base class, and subclasses override the steps themselves. A shared rule changes in one place. A function that takes the steps as arguments does the same without inheritance.

Every evening the restaurant gets a report on dishes, and the dispatch office a report on drivers. Anna copied the second report from the first and changed the data. Then Iryna asked: "If there is no data, say so."

```python
def restaurant_report(rows):
    # Iryna's request
    if not rows:
        return "=== Report ===\nno data"
    return "=== Report ===\n" + ", ".join(f"{d}: {n}" for d, n in rows)


def driver_report(rows):
    best = max(rows, key=lambda r: r[1])
    return f"=== Drivers ===\nmost rides: {best[0]}"


print(restaurant_report([]))
try:
    print(driver_report([]))
except ValueError as error:
    print("ValueError:", error)
```

```text
=== Report ===
no data
ValueError: max() iterable argument is empty
```

> 🤔 **Predict first:** both reports do the same things in the same order: a header, a check, a summary. Which part is shared, and which must each report define for itself?

The order is shared. It is worth writing down once, and each report can fill in the blanks with its own parts.

## The order in the parent, the details in the children

```python
from abc import ABC, abstractmethod


class DailyReport(ABC):
    def run(self):                               # the template method: do not override it
        rows = self.load()
        return f"{self.header()}\n{self.summarize(rows)}"

    @abstractmethod
    def load(self): ...

    @abstractmethod
    def summarize(self, rows): ...

    def header(self):                            # a hook: it has default behavior
        return "=== Daily report ==="


class RestaurantReport(DailyReport):
    def load(self):
        return [("borscht", 14), ("varenyky", 9)]

    def summarize(self, rows):
        return ", ".join(f"{dish}: {n}" for dish, n in rows)


class DriverReport(DailyReport):
    def load(self):
        return [("Taras", 11), ("Maria", 15)]

    def summarize(self, rows):
        best = max(rows, key=lambda r: r[1])
        return f"most rides: {best[0]} ({best[1]})"

    def header(self):
        return "=== Drivers ==="


print(RestaurantReport().run())
print(DriverReport().run())
```

> 🤔 **Predict first:** `RestaurantReport` has no method `header`. Which header does the report get?

```text
=== Daily report ===
borscht: 14, varenyky: 9
=== Drivers ===
most rides: Maria (15)
```

<details markdown="1">
<summary>Check yourself</summary>

The default one from the base class. `header` is a hook: you may change it, but you do not have to.

</details>

The method `run` is the **template method**. The check for empty data is now added there, and it works for every report.

The Hollywood principle: **"don't call us, we'll call you"**. The subclass does not call the base class; the base class calls the steps of the subclass.

## Shorter: a function that takes the steps

If the steps share no data, you do not need a hierarchy. A function keeps the order, and the details are passed to it:

```python
def report(title, load, summarize):
    rows = load()
    body = summarize(rows) if rows else "no data"
    return f"=== {title} ===\n{body}"


print(report("Drivers", load=lambda: [], summarize=lambda rows: max(rows)))
```

```text
=== Drivers ===
no data
```

## Template Method: roles and diagram

| Card | |
|---|---|
| **Intent** | The base class sets the **skeleton of an algorithm**, and subclasses override separate steps without changing their order |
| **Task in "Smachno + Taxi"** | Daily reports for restaurants and for drivers: both "load → calculate → format → send", and only the data and the format differ |
| **Participants** | `AbstractClass` (the template method with the order of the steps; abstract steps; optional "hooks" with default behavior); `ConcreteClass` (implements the steps) |
| **When to use** | several algorithms with the same sequence and different details; frameworks (Django `View.dispatch` → `get`/`post`, `unittest.TestCase` → `setUp`/`test_*`/`tearDown`) |
| **When not to use** | the steps differ a lot: a composition of strategies is more flexible |
| **Pythonic** | a skeleton function that takes the steps as functions; context managers (`with`) are the template "prepare → act → clean up" |
| **Layer** | use cases, frameworks |

```mermaid
classDiagram
    direction LR
    class DailyReport {
        <<abstract>>
        +run() str
        +load()* list
        +summarize(rows)* str
        +header() str
    }
    class RestaurantReport {
        +load() list
        +summarize(rows) str
    }
    class DriverReport {
        +load() list
        +summarize(rows) str
        +header() str
    }
    DailyReport <|-- RestaurantReport
    DailyReport <|-- DriverReport
```

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    R["run()<br>the order never changes"] --> L["load()<br>subclass"]
    L --> S["summarize()<br>subclass"]
    S --> H["header()<br>hook"]
    H --> OUT["report"]

    class R warning
    class L,S step
    class H decision
    class OUT success
```

## Check your understanding

<details markdown="1">
<summary>You forget to write <code>summarize</code>. When does Python tell you?</summary>

When the report is created: `TypeError`, because an abstract method is not implemented. It never gets to `run()`.

</details>

<details markdown="1">
<summary>How do you decide between an abstract step and a hook?</summary>

If there is no sensible default, the step is abstract. If there is one, it is a hook.

</details>

<details markdown="1">
<summary>One report needs the steps in a different order. What do you do?</summary>

Do not override `run`: then nothing is left of the template. Build that report from separate functions.

</details>

**Change one requirement.** The drivers' report must also be sent to Telegram, and the restaurant's must not. An abstract step or a hook?

**What comes next.** Here new kinds are easy to add and new operations are not. When you need the opposite: [visitor](visitor.md).

<!-- links -->

## Related pages and links

- **In this book:** [Strategy Pattern in Python: Example Instead of if/elif](strategy.md) · [Factory Method Pattern in Python: Example and UML](../creational/factory_method.md)
- **Python Fundamentals:** [Template method — share the order of operations](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_template_method/) · [Context managers and cleanup](https://nikoriak.dev/python-fundamentals/en/04_program/07_context_managers/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html) · [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/template-method)
