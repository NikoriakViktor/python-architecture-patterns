---
title: "Chain of Responsibility Pattern in Python: Example and UML"
description: "The Chain of Responsibility pattern in Python: independent checks one after another, stopping the chain, UML and a list of functions."
---

# Chain of Responsibility Pattern in Python: Example and UML

## Tuesday. Who needs to know about kilometre eighteen? { #first-refusal }

Taras finally came for [his half of the cookie](index.md#breakfast). Solomiia handed him the bag.

“Careful. There’s a whole lesson on there.”

He read “For you” on the flap, looked inside and handed it back.

“Here.”

“You haven’t taken it yet.”

“I want to cut out the bit you wrote. Got any scissors?”

While Solomiia looked for scissors, Iryna set two empty cups in front of Anna. She labelled one “Counter” and the other “Payment review”.

“You’ve learnt how to cancel breakfast. Which orders would you accept in the first place?”

They agreed on three rules for the exercise. Smachno opens at 10 a.m. and is closed from 10 p.m. Delivery covers up to and including 15 km. Payment must be confirmed before acceptance. The ticket already holds all the data. The payment check reads a flag. No money changes hands.

“Give me three conditions and I’ll nest them,” Anna said. “Whoever looks at the ticket should get the same answer.”

Before running the code, predict what the customer gets at 23:00. Then change only the time to 13:00. Assume the hour and distance are valid inputs. Run the five Python blocks in order.

```python
def first_try(order):
    if 10 <= order["hour"] < 22:
        if order["km"] <= 15:
            if order["paid"]:
                return "accepted"
            return "unpaid"
        return "too far"


late = {"hour": 23, "km": 18, "paid": False}
far = {"hour": 13, "km": 18, "paid": False}
print(first_try(late))
print(first_try(far))
```

```text
None
too far
```

“Eleven at night and the program says nothing,” Solomiia said.

Anna added `return "closed"` at the bottom. Without it the function reached the end and returned `None`.

“Now the daytime ticket.” Iryna slipped it under the cup marked “Counter”. “What would you tell someone about to pay?”

“We don’t deliver eighteen kilometres away. Why ask someone to pay for something we won’t bring them?”

Iryna moved the same ticket under “Payment review”.

“I’m looking for orders with no payment confirmation. Why is this ticket filed under delivery problems?”

“Because I haven’t got to payment yet.”

Anna swapped the two conditions. Payment review now showed “unpaid”. So did the counter.

“I’ll write two functions.”

“Tomorrow the delivery limit drops to twelve kilometres. Where do you change it?”

Anna pointed to two places. Iryna said nothing. Anna added a third heading herself. “Pickup.” She had to cross out distance beside it.

“If I keep one function, someone always gets the wrong message. If I write three, each gets its own version of the rules. I haven’t changed a single rule. Why am I rewriting all three?”

She handed the ticket back.

> Both staff members will decline the order. What gives each of them a reason to stop? What can stay fixed on the ticket and what needs to move?

Solomiia brought the scissors. Taras cut out “For you” and slipped it inside his phone case. Three narrow strips of paper were left on the table.

Maksym put a finger on the end of one strip to keep it from blowing away in the draught.

“You keep moving the ticket. Who’s got the scissors?”

Anna wrote “Hours”, “Address” and “Payment” on the strips. She slid the ticket up to the first one.

“One in the afternoon. Go on. Eighteen kilometres. Stop.”

She turned the last strip face down.

“Did the payment go through?” Maksym asked.

“At the counter I haven’t checked that yet. Even if you and I can see the answer on paper.”

Anna swapped the last two strips.

“Now I’m reviewing payments. The time is fine. No confirmation. Stop. I never reached the address. That’s what I had tangled up. Each strip gets one question. I decide where to put it separately. And once I have a reason to stop, I don’t even turn over the next one.”

Anna had built a **Chain of Responsibility**. In this version each link either returns a refusal or passes the request along. The order is accepted once the final check passes.

## Each check apart, the order apart

Inside `check`, the team has agreed on a meaning for `None`. This check found no problem. The outer method `handle` always returns a specific outcome. The `trace` records only the checks the ticket actually reached.

Predict both traces for the same daytime order, `far`.

```python
class Check:
    def __init__(self):
        self.next = None

    def then(self, handler):
        self.next = handler
        return handler

    def handle(self, order, trace):
        trace.append(type(self).__name__)
        problem = self.check(order)
        if problem is not None:
            return problem
        if self.next is None:
            return "accepted"
        return self.next.handle(order, trace)


class RestaurantOpen(Check):
    def check(self, order):
        return None if 10 <= order["hour"] < 22 else "closed"


class InZone(Check):
    def check(self, order):
        return None if order["km"] <= 15 else "too far"


class Paid(Check):
    def check(self, order):
        return None if order["paid"] else "unpaid"


counter = RestaurantOpen()
counter.then(InZone()).then(Paid())

desk = RestaurantOpen()
desk.then(Paid()).then(InZone())

for chain in (counter, desk):
    trace = []
    print(chain.handle(far, trace), trace)
```

```text
too far ['RestaurantOpen', 'InZone']
unpaid ['RestaurantOpen', 'Paid']
```

“You’ve got two versions again,” Maksym pointed out.

“Two sequences. I can now change the distance limit in one place, in `InZone.check`.”

Each chain has its own handler instances. The `then` method changes the `next` reference. Reusing the same first link for both chains could break the first when you build the second.

### Where does the ticket stop?

Try the late ticket, then a paid order at exactly 10:00 and 15 km, then the same order at exactly 22:00. Which ticket reaches all three checks?

```python
valid = {"hour": 10, "km": 15, "paid": True}
closing = {**valid, "hour": 22}

for order in (late, valid, closing):
    trace = []
    print(counter.handle(order, trace), trace)
```

```text
closed ['RestaurantOpen']
accepted ['RestaurantOpen', 'InZone', 'Paid']
closed ['RestaurantOpen']
```

The late ticket has three problems. The trace has one entry. That tells us nothing about whether the address and payment would have passed.

## Shorter: a list of functions

Solomiia lined up the strips.

“Why does each one need to know who’s next? I can already see the order.”

Anna took the same `check` methods without the parentheses. Each is already bound to its object, so all we need to pass it later is the order. Now the loop picks the next check.

For pickup, remove only the distance check. What happens if the customer eighteen kilometres away pays and collects the order in person?

```python
hours = RestaurantOpen().check
zone = InZone().check
payment = Paid().check


def accept(order, checks):
    for check in checks:
        problem = check(order)
        if problem is not None:
            return problem
    return "accepted"


delivery = [hours, zone, payment]
review = [hours, payment, zone]
pickup = [hours, payment]

print(accept(far, delivery))
print(accept(far, review))
print(accept({**far, "paid": True}, pickup))
```

```text
too far
unpaid
accepted
```

Anna would keep the list here. Objects with a `next` reference are useful when each handler decides how to pass a request along. A single loop handles a uniform stopping rule.

### How can we prove the next check never ran?

“You could check everything and show only the first reason,” Solomiia said. “You couldn’t tell from the screen.”

Anna wrote a check that would fail the test immediately if reached. Then Iryna asked for a separate report listing every problem on the daytime ticket. Predict why the report needs a different way of going through the checks.

```python
def must_not_run(order):
    raise AssertionError("the chain did not stop")


assert accept(far, [hours, zone, must_not_run]) == "too far"
assert accept(late, [hours, must_not_run]) == "closed"

for order in (late, far, valid, closing, {**valid, "paid": False}):
    assert accept(order, delivery) == counter.handle(order, [])
    assert accept(order, review) == desk.handle(order, [])

print([reason for check in delivery
       if (reason := check(far)) is not None])
```

```text
['too far', 'unpaid']
```

In `accept` the first `return` ends the function. The report’s list comprehension calls every check. Both reasons answer “What needs fixing?” The counter needed one answer to “Why are we stopping now?”

## Chain of Responsibility: roles and diagram

| Role | At Smachno |
|---|---|
| Request | A ticket with the hour, distance and payment flag |
| Handler | `Check.handle` decides whether to pass the ticket on |
| Concrete rule | `RestaurantOpen`, `InZone` or `Paid` checks one condition |
| Chain assembly | The counter and payment review arrange the same rules differently |
| When to skip it | Two fixed conditions may need only ordinary `if` statements |

**The ticket’s path at the counter**

```mermaid
flowchart TD
    H{"hour ∈ [10, 22)?"} -->|yes| Z{"km ≤ 15?"}
    H -->|no| A["closed"]
    Z -->|no| B["too far"]
    Z -->|yes| P{"paid?"}
    P -->|no| C["unpaid"]
    P -->|yes| D["accepted"]
```

**Class structure**

```mermaid
classDiagram
    direction LR
    class Handler {
        <<abstract>>
        -Handler next
        +then(handler) Handler
        +handle(request)
    }
    Client --> Handler
    Handler --> Handler : next
    Handler <|-- ConcreteHandlerA
    Handler <|-- ConcreteHandlerB
```

## Check your understanding

<details markdown="1">
<summary>How do you show all the reasons at once?</summary>

Do not stop at the first one: go through the whole list of checks and collect the answers that are not `None`.

</details>

<details markdown="1">
<summary>Why does <code>then</code> return <code>handler</code> and not <code>self</code>?</summary>

So that the next `then` attaches to the last link. With `self` the third check would overwrite the second.

</details>

<details markdown="1">
<summary>What is wrong with <code>chain = RestaurantOpen().then(InZone())</code>?</summary>

`then` returns `InZone`, so `chain` holds the second link, and the check of the opening hours is lost. Keep the first handler separately.

</details>

### When the strips can’t change places

1. **Cinema.** A ticket has yesterday’s date and the wrong screen number. The foyer attendant checks the date first. The usher at the door checks the screen first. What different advice will the viewer get? Why wait until all checks pass before marking the ticket as used?
2. **Library.** Renewal requires a valid library card and no holds on the book. Both conditions fail. What changes if we check holds first? When would the reader prefer to see both reasons?
3. **River gauge.** A record has an empty water level field and a stale timestamp. Can you check the numeric range before converting text to a number? Can you check the timestamp before checking for a missing level?

<details markdown="1">
<summary>Check your reasoning</summary>

The foyer attendant points out the date. The usher points out the screen. Marking the ticket as used changes its state. Wait until the checks succeed.

At the library the first response becomes “Someone has placed a hold on this book.” When planning a visit it also helps to know the card needs renewing. If access rules restrict information about holds, check permission first.

At the gauge, the time and the presence of a reading can be checked independently once the timestamp has been parsed. A numeric check needs a number. An empty field is different from a water level of zero.

</details>

**Change one requirement.** Regular customers may now pay after delivery. Replace `payment` with a rule called `paid_or_regular` in the relevant list. Why wouldn’t appending it after the old check work?

<details markdown="1">
<summary>Anna’s hint</summary>

The old check would stop the unpaid order first. The new rule can return `None` when `order.get("regular", False)` is true and return `payment(order)` otherwise.

</details>

Maksym ran a finger along the edge of the print.

“Still got the crumb?”

Anna folded the corner of the envelope over it. “Now I have.”

Iryna handed them one more exercise. A dispatcher had added uzvar to the wrong order.

“All the checks passed,” Solomiia said. “What if we send the ticket backwards?”

Anna moved the strips from right to left. The uzvar was still on the bill.

**Next.** What should we remember when adding uzvar so we can remove that exact item later? [Command](command.md#two-drinks).

<!-- links -->

## Related pages and links

- **In this book:** [Decorator Pattern in Python: Example and @decorator](../structural/decorator.md) · [Command Pattern in Python: Undo and History Example](command.md)
- **Python Fundamentals:** [Pipeline — why step order matters](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_04_pipeline/)
- **News Hub (FastAPI):** [Middleware: Layers around the App](https://nikoriak.dev/news_hub/en/06_middleware_cache_jobs/middleware/)
- **Python documentation:** [functional programming](https://docs.python.org/3/howto/functional.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/chain-of-responsibility)
