---
title: "Behavioral patterns in Python"
description: "The eleven behavioral design patterns in Python, from Strategy and Observer to Visitor, and the problem each one solves."
---

# Behavioral patterns in Python

Every object in "Smachno" is created and connected. Now they have to agree: who checks the order, who tells the customer, who decides whether it can still be cancelled. While `if` conditions do all this, every new request from Iryna touches old code.

**The shared idea:** divide the **responsibilities** between objects and organize their **communication** so that the participants know as little as possible about each other. This section has the most sequence and state diagrams: you see behavior over time, not in the structure.

Find your pain in the table, and you will learn the name afterwards:

| What hurts | Pattern |
|---|---|
| Checks are nested one inside another, and you cannot reorder them | [Chain of Responsibility](chain_of_responsibility.md) |
| People ask for an "Undo" button, a queue or a log of actions | [Command](command.md) |
| A new rule every week, and every time it takes a programmer | [Interpreter](interpreter.md) |
| The way of storing changed, and all the loops broke | [Iterator](iterator.md) |
| Every object knows every other one | [Mediator](mediator.md) |
| You need to put everything back as it was | [Memento](memento.md) |
| One event, many reactions, and all of them are written into one method | [Observer](observer.md) |
| `if status == ...` in every method | [State](state.md) |
| A long `if/elif` chooses a formula | [Strategy](strategy.md) |
| Copied functions with the same order of steps | [Template Method](template_method.md) |
| Stable classes keep growing new methods | [Visitor](visitor.md) |
| Two patterns look alike, and it is not clear which one is yours | [Behavioral patterns compared](comparison.md) |

## Check your understanding

<details markdown="1">
<summary>Why is it easier to show behaviour with a sequence diagram than with a class diagram?</summary>

A class diagram shows who knows whom. Who is called first and what happens after a failure is visible only in time.

</details>

<details markdown="1">
<summary>Which of these patterns do you already use every day?</summary>

Iterator: every <code>for</code> loop. And <code>sorted(..., key=...)</code> is a strategy.

</details>

**What comes next.** Let us start with checks that have grown into one tangle: [chain of responsibility](chain_of_responsibility.md).

<!-- links -->

## Related pages and links

- **In this book:** [Strategy pattern in Python](strategy.md) · [Observer pattern in Python: events and subscribers](observer.md) · [Behavioral patterns compared: Strategy vs State and others](comparison.md)
- **Python Fundamentals:** [Callback — who decides what counts?](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_callback/)
