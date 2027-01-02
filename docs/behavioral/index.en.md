---
title: "Behavioral Design Patterns in Python: Which One to Use"
description: "The eleven behavioral design patterns in Python: Strategy, Observer, State, Command, Iterator and others. What problem each one solves."
---

# Behavioral Design Patterns in Python: Which One to Use

## Tuesday. The oven is still warming up { #breakfast }

“[Who tells the barista?](../structural/comparison.md#intent)” Solomiia asked again from the doorway.

“I will. We can cancel while the oven’s warming up.”

“I was only asking.”

Anna’s hand was already in the air. Everyone knew that gesture from her days at Smachno. Today she was sitting at a table with friends. The barista saw her and switched off the grinder. For a few seconds the café was quiet enough for everyone to hear Maksym tapping a pencil against the edge of the table.

“Thanks, we’re fine,” Anna called. “We’re having a lesson.”

She turned over the paper bag the cookie had come in and wrote two numbers on a blank corner. From here on they used imaginary orders. They left Solomiia’s breakfast alone.

**No. 17.** A croissant and a latte. The ticket is on the rail. Nobody has started making either item.

**No. 18.** The same breakfast. The barista has already ground the coffee and poured milk into a pitcher. Both croissants share one oven. It’s still warming up.

For the exercise Iryna allowed automatic cancellation until someone started preparing the first item in an order. After that a member of staff would have to decide.

“One button for both tickets,” Anna said. “If the oven’s warming up, we’ll tell the barista we’ve cancelled and cross out the number.”

> Which numbers will the barista hear under Anna’s rule? Which should the barista hear under Iryna’s rule? Write down both answers first.

Run the five Python blocks in order in one session.

```python
def cancel_first_try(oven, ticket, messages):
    if oven == "warming":
        messages.append(ticket["number"])
        ticket["status"] = "cancelled"


one = {"number": 17, "status": "queued"}
two = {"number": 18, "status": "preparing"}
messages = []
for ticket in (one, two):
    cancel_first_try("warming", ticket, messages)

print(messages)
print(one["status"], two["status"])
```

```text
[17, 18]
cancelled cancelled
```

“I’ve already started eighteen,” Maksym said, playing the barista. “Who gets the milk?”

Anna crossed out “oven” and wrote “barista”.

“Then I’ll ask you.”

“What if I haven’t touched the coffee but the croissant is already baking?”

She drew a line from the button to the oven and another to the grinder. Solomiia reminded her about the collection board. Anna drew a third line.

“Wonderful. To take a slip of paper off a rail, my button has to walk around the entire café.”

“Can I press it twice?” Solomiia asked.

“Why?”

“Because I didn’t hear anything the first time.”

Anna covered number seventeen with her hand.

“If I shout ‘cancelled’ first and the ticket stays on the rail, somebody will make it. If I take the ticket down first and nobody hears me, the breakfast is gone as far as I’m concerned, but the barista still has an order. And what does that second click mean? Am I asking to cancel again or asking someone to finally hear me?”

She put the pencil down.

> Imagine the grinder drowned out every word. What would you want left on paper so you could piece together what happened a minute later?

Maksym slid the [bench photograph](../structural/comparison.md#intent) towards her.

“What did you ask me to do with this picture yesterday?”

“Print it.”

“What would you write on the envelope once the print was inside?”

“Printed.”

Anna reached for the pencil.

“I nearly stopped the barista just because Solomiia asked a question. I managed to fit ‘Can we cancel?’, ‘Cancel it’ and ‘Cancelled’ into one wave of my hand.”

Three lines appeared on the bag.

| What was said | Who handles it in the exercise | What we can check |
|---|---|---|
| Can we cancel No. 17? | Iryna’s rule expressed in `can_cancel` | The ticket stays on the rail |
| Cancel No. 17 | `cancel` checks the current state and changes it | Only success produces a record called `Cancelled(17)` |
| No. 17 has been cancelled | `publish` passes the record to listeners | The barista and the board each act on the number |

“Now I can answer you,” Anna said. “If you’re only asking, the barista shouldn’t hear anything at all.”

### What Anna kept on the ticket

In this model the cook or barista marks an order `preparing` when work starts on its first item. Until then it’s `queued`. The status belongs to that particular breakfast. If someone forgets to change it, the program has no way of knowing the coffee has been ground.

`request_cancel` takes the request and coordinates the work. Even if the button was enabled a moment ago, `cancel` checks the rule again. The barista may have started in the meantime.

Predict three results. First someone asks to cancel No. 17, then No. 18, then No. 17 again. How many entries will each list contain?

```python
from dataclasses import dataclass


@dataclass
class Order:
    number: int
    status: str = "queued"


@dataclass(frozen=True)
class Cancelled:
    number: int


def can_cancel(order):
    return order.status == "queued"


def cancel(order):
    if not can_cancel(order):
        return None
    order.status = "cancelled"
    return Cancelled(order.number)


def publish(event, listeners):
    for listen in listeners:
        listen(event)


def request_cancel(order, listeners):
    event = cancel(order)
    if event is None:
        return False
    publish(event, listeners)
    return True


bar, board = [], []


def tell_bar(event):
    bar.append(event.number)


def update_board(event):
    board.append(event.number)


listeners = [tell_bar, update_board]
first = Order(17)
second = Order(18, "preparing")
for order in (first, second, first):
    print(order.number, request_cancel(order, listeners), order.status)

print(bar, board)
```

```text
17 True cancelled
18 False preparing
17 False cancelled
[17] [17]
```

```mermaid
sequenceDiagram
    participant R as request_cancel
    participant C as cancel
    participant P as publish
    participant B as tell_bar
    participant D as update_board
    R->>C: cancel(order)
    C->>C: can_cancel(order)
    alt queued
        C->>C: status = cancelled
        C-->>R: Cancelled(17)
        R->>P: publish(event, listeners)
        P->>B: Cancelled(17)
        P->>D: Cancelled(17)
    else preparing / cancelled
        C-->>R: None
    end
```

“Two `False` results,” Solomiia said. “Do I have to talk to the barista both times?”

“Read the last word. Eighteen is being prepared. Seventeen has already been cancelled. Here `False` only tells you that this particular attempt changed nothing.”

### Now we can name the ideas

Anna saw three independent reasons to change the code. Iryna might change the rule. The till might need to queue a request. Someone else might want to hear about cancellations. **Behavioral patterns** describe arrangements like these between participants.

- **[State](state.md).** If payment, collection and refunds all start depending on the stage of the order, consider grouping behavior by state. One comparison handles today’s single rule.
- **[Command](command.md).** To queue the request we could represent it as an object carrying the order number. Here we still use a plain function call. Cancelling an order and undoing an edit are different tasks.
- **[Observer](observer.md).** A publisher tells subscribed listeners about an event. We already have a simple version using a list of functions.

“On Saturday we hid the kitchen’s work behind [one call](../structural/facade.md#two-coffees),” Solomiia recalled.

“Today we opened it up to see who does what inside.”

### Add a third listener

Iryna wants a cancellation log. Add it just for No. 19 without editing the rule, the operation or the two existing listeners. How can you prove the log sees the updated state?

```python
third = Order(19)
journal = []


def record(event):
    assert third.status == "cancelled"
    journal.append(event)


assert can_cancel(third)
assert third.status == "queued"
assert request_cancel(third, [*listeners, record])
assert not request_cancel(third, [*listeners, record])
assert journal == [Cancelled(19)]
print(bar, board, journal)
```

```text
[17, 19] [17, 19] [Cancelled(number=19)]
```

The assertion inside `record` will fail if the event is sent too early. The second click produced no duplicate entry. In this exercise the function checks ticket No. 19 specifically.

### Back to the noise of the grinder

The first listener is offline. The second is working. Will the second get the message? Will asking for cancellation again help?

```python
fourth = Order(20)
received = []


def offline(event):
    raise ConnectionError("offline")


try:
    request_cancel(fourth, [offline, received.append])
except ConnectionError:
    print(fourth.status, received)

print(request_cancel(fourth, [received.append]), received)
```

```text
cancelled []
False []
```

“There’s my second click,” Solomiia said. “I press it and it’s still quiet.”

Anna circled the empty brackets.

“You were right. I’ve learnt how to avoid cancelling twice. I still lost the message.”

In this simple loop the first listener’s exception stopped delivery. The state had already changed. Handling each listener’s failure separately can give the others a chance.

Try this with a fresh ticket. Keep the event and record which listener still needs it.

```python
def deliver(event, listeners):
    failed = []
    for listen in listeners:
        try:
            listen(event)
        except ConnectionError:
            failed.append(listen)
    return failed


fifth = Order(21)
event = cancel(fifth)
received = []
failed = deliver(event, [offline, received.append])
print(fifth.status, len(failed), received)
```

```text
cancelled 1 [Cancelled(number=21)]
```

Only the failed listener needs another delivery attempt. We still have the event in memory.

If a message must survive a restart, store the event in the same transaction as the order change. A separate process can then retry delivery, and recipients need to recognise duplicates. This exercise keeps everything in memory and processes requests one at a time.

### Change the setting

For each case identify the rule, the person or system carrying out the action and everyone who needs the result. Think of a message that would be untrue if sent the moment someone clicked a button.

1. **Theatre.** Someone wants to return a ticket. In this exercise returns are allowed before the performance starts if the ticket hasn’t been scanned.
2. **Library.** A reader asks to renew a book. Another reader already has a hold on it.
3. **River gauge.** After correcting an error, an operator asks to publish a revised water level. Only verified observations may be published in this exercise.

<details markdown="1">
<summary>How Anna worked through the three cases</summary>

At the theatre the rule checks the time and admission status. The ticketing system voids the ticket and informs the box office and seating system. Saying “money refunded” also requires confirmation of the refund.

At the library the hold prevents renewal. The due date stays unchanged. Explain the refusal to the reader. There was no “loan renewed” event.

At the gauge, check the quality flag. The publication service records a new version of the observation. The map and chart can then refresh. The observation time stays the same. The record version has changed.

</details>

Taras sent Solomiia a short message. “How was it?” She sent him a picture of the bag covered in notes.

“And the cookie?” came the reply.

Solomiia broke it in two. She put one half back in the bag and wrote “For you” on the flap.

Maksym eased the photograph out from under the bag.

“There’s a crumb on it.”

“Leave it,” Anna said. “We’ll remember where we signed it.”

### Eleven ways to divide the work

Start with the row that describes your problem. The last row leads to a comparison.

| What hurts | Pattern |
|---|---|
| Checks are nested one inside another, and you cannot reorder them | [Chain of Responsibility](chain_of_responsibility.md) |
| Requests need to be stored, queued or passed to a receiver | [Command](command.md) |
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

**Next.** Before breakfast can be cancelled, the café has to accept it. Who checks opening hours, delivery distance and payment, and when should the checks stop? [Chain of Responsibility](chain_of_responsibility.md#first-refusal).

<!-- links -->

## Related pages and links

- **In this book:** [Strategy Pattern in Python: Example Instead of if/elif](strategy.md) · [Observer Pattern in Python: Example with Events](observer.md) · [Strategy vs State Pattern, Observer vs Mediator in Python](comparison.md)
- **Python Fundamentals:** [Callback — who decides what counts?](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_callback/)
