---
title: "State Pattern in Python: State Machine Example"
description: "The State pattern in Python: order statuses without an if in every method. State classes, a transition table, an example and UML."
---

# State Pattern in Python: State Machine Example

## Thursday. Two receipts for 300 hryvnias each { #receipts }

On the back of [Iryna’s two receipts](observer.md#badge), Anna drew two boxes each. She labelled them “Keep” and “Refund”.

“Both orders paid for?” she asked.

“Yes. Here are the rules for our exercise. Until the kitchen starts, we refund the full amount. Once they start cooking, we keep half. Once the courier collects the bag, cancellation is closed.”

Anna wrote 0 and 300 on the first receipt, 150 and 150 on the second.

“Two cases. One `if` should do it. If they’re cooking, keep half. Otherwise, keep zero.”

“Lend me that second receipt for a minute.”

Iryna stepped outside and came straight back.

“I’m the courier. I’ve got the bag. What refund will your button show?”

> Answer once using Iryna’s rules and once using Anna’s. Does a zero fee mean cancellation is forbidden?

```python
class PlainOrder:
    def __init__(self, total):
        self.total, self.status = total, "new"

    def next(self):
        if self.status == "new":
            self.status = "cooking"
        elif self.status == "cooking":
            # the new status was added here
            self.status = "on the way"

    def cancel(self):
        fee = 0
        # and forgotten here
        if self.status == "cooking":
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

“Three hundred back and lunch is still on its way.” Anna circled the zero. “I did say ‘otherwise’.”

She added a check to `cancel()`. Iryna pressed the button again on the first receipt.

“Wait, that one’s already cancelled. I’ll have to block that too. And another check in `next()` so the kitchen can’t start it.”

“Can you show me everything we’re allowed to do while the courier has the bag?”

Anna put one finger on `next()` and another on `cancel()`. Iryna asked where a change of address would go. Anna looked down at her hands.

“I could write one class for a new order and another for an order being cooked… But the moment they start the borshch, what happens to the old order? Do I create a new one? Which one will Olena have on her phone?”

She slid the second receipt towards the door and pulled it back.

“Same number. Same money. Same button. I want to keep the order where it is and change how it answers. What can I actually replace?”

Maksym held up his phone.

“When you’re listening to a voice message, what does the button on your headphones do?”

“Pauses it.”

“And the next time you press it?”

“Plays it from where I stopped.”

Anna pressed twice. Two halves of a word came through the earpiece.

“Same recording. Give me five blank cards.”

On the Cooking card she wrote “Next — hand over to the courier. Cancel — keep half and take the Cancelled card.” On the On the Way card she wrote just “Next — deliver”.

“Hold the receipt,” she told Maksym. “Put New on top. All I’ll say is ‘next’ or ‘cancel’. Read what the top card allows. Anything missing is off limits.”

“Next?”

“Swap the card. Keep the receipt in your hand.”

Maksym slid Cooking into place.

“Cancel?”

“Now those same words get you a refund of a hundred and fifty. That’s what I want to swap! The card with the rules. The order will know which card to ask.”

Anna had discovered **State**. In code, each card becomes an object with methods. The order delegates the call to it. When the current card changes, the same call can produce a different result or become unavailable.

## Every status knows its own rules

In this exercise `next()` means one confirmed step forward. `cancel()` returns the two amounts in receipt order. We use whole hryvnias for these receipts. For an odd total, `//` rounds the fee down and the customer gets the remainder. This model calculates amounts without transferring funds.

> Run the blocks in order. Which method handles `second.cancel()` if the kitchen has started cooking since the order was placed?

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
        order._state = Cooking()

    def cancel(self, order):
        order._state = Cancelled()
        return 0


class Cooking(State):
    name = "cooking"

    def next(self, order):
        order._state = OnTheWay()

    def cancel(self, order):
        order._state = Cancelled()
        return order.total // 2


class OnTheWay(State):
    name = "on the way"

    def next(self, order):
        order._state = Delivered()


class Delivered(State):
    name = "delivered"


class Cancelled(State):
    name = "cancelled"


class Order:
    def __init__(self, total):
        self.total, self._state = total, New()

    @property
    def status(self):
        return self._state.name

    def next(self):
        self._state.next(self)

    def cancel(self):
        fee = self._state.cancel(self)
        return fee, self.total - fee


first = Order(300)
second = Order(300)
second.next()
print(first.cancel())
print(second.cancel())
try:
    first.cancel()
except ValueError:
    print("blocked")
```

```text
(0, 300)
(150, 150)
blocked
```

Anna covered every class except `Cooking`. Now she could point to both answers for the kitchen with one finger.

“What’s the second `self` in `self._state.cancel(self)`?” Iryna asked.

“I ask the current card to act and hand it the receipt. Inside the card’s method, the receipt is called `order`. That’s how it can read the total and replace the card on this particular order.”

### Does Olena still have the same receipt?

Keep a second reference to the order. Try cancelling from the phone once the courier has left. Can the courier still complete delivery after the refusal?

```python
delivery = Order(300)
phone = delivery
delivery.next()
delivery.next()
before = phone.status
try:
    phone.cancel()
except ValueError:
    print("blocked", phone.status == before)

delivery.next()
print(phone is delivery, phone.status == Delivered.name)
```

```text
blocked True
True True
```

“Now I see how this fits with [Observer](observer.md#badge). First we decide if cancellation is allowed. Only a successful cancellation gives us news to announce. And if I just [restored a snapshot](memento.md#opening) marked Cooking, that wouldn’t bring the courier back with the bag.”

### Two more buttons

**Lift.** Press Open at a floor and the doors open. In our simulator the same request is rejected in motion. Where would you put that rule? Should the passenger calculate the speed of the lift before every press?

**Library.** Solomiia taps Renew for two books on loan. Another reader has reserved one. Do we need a class for every combination of reservations, overdue fees and library card validity?

<details markdown="1">
<summary>Anna’s reasoning</summary>

In the simulator, Moving rejects the request and Stopped at Floor allows it. At the library I’d start with both books in On Loan and check for a reservation inside the renewal operation. When a single flag changes one decision, a simple `if` may be enough.

</details>

Iryna rubbed all the amounts off the cards. Only the names of the next cards remained. Anna put them in a dictionary. Can you use it to explain why both cancellations lead to the same state even though the refunds differ?

## Shorter: a table of transitions

**Pythonic**: for simple rules, a table of transitions is enough:

```python
TRANSITIONS = {("new", "next"): "cooking", ("new", "cancel"): "cancelled",
               ("cooking", "next"): "on the way", ("cooking", "cancel"): "cancelled",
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
| **Task in "Smachno + Taxi"** | An order (the state diagram from section [“UML Class and Sequence Diagrams with Python Examples”](../foundations/uml.md)): `cancel()` is free in the state "new", has a fee in "cooking" and is forbidden in "on the way". The first version spreads the rules across methods |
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

**Change one requirement.** Add Waiting for Courier. Handover is allowed here and cancellation is already closed. Test both actions and update the table and diagram. Did you have to change `Order`?

That evening Solomiia sent a photo of page 84. A tiny pencil mark sat under the last line.

“Is that where Taras started laughing?” Anna wrote.

“No. That’s where I finally finished reading. He asked me to start again.”

Maksym handed back the five cards. On the back of one he’d written “Friday, ten o’clock. My turn to read.”

“I’m keeping this one,” Anna said, slipping it into the book.

Meanwhile Iryna laid two courier rate sheets side by side.

“The order is still new. Can you price the same delivery first with one rate sheet and then the other?”

“What changed in the order itself?” Anna reached for a blank card and stopped.

**What comes next.** [Who chooses the calculation method? Strategy](strategy.md#rates).

<!-- links -->

## Related pages and links

- **In this book:** [Strategy Pattern in Python: Example Instead of if/elif](strategy.md) · [Strategy vs State Pattern, Observer vs Mediator in Python](comparison.md) · [UML Class and Sequence Diagrams with Python Examples](../foundations/uml.md)
- **Python Fundamentals:** [State machine — prevent a second collection](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_state_machine/)
- **Python documentation:** [`enum`](https://docs.python.org/3/library/enum.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/state)
