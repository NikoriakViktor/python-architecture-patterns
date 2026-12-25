---
title: "Behavioral patterns compared: Strategy vs State and others"
description: "Strategy or State, Command or Strategy, Mediator or Observer: how similar behavioral patterns differ."
---

# Behavioral patterns compared: Strategy vs State and others

| Pattern | In one sentence | Similar to | Difference |
|---|---|---|---|
| **Chain of Responsibility** | pass it on if it is not yours | Decorator | a chain can stop; a decorator always passes the call on |
| **Command** | an action as an object | Strategy | a command is *what* to do (and undo); a strategy is *how* to calculate |
| **Interpreter** | a grammar as a tree of classes | Composite | the same Composite, but its goal is to evaluate a language |
| **Iterator** | going through items without knowing the structure | — | built into Python |
| **Mediator** | everyone talks through one object | Observer, Facade | a mediator *coordinates* in both directions; a facade only simplifies the entrance |
| **Memento** | a snapshot of the state for a rollback | Command | stores the state, not the action |
| **Observer** | notify all the subscribers | Mediator | the publisher does not know who will do what |
| **State** | the behavior depends on the state | Strategy | a state changes itself |
| **Strategy** | an interchangeable algorithm | State, Template Method | composition instead of inheritance (Template) |
| **Template Method** | the skeleton is in the parent, the steps are in the children | Strategy | inheritance; the steps change, not the whole algorithm |
| **Visitor** | a new operation without changing the classes | — | adding an operation is easy, adding a new kind of element is hard |

<!-- links -->

## Related pages and links

- **In this book:** [State pattern in Python: a finite state machine](state.md) · [Strategy pattern in Python](strategy.md) · [How to choose a design pattern](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
