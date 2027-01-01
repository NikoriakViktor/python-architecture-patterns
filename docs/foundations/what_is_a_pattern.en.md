---
title: "What Is a Design Pattern? The 23 GoF Patterns Explained"
description: "What a design pattern is in simple words: a Python example, the three groups of the 23 GoF patterns, a short history and when a pattern is not needed."
---

# What Is a Design Pattern? The 23 GoF Patterns Explained

**In short.** A design pattern is a name and a scheme for a solution that repeats in different programs. It is not a library or ready code but roles: who knows what and who calls whom. There are 23 classic patterns: creational, structural and behavioral.

The dispatch office of "Smachno + Taxi" calculates the delivery cost in three ways. Anna wrote it the way everyone would:

```python
def cost(kind, km):
    if kind == "distance":
        return km * 12
    elif kind == "partner":
        return 60
    elif kind == "night":
        return round(km * 12 * 1.2)


print([cost(kind, 5) for kind in ("distance", "partner", "night")])
# yesterday Iryna added a "rain" tariff
print(cost("rain", 5))
```

```text
[60, 60, 72]
None
```

> **Predict first:** the fourth way is not written yet, and the price came out as `None`. What in this code **changes** with every new tariff, and what stays the same?

“The agent fixed the receipt,” Anna said. “Ninety hryvnias for five kilometres in the rain. The test passes.”

“And how much will the driver see?”

“Sixty. The app still uses the distance rate. I can copy the new branch over there too.”

She opened the monthly report. A third copy of the calculation.

“If I copy it again, the figures will agree today. But next time I’ll need to remember every place I put it. How do I test that I haven’t forgotten a place I don’t know about?”

Maksym waited while she searched for `rain`. The report didn’t contain that word.

“What does the receipt need from you before it can print the price?”

“Kilometres. And… it needs somebody to tell it how to price them.” Anna drew a line around the calculation. “I could pass it the function. Then the receipt, the app and the report can all use the same rule.”

Try drawing that boundary yourself before reading on. This example shows just the receipt. The other two callers still need to use the shared rule.

```python
def by_distance(km):
    return km * 12


def for_partner(km):
    return 60


def at_night(km):
    return round(by_distance(km) * 1.2)


def in_rain(km):                                # a new tariff, nothing else was touched
    return by_distance(km) + 30


def receipt(km, tariff):
    return f"delivery: {tariff(km)} UAH"


print(receipt(5, at_night), "|", receipt(5, in_rain))
```

```text
delivery: 72 UAH | delivery: 90 UAH
```

“I know this one,” Anna said. “At the café we could swap cash for a card without rewriting the checkout. Here we swap the tariff. Strategy?”

Maksym nodded and wrote **five kilometres, at night, in the rain**.

“Which function will you pass in?”

Anna looked at 72 and 90. Neither told her whether to apply the night surcharge to the extra 30.

**Your turn.** Work out both totals. Who can tell Anna which one belongs on the receipt? Keep that question for [Strategy](../behavioral/strategy.md).

## A solution with a name

A **pattern** is a name for a solution that keeps coming back: "a problem of this type is solved by code of this shape". It is not a library and not ready-made code. It is a **scheme of roles**: who knows what, who calls whom, and what can be replaced.

The name gives you two things:

1. **A vocabulary.** "This is an Observer" replaces a paragraph of explanation in a code review.
2. **Known consequences.** Together with the shape you get the knowledge of what it gives and what you pay for it.

> **Predict first:** a pattern gives you a name and known consequences. Does it give you ready code to paste into your project?

<details markdown="1">
<summary>Check yourself</summary>

No. It gives you roles and the links between them. Our `by_distance` is a function, while in another project a tariff may be a class with three methods, and it is still a Strategy.

</details>

## The twenty-three GoF patterns

In 1994 Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides, the "Gang of Four" (**GoF**), described 23 patterns of object-oriented design. They are grouped by purpose:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    GOF["23 GoF patterns"]
    C["Creational<br>how to create an object"]
    S["Structural<br>how to put objects together"]
    B["Behavioral<br>who does what and how they talk"]
    C1["Factory Method · Abstract Factory<br>Builder · Prototype · Singleton"]
    S1["Adapter · Bridge · Composite · Decorator<br>Facade · Flyweight · Proxy"]
    B1["Chain · Command · Interpreter · Iterator<br>Mediator · Memento · Observer"]
    B2["State · Strategy<br>Template Method · Visitor"]

    GOF --> C
    GOF --> S
    GOF --> B
    C --> C1
    S --> S1
    B --> B1
    B1 --> B2

    class GOF warning
    class C,S,B decision
    class C1,S1,B1,B2 step
```

## A short history of patterns

| Year | Who | What | Why it matters |
|---|---|---|---|
| 1977 | Christopher Alexander | *A Pattern Language*: 253 patterns of the **architecture of buildings and towns** | the word "pattern" itself and the form "context → problem → solution" |
| 1987 | Kent Beck, Ward Cunningham | a talk at OOPSLA: Alexander's patterns applied to interfaces in Smalltalk | the idea came to programming |
| 1987 | Barbara Liskov | the substitution principle (L in SOLID) | the rule of correct inheritance |
| 1994 | Gamma, Helm, Johnson, Vlissides (**GoF**) | *Design Patterns*: 23 OOP patterns in C++ and Smalltalk | a shared vocabulary for the whole industry |
| 1999 | Martin Fowler | *Refactoring*: a catalog of smells and refactorings | how to get to a pattern from working code |
| 2000 | Robert Martin | the paper *Design Principles and Design Patterns* → later the acronym **SOLID** | the principles from which patterns "follow" |
| 2002 | Martin Fowler | *Patterns of Enterprise Application Architecture* | Repository, Unit of Work, Service Layer, Active Record |
| 2003 | Eric Evans | *Domain-Driven Design* | Entity, Value Object, Aggregate, Bounded Context |
| 2005 | Alistair Cockburn | hexagonal architecture (ports and adapters) | a business core that does not depend on infrastructure |
| 2008 | Robert Martin | *Clean Code* | smells G1–G36, F.I.R.S.T. |
| 2012–2017 | Robert Martin | the article and the book *Clean Architecture* | the 4 circles and the dependency rule |
| 2020 | Harry Percival, Bob Gregory | *Architecture Patterns with Python* ("Cosmic Python") | all of the above, in Python with pytest |

You can see a trend: patterns moved up **from the level of classes to the level of systems**. This chapter goes in the opposite direction: first the big frame (clean architecture), then the language of diagrams (UML), then the bricks (GoF), and finally how to put it all together on code you have already written.

## How each pattern is described in this book

The chapter [Classes and instances](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/) taught you to **design** a class first and write it afterwards, using a class card (what it is / what it knows / what it can do / what its rules are / what it does not do). A pattern gets the same kind of card:

| Card field | Question |
|---|---|
| **Intent** | What problem it solves, in one sentence |
| **The problem in "Smachno + Taxi"** | Where exactly it came up in our system |
| **Participants** | Which roles (classes or functions) there are, and what each one knows and can do |
| **When to use it** | Signs in the code that the pattern will pay off |
| **When not to use it** | When it will only add one more layer to read |
| **The Pythonic way** | How to do the same with Python's own tools, often without classes |

After that come a **UML class diagram** (the structure), an **interaction diagram** (how the roles talk at run time), the **code** and the **output**.

!!! note "Python is not Java"

    Most GoF patterns were described for languages where you cannot pass a function as a value or create a class "on the fly". In Python, functions are first-class objects ([Functions as first-class objects](https://nikoriak.dev/python-fundamentals/en/03_functions/04_function_objects/)), and there are duck typing, generators, decorators and modules. That is why some patterns shrink to a few lines in Python or are built into the language. For each pattern, the part "The Pythonic way" shows this shorter form. You still need to know the classic form: you will meet it in Django, in FastAPI, in libraries and at job interviews.

## When you do not need a pattern

If there were one tariff that did not change for years, a single function would be better: it is shorter to read. A pattern pays off when a change **repeats**. That is why the order in this book is always the same: first the pain, then the shape, and only then the name.

## Check your understanding

<details markdown="1">
<summary>What did Anna recognise in the second version?</summary>

She recognised the roles. The context (`receipt`) calls a pricing function (`by_distance` or `in_rain`) through the same interface.

</details>

<details markdown="1">
<summary>A project has no named pattern at all. Is that bad architecture?</summary>

Not necessarily. Code can separate what changes well without the word Strategy. It is bad when the same change touches many places every time.

</details>

<details markdown="1">
<summary>Why did the first version return <code>None</code> and not an error?</summary>

No branch matched, and the function reached its end without a `return`. In the second version there simply is no such tariff: you cannot even name it, you get a `NameError`.

</details>

**Change one requirement.** Iryna wants both surcharges to apply on a rainy night. Is one more function enough? And if there are five surcharges? [Decorator](../structural/decorator.md) comes back to this.

**What comes next.** Before arranging a few classes, let us decide where in the program each of them lives: [clean architecture](clean_architecture.md).

<!-- links -->

## Related pages and links

- **In this book:** [Which Design Pattern to Use: a Table from Problem to Pattern](../choosing/how_to_choose.md) · [Creational Patterns in Python and the Simple Factory](../creational/index.md) · [Structural patterns](../structural/index.md) · [Behavioral patterns](../behavioral/index.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
