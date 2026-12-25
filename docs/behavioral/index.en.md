---
title: "Behavioral patterns in Python"
description: "The eleven behavioral design patterns in Python, from Strategy and Observer to Visitor, and the problem each one solves."
---

# Behavioral patterns in Python

**The shared idea:** divide the **responsibilities** between objects and organize their **communication** so that the participants know as little as possible about each other. This section has the most sequence and state diagrams: you see behavior over time, not in the structure.

| Pattern | In one sentence |
|---|---|
| [Chain of Responsibility pattern in Python](chain_of_responsibility.md) | The Chain of Responsibility pattern in Python: independent checks in a row, stopping the chain, and a list of functions instead of classes. |
| [Command pattern in Python: undo and history](command.md) | The Command pattern in Python: an action as an object, undo, history and a queue. Classic and functional versions. |
| [Interpreter pattern in Python](interpreter.md) | The Interpreter pattern in Python: a small language of rules, an expression tree and evaluation. |
| [Iterator pattern in Python](iterator.md) | The Iterator pattern in Python: walk through your own collection with __iter__ and a generator without exposing its structure. |
| [Mediator pattern in Python](mediator.md) | The Mediator pattern in Python: objects talk through one centre instead of all to all. UML, code and limits. |
| [Memento pattern in Python](memento.md) | The Memento pattern in Python: save the state of an object and go back to it, with a frozen dataclass as a snapshot. |
| [Observer pattern in Python: events and subscribers](observer.md) | The Observer pattern in Python: one event, many reactions. Subscribing, unsubscribing, failing subscribers and a list of functions. |
| [State pattern in Python: a finite state machine](state.md) | The State pattern in Python: order statuses without an if in every method, state classes and a transition table. |
| [Strategy pattern in Python](strategy.md) | The Strategy pattern in Python: interchangeable algorithms instead of if/elif, as a class or as a function argument. |
| [Template Method pattern in Python](template_method.md) | The Template Method pattern in Python: a shared order of steps with different details, abstract classes and a skeleton function. |
| [Visitor pattern in Python and singledispatch](visitor.md) | The Visitor pattern in Python: new operations over a stable hierarchy, double dispatch, singledispatch and match. |
| [Behavioral patterns compared: Strategy vs State and others](comparison.md) | Strategy or State, Command or Strategy, Mediator or Observer: how similar behavioral patterns differ. |

<!-- links -->

## Related pages and links

- **In this book:** [Strategy pattern in Python](strategy.md) · [Observer pattern in Python: events and subscribers](observer.md) · [Behavioral patterns compared: Strategy vs State and others](comparison.md)
- **Python Fundamentals:** [Callback — who decides what counts?](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_callback/)
