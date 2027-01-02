---
title: "Which Design Pattern to Use: a Table from Problem to Pattern"
description: "How to choose a design pattern from the problem in your code: a table “problem, pattern, short Python form”, a decision scheme and an example."
---

# Which Design Pattern to Use: a Table from Problem to Pattern

Anna shows Maksym three functions. Each has a long `if/elif`. "It is the same problem, isn't it? Which pattern do I take?"

```python
def price(kind, km):
    if kind == "taxi": return km * 12
    elif kind == "courier": return 40


def cancel(status):
    if status == "new": return "no fee"
    elif status == "preparing": return "half the price"


def make(kind):
    if kind == "taxi": return {"kind": "taxi", "seats": 4}
    elif kind == "drone": return {"kind": "drone", "seats": 0}


print(price("taxi", 5), "|", cancel("new"), "|", make("drone")["seats"])
```

```text
60 | no fee | 0
```

> 🤔 **Predict first:** the shape is the same. But what does each `if` choose: a way to calculate, behaviour that depends on a status, or a class to create?

Anna drew three identical class hierarchies.

“I wanted to remove all the branches the same way. Why am I inventing classes nobody asked for?”

> Cover the code. Write the next customer request for each function in a sentence.

“Different requests deserve different candidates. For two clear cases that never change, I’ll keep the conditional.”

**In short.** Choose a pattern from the problem, not from the name. Describe it in one sentence and find it in the table: ways to calculate lead to Strategy, behavior by status to State, creation by name to a factory. If there is only one variant so far, a function is enough.

<details markdown="1">
<summary>Check yourself</summary>

In turn: a formula, behaviour by status, an object. These are three different rows of the table below: Strategy, State and Factory. Code that looks the same does not mean the same pain.

</details>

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

## The way from the pain to the shape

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
    C["creational<br>Part II"]
    S["structural<br>Part III"]
    B["behavioral<br>Part IV"]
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

## An example: start at the receipt

"What changes when Iryna adds a bicycle courier?" asks Maksym. Anna lists the delivery price, the checkout screen and the member discount. Only the delivery price needs a new rule.

A member buys goods worth 200 UAH and pays 30 UAH for delivery. A 10% discount on the goods gives 210 UAH. The same discount on everything gives 207 UAH. Decide which receipt is correct before you name a pattern.

| Question | Design to try | Smallest useful test |
|---|---|---|
| Which price rule applies? | [Strategy](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_strategy/) | The same basket, two rules |
| Can two decisions vary independently? | [Composition](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_composition/) | Two discounts crossed with two delivery modes |
| Must every quote run the same checks? | [Template Method](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_template_method/) | A negative distance in every implementation |
| Who can reject a repeated action? | [State machine](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_state_machine/) | Collect the same order twice |
| How can a test avoid an external provider? | [Dependency injection](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_dependency_injection/) | Record one outgoing request |

**Decide when to stop.** For a single fixed fee, write a function and a test. Add another abstraction when you can name the second behavior or the rule it protects. Now add bicycle delivery to your own code. Which existing files did you have to edit? More small examples to compare with are in [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/).

## Check your understanding

<details markdown="1">
<summary>Two rows of the table fit at the same time. Which one do you choose?</summary>

The one that describes the <strong>reason for change</strong>. Ask what exactly you will be asked to change next time.

</details>

<details markdown="1">
<summary>Nothing in the table fits. Is it bad?</summary>

No, it is the usual state. Most code does not need a pattern: a function, a module and a clear name are enough.

</details>

<details markdown="1">
<summary>What is the column "Pythonic form" for?</summary>

Many patterns were invented for languages where a function cannot be passed as a value. In Python half of them are shorter.

</details>

**Change one requirement.** Iryna's new requirement: the discount works only at five in the evening on Tuesdays. Find the row of the table. And if there are twenty such rules?

**What comes next.** Check yourself on the whole book: [questions with answers](../reference/self_check.md).

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method vs Abstract Factory vs Builder in Python](../creational/comparison.md) · [Adapter vs Decorator vs Proxy vs Facade in Python](../structural/comparison.md) · [Strategy vs State Pattern, Observer vs Mediator in Python](../behavioral/comparison.md) · [Clean Code in Python: Code Smells and Antipatterns](clean_code.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
