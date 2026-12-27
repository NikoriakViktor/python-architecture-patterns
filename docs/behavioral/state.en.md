---
title: "State Pattern in Python: State Machine Example"
description: "The State pattern in Python: order statuses without an if in every method. State classes, a transition table, an example and UML."
---

# State Pattern in Python: State Machine Example

**In short.** The State pattern moves the behavior of each status into its own class, and the object behaves as its current state allows. Long `if status == ...` chains disappear. If the behavior is almost the same, a dictionary of transitions `{(state, event): new_state}` is enough.

A new order can be cancelled for free, and one that is already being cooked for half the price. Anna checks the status in every method. Then the status "on the way" appeared.

```python
class PlainOrder:
    def __init__(self, total):
        self.total, self.status = total, "new"

    def next(self):
        if self.status == "new":
            self.status = "preparing"
        elif self.status == "preparing":
            # the new status was added here
            self.status = "on the way"

    def cancel(self):
        fee = 0
        # and forgotten here
        if self.status == "preparing":
            fee = self.total // 2
        self.status = "cancelled"
        return f"cancelled, fee {fee} UAH"


order = PlainOrder(300)
order.next()
order.next()
print(order.status, "→", order.cancel())
```

```text
on the way → cancelled, fee 0 UAH
```

> 🤔 **Predict first:** the food is already on its way, and it was cancelled for free. How many methods do you have to read to answer what is allowed "on the way"?

All of them. The rules of one status are scattered over all the methods. Let us turn it around: gather everything about one status in one place, and let everything it did not allow be forbidden.

## Every status knows its own rules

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

This is the **State** pattern. You can no longer forget the rule for "on the way": if `cancel` is not written, the ban from the base class applies.

## Shorter: a table of transitions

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

## State: roles and diagram

| Card | |
|---|---|
| **Intent** | An object changes its behavior together with its state, as if its class changed |
| **Task in "Smachno + Taxi"** | An order (the state diagram from section [“UML Class and Sequence Diagrams with Python Examples”](../foundations/uml.md)): `cancel()` is free in the state "new", has a fee in "cooking" and is forbidden in "on the way". Every method has an `if status == ...` with five branches |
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

**Change one requirement.** A delivered order can be returned within 14 days. A new state, a new method, or both?

**What comes next.** A state changes itself. And when somebody outside chooses the way: [strategy](strategy.md).

<!-- links -->

## Related pages and links

- **In this book:** [Strategy Pattern in Python: Example Instead of if/elif](strategy.md) · [Strategy vs State Pattern, Observer vs Mediator in Python](comparison.md) · [UML Class and Sequence Diagrams with Python Examples](../foundations/uml.md)
- **Python Fundamentals:** [State machine — prevent a second collection](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_state_machine/)
- **Python documentation:** [`enum`](https://docs.python.org/3/library/enum.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/state)
