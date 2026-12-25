---
title: "How to choose a design pattern"
description: "Choose a design pattern from the problem in your code: a table of pain, pattern and Pythonic form, and a decision diagram."
---

# How to choose a design pattern

You choose a pattern **from the pain**, not from its name. First describe the problem in one sentence, and then look for it in the left column.

| Pain in the code | Pattern | Pythonic form |
|---|---|---|
| `if/elif` chooses a **formula** or an algorithm | Strategy | a function as an argument |
| `if/elif` on a **status** in every method | State | a transition table, `Enum` |
| `if/elif` chooses **which class to create** | Factory Method / a simple factory | a registry dictionary |
| you need to create **matching sets** of objects | Abstract Factory | a dictionary of factories |
| a constructor with 8+ parameters, integrity rules | Builder | `@dataclass` + `__post_init__` |
| you need a copy of a complex object | Prototype | `copy.deepcopy`, `dataclasses.replace` |
| one resource per process | Singleton | a module, `@cache` |
| someone else's interface does not fit | Adapter | a wrapper function |
| classes multiply along two axes | Bridge | composition |
| a "part–whole" tree | Composite | recursion |
| add behavior in combinations | Decorator | `@decorator` for functions |
| a complex subsystem, several clients | Facade | a service layer function |
| millions of similar objects | Flyweight | `@cache`, `__slots__` |
| caching, permissions, lazy access | Proxy | `@cache`, `cached_property` |
| several independent checks in turn | Chain of Responsibility | a list of functions |
| undo, a queue, a log of actions | Command | `partial`, a closure |
| a small language of rules | Interpreter | an expression tree, `ast` |
| going through your own collection | Iterator | a generator |
| everyone talks to everyone | Mediator | a use case, a bus |
| returning to an earlier state | Memento | a `frozen` dataclass |
| one event, many reactions | Observer | a list of callbacks, Message Bus |
| the same order of steps, different details | Template Method | a skeleton function, `with` |
| many operations on a stable hierarchy | Visitor | `singledispatch`, `match` |
| business logic mixed with SQL and HTTP | clean architecture | ports and adapters |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q0{"is there a real pain<br>in the code?"}
    NO["do not use a pattern<br>YAGNI"]
    Q1{"is the problem<br>in creation?"}
    Q2{"is the problem in<br>combining objects?"}
    C["creational<br>section 4"]
    S["structural<br>section 5"]
    B["behavioral<br>section 6"]
    F{"is a function<br>enough?"}
    PY["Pythonic form"]
    CL["classic form"]
    Q0 -- no --> NO
    Q0 -- yes --> Q1
    Q1 -- yes --> C
    Q1 -- no --> Q2
    Q2 -- yes --> S
    Q2 -- no --> B
    C --> F
    S --> F
    B --> F
    F -- yes --> PY
    F -- no --> CL

    class Q0,Q1,Q2,F decision
    class NO error
    class C,S,B step
    class PY,CL success
```

**An example: start at the receipt.** "What changes when Iryna adds a bicycle courier?" asks Maksym. Anna lists the delivery price, the checkout screen and the member discount. Only the delivery price needs a new rule.

A member buys goods worth 200 UAH and pays 30 UAH for delivery. A 10% discount on the goods gives 210 UAH. The same discount on everything gives 207 UAH. Decide which receipt is correct before you name a pattern.

| Question | Design to try | Smallest useful test |
|---|---|---|
| Which price rule applies? | [Strategy](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_strategy/) | The same basket, two rules |
| Can two decisions vary independently? | [Composition](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_composition/) | Two discounts crossed with two delivery modes |
| Must every quote run the same checks? | [Template Method](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_template_method/) | A negative distance in every implementation |
| Who can reject a repeated action? | [State machine](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_state_machine/) | Collect the same order twice |
| How can a test avoid an external provider? | [Dependency injection](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_dependency_injection/) | Record one outgoing request |

**Decide when to stop.** For a single fixed fee, write a function and a test. Add another abstraction when you can name the second behavior or the rule it protects. Now add bicycle delivery to your own code. Which existing files did you have to edit? More small examples to compare with are in [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/).

<!-- links -->

## Related pages and links

- **In this book:** [Creational patterns compared: which one to choose](../creational/comparison.md) · [Adapter vs Decorator vs Proxy vs Facade](../structural/comparison.md) · [Behavioral patterns compared: Strategy vs State and others](../behavioral/comparison.md) · [Clean code in Python: smells, antipatterns and needless patterns](clean_code.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
