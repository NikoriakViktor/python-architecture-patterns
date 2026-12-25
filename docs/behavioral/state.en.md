---
title: "State pattern in Python: a finite state machine"
description: "The State pattern in Python: order statuses without an if in every method, state classes and a transition table."
---

# State pattern in Python: a finite state machine

| Card | |
|---|---|
| **Intent** | An object changes its behavior together with its state, as if its class changed |
| **Task in "Smachno + Taxi"** | An order (the state diagram from section [“UML for Python developers: class, sequence and state diagrams”](../foundations/uml.md)): `cancel()` is free in the state "new", has a fee in "cooking" and is forbidden in "on the way". Every method has an `if status == ...` with five branches |
| **Participants** | `Context` (the order: holds the current state and delegates to it); `State` (the interface of the actions); `ConcreteState` (the behavior in one state + the decision where to go next) |
| **When to use** | many methods with the same `if/elif` on the status; a life cycle with clear transitions |
| **When not to use** | there are 2–3 states and the behavior is almost the same: a dictionary of allowed transitions is simpler |
| **Pythonic** | a dictionary `{(state, event): new_state}` or an `Enum`; the `transitions` library |
| **Layer** | entities |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Context {
        -State state
        +request()
        +transition_to(state)
    }
    class State {
        <<interface>>
        +handle(context)
    }
    Context o-- State
    State <|.. ConcreteStateA
    State <|.. ConcreteStateB
    ConcreteStateA ..> ConcreteStateB : transition
```

**In "Smachno + Taxi":**

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Cooking : next()
    New --> Cancelled : cancel() free
    Cooking --> OnTheWay : next()
    Cooking --> Cancelled : cancel() 50% fee
    OnTheWay --> Delivered : next()
    OnTheWay --> OnTheWay : cancel() forbidden
    Delivered --> [*]
    Cancelled --> [*]
```

```python
class State:
    name = "?"

    def next(self, order):
        raise ValueError(f'there is no next step after "{self.name}"')

    def cancel(self, order):
        raise ValueError(f'cannot cancel in the state "{self.name}"')


class New(State):
    name = "new"

    def next(self, order):
        order.state = Cooking()

    def cancel(self, order):
        order.state = Cancelled()
        return 0


class Cooking(State):
    name = "cooking"

    def next(self, order):
        order.state = OnTheWay()

    def cancel(self, order):
        order.state = Cancelled()
        return order.total // 2


class OnTheWay(State):
    name = "on the way"

    def next(self, order):
        order.state = Delivered()


class Delivered(State):
    name = "delivered"


class Cancelled(State):
    name = "canceled"


class Order:                                 # Context: not a single if on the status
    def __init__(self, total):
        self.total, self.state = total, New()

    def next(self):
        self.state.next(self)

    def cancel(self):
        fee = self.state.cancel(self)
        return f"canceled, fee {fee} UAH"


a = Order(300)
a.next()
print(a.state.name, "|", a.cancel())

b = Order(300)
b.next()
b.next()
try:
    b.cancel()
except ValueError as error:
    print("ValueError:", error)
```

> 🤔 **Predict first:** an order for 300 UAH is cancelled while the kitchen is cooking. What is the fee, and where is this rule written?

```text
cooking | canceled, fee 150 UAH
ValueError: cannot cancel in the state "on the way"
```

<details markdown="1">
<summary>Check yourself</summary>

150 UAH. The rule lives in `Cooking.cancel`, and the class `Order` has no `if` about the status.

</details>

**Pythonic**: for simple rules, a table of transitions is enough:

```python
TRANSITIONS = {("new", "next"): "cooking", ("new", "cancel"): "canceled",
               ("cooking", "next"): "on the way", ("cooking", "cancel"): "canceled",
               ("on the way", "next"): "delivered"}


def move(status, event):
    try:
        return TRANSITIONS[(status, event)]
    except KeyError:
        raise ValueError(f'{event} is forbidden in the state "{status}"') from None


print(move("new", "next"))
try:
    move("on the way", "cancel")
except ValueError as error:
    print("ValueError:", error)
```

```text
cooking
ValueError: cancel is forbidden in the state "on the way"
```

## Check your understanding

<details markdown="1">
<summary><code>Delivered</code> has no methods. Why can't it be cancelled?</summary>

It inherits them from `State`, where both raise `ValueError`. Everything is forbidden unless a state allows it.

</details>

<details markdown="1">
<summary>What can the table <code>TRANSITIONS</code> not do compared with the classes?</summary>

It says where to go, but it does not calculate the fee. If the states have behaviour of their own, a table is not enough.

</details>

<details markdown="1">
<summary>We add the state "waiting for a courier" between the kitchen and the road. What changes?</summary>

A new class appears, and `Cooking.next` leads to it. `Order` stays the same.

</details>

<!-- links -->

## Related pages and links

- **In this book:** [Strategy pattern in Python](strategy.md) · [Behavioral patterns compared: Strategy vs State and others](comparison.md) · [UML for Python developers: class, sequence and state diagrams](../foundations/uml.md)
- **Python Fundamentals:** [State machine — prevent a second collection](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_state_machine/)
- **Python documentation:** [`enum`](https://docs.python.org/3/library/enum.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/state)
