---
title: "What is a design pattern?"
description: "What a design pattern is, where the 23 Gang of Four patterns came from, how they are grouped and why many of them become one function in Python."
---

# What is a design pattern?

The dispatch office of "Smachno + Taxi" calculates the delivery cost in three ways: by distance, at a fixed price for partners, and with a night surcharge. The first developer wrote 40 lines of `if/elif`. The second moved each way into a separate object with the same method, `cost(order)`. The third read the second one's code, said "Ah, this is Strategy", and knew at once how to add a fourth way.

A **pattern** is a name for a solution that keeps coming back: "a problem of this type is solved by code of this shape". It is not a library and not ready-made code. It is a **scheme of roles**: who knows what, who calls whom, and what can be replaced.

The name gives you two things:

1. **A vocabulary.** "This is an Observer" replaces a paragraph of explanation in a code review.
2. **Known consequences.** Together with the shape you get the knowledge of what it gives and what you pay for it.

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

<!-- links -->

## Related pages and links

- **In this book:** [How to choose a design pattern](../choosing/how_to_choose.md) · [Creational patterns and Simple Factory in Python](../creational/index.md) · [Structural patterns](../structural/index.md) · [Behavioral patterns](../behavioral/index.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
