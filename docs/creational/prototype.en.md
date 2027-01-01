---
title: "Prototype Pattern in Python: copy vs deepcopy"
description: "The Prototype pattern in Python: a copy of a ready object, the difference between copy and deepcopy, dataclasses.replace, an example and UML."
---

# Prototype Pattern in Python: copy vs deepcopy

## Friday before the cinema. Who added the third stop? { #week }

Anna had her coat on when Solomiia called out from behind her monitor.

“Do you remember where Taras went last Friday?”

“Ask him. I’ll guess and you’ll write it down.”

“I did ask him. He says two stops. I’ve got three here.”

Anna took her coat off.

[The sheet from that morning’s exercise with Taras](builder.md#route) lay on the desk. Nothing on it had changed. Solomiia was showing her something else entirely. A test version of a weekly plan with a list of stops under each day.

“I used last week as a template,” Anna said. “Changed the week number. Added a third stop for next Friday. The agent even checked that we had two different plans. Look, the numbers are different.”

Solomiia opened them side by side. Both Fridays showed A, B and C.

“If I take C off the old one, where will we be going next Friday?”

“Don’t touch it yet.”

Anna retraced her steps with made-up data. She called the weeks 1 and 2 and the stops A, B and C. Each block in this scene runs on its own.

**Predict the last line first.** The `is` operator checks whether two names refer to the very same object. What exactly did the agent test by comparing `new` with `old`?

```python
from copy import copy

old = {"week": 1, "days": {"fri": ["A", "B"]}}
alias = old
new = copy(old)
new["week"] = 2

print(alias is old, new is old)
print(old["week"], new["week"])
print(new["days"] is old["days"])

new["days"]["fri"].append("C")
print(old["days"]["fri"])
```

```text
True False
1 2
True
['A', 'B', 'C']
```

“If I’d just given one plan two names, the number would have changed on both. If the two plans were independent, that third stop couldn’t have turned up here. How many plans have I actually got?”

Anna covered one plan with her hand. Then the other.

“Two,” she said. “But how many Fridays?”

> Draw two weeks. How many separate lists of stops do you need to explain everything you saw, including the different week numbers?

Solomiia took the storeroom key off its hook and laid it on the desk.

“Are we doing [keys again](abstract_factory.md#b7)?” Anna asked.

“Make me a spare.”

“Here.” Anna put a pencil beside the key.

“Lovely. I’ve unlocked the storeroom with my key and put a chair in there. You open it with yours. What do you see?”

“A chair. You didn’t make me a second storeroom when you… Oh.”

Anna went back to her drawing. She rubbed out one Friday and drew a second arrow to the one that remained.

“Each week has its own cover. I can write a different number on mine. But when I add a stop, I follow the arrow. And we both end up at the same list.”

“What if we copied the list of days as well?”

Anna drew two calendars. She stopped at Friday.

“Both calendars could still lead to the same list. I need a sheet of my own where I’m actually going to write.”

### What got separated?

`alias = old` gives the same plan another name. A **shallow copy** made with `copy(old)` creates a new outer dictionary. At first, the values in both dictionaries refer to the same objects. Assigning a new week number replaces one reference. Calling `append` changes the list itself.

In this example a **deep copy** made with `deepcopy(old)` also creates a separate dictionary of days and separate lists of stops. Compare the first two lines of output. How far did Anna’s manual attempt get?

```python
from copy import copy, deepcopy

old = {"week": 1, "days": {"fri": ["A", "B"]}}
half = copy(old)
half["days"] = copy(old["days"])
print(half["days"] is old["days"])
print(half["days"]["fri"] is old["days"]["fri"])

new = deepcopy(old)
assert new == old and new is not old
assert new["days"]["fri"] is not old["days"]["fri"]
new["week"] = 2
new["days"]["fri"].append("C")
print(old["days"]["fri"])
print(new["days"]["fri"])
```

```text
False
True
['A', 'B']
['A', 'B', 'C']
```

“So I’ll take a deep copy of what’s on the screen now,” Solomiia began.

“And you’ll still have the third stop in both. Wait. Let’s check last Friday against the signed sheet first.”

Copying can’t restore an earlier state. The second experiment starts with a clean example.

### Can you copy a signature?

Marta Petrivna was standing in the doorway.

“Anna, when did I find time to approve next week?”

The green tick was there on the test copy.

“When I copied your yes,” Anna said. “And I was so sure I’d finally got it right.”

In the margin she wrote three words. **Keep. Separate. Reset.**

That’s how Anna arrived at **Prototype**. An existing plan serves as a model. Its `for_week` method defines how to make a new plan from it. The stops start out the same and can be edited independently. The week number is supplied afresh. Approval has to be obtained again. Choosing between `copy` and `deepcopy` is only part of that decision.

```python
from copy import deepcopy
from dataclasses import dataclass, replace


@dataclass
class Plan:
    week: int
    days: dict[str, list[str]]
    approved: bool = False

    def for_week(self, week):
        return replace(self, week=week, days=deepcopy(self.days),
                       approved=False)


old = Plan(1, {"fri": ["A", "B"]}, approved=True)
new = old.for_week(2)
new.days["fri"].append("C")
assert old.days["fri"] == ["A", "B"]
assert old.approved and not new.approved
print(old.week, old.approved, old.days["fri"])
print(new.week, new.approved, new.days["fri"])
```

```text
1 True ['A', 'B']
2 False ['A', 'B', 'C']
```

“Where does that leave [Builder](builder.md#route)?” Solomiia asked.

“We still need it. If a new distribution point calls tomorrow, I won’t know what they need yet. I can start from an existing plan and build the final route once I’ve got all the answers.”

### Try the idea somewhere else

1. **A river basin map.** Two maps use the same read-only elevation model but different elevation colours. What happens if you edit the list of colours on one map? Do you need a second copy of the entire raster?
2. **A photo book.** Two pages deliberately share one list of captions. Start with `from copy import deepcopy`. Set `captions = ["Lviv"]`, then `book = [captions, captions]`. After `other = deepcopy(book)`, append a line to `other[0]`. What will you see in `other[1]` and in `book[0]`?
3. **A cinema ticket.** You want yesterday’s seats for a new screening. What can you suggest from a previous booking? What must you check or obtain again?

<details markdown="1">
<summary>Check your answers</summary>

The maps can have separate palettes and share a read-only elevation source. In the photo book both new pages show the extra line. The original book stays unchanged. During one call, `deepcopy` remembers the objects it has already copied. The link between the two pages survives inside the copy. At the cinema you can suggest the same seats, but you have to check availability for the new screening. The ticket number and payment confirmation belong to the previous purchase.

</details>

Her phone buzzed in her coat pocket. It was Maksym.

*I’m here. Shall I get you some tea?*

Anna typed “same as last time” and smiled.

*Yes. No lemon this time, though.*

## From Anna’s old notebook. Repeat order

In the Smachno exercise Olena wants yesterday’s order again. Run the first two blocks together. Look for two different mistakes. What changed in the history, and what went missing from the new order?

```python
class SimpleOrder:
    def __init__(self, customer, items, day, note=""):
        self.customer, self.items = customer, items
        self.day, self.note = day, note


yesterday = SimpleOrder("Olena", ["borscht", "uzvar"], "Mon", note="allergic to nuts")
today = yesterday
today.day = "Tue"
print("yesterday's order was on", yesterday.day)
```

```text
yesterday's order was on Tue
```

The assignment did not create a second order, only a second name for the same one. The history is spoiled. The second attempt is to create a new one and carry the fields over by hand.

```python
today = SimpleOrder(yesterday.customer, yesterday.items, "Tue")
print("note:", repr(today.note))
```

```text
note: ''
```

> 🤔 **Predict first:** the field with the allergy got lost, because it was added later and the "Repeat" button was forgotten. Who knows the full list of the fields of an order: the button, or the order itself?

The order itself. So you should ask the order for a copy. This is called **Prototype**: a new object is born by copying a ready sample.

## The order copies itself

First we deliberately change a shared list. Will the deep copy contain the pampushky? Notice exactly when we call `clone()`.

```python
import copy


class Order:
    def __init__(self, customer, items, day):
        self.customer = customer
        self.items = items                 # nested list
        self.day = day

    def clone(self):
        return copy.deepcopy(self)         # deep copy: its own lists


yesterday = Order("Olena", ["borscht", "uzvar"], "Mon")

shallow = copy.copy(yesterday)             # shallow
shallow.items.append("pampushky")
print("original after shallow:", yesterday.items)

today = yesterday.clone()                  # deep
today.day = "Tue"
today.items.append("varenyky")
print("original:", yesterday.items, yesterday.day)
print("copy:    ", today.items, today.day)
```

> 🤔 **Predict first:** we add garlic bread only to `shallow.items`. What do we see in `yesterday.items`?

```text
original after shallow: ['borscht', 'uzvar', 'pampushky']
original: ['borscht', 'uzvar', 'pampushky'] Mon
copy:     ['borscht', 'uzvar', 'pampushky', 'varenyky'] Tue
```

<details markdown="1">
<summary>Check yourself</summary>

The pampushky appear there too, and in the deep copy made after the change. `copy.copy` copied the order, but the two orders share one list of dishes.

</details>

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph SH ["copy.copy: shallow"]
        direction LR
        Y1["yesterday"] --> L1["list of dishes"]
        S1["shallow"] --> L1
    end
    subgraph DP ["copy.deepcopy: deep"]
        direction LR
        Y2["yesterday"] --> L2["list of dishes"]
        T2["today"] --> L3["its own list"]
    end
    SH ~~~ DP

    class Y1,S1 step
    class L1 error
    class Y2,T2,L2 step
    class L3 success
```

## Shorter: dataclasses.replace

These dishes are stored as a tuple of strings. Both the tuple and its strings are immutable, so they can be shared safely.

```python
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class FrozenOrder:
    customer: str
    items: tuple
    day: str
    note: str = ""


monday = FrozenOrder("Olena", ("borscht", "uzvar"), "Mon", note="allergic to nuts")
tuesday = replace(monday, day="Tue", items=monday.items + ("varenyky",))
print(tuesday.day, tuesday.items, "|", tuesday.note)
print(monday.day, monday.items)
```

```text
Tue ('borscht', 'uzvar', 'varenyky') | allergic to nuts
Mon ('borscht', 'uzvar')
```

## Prototype: roles and diagram

| Card | |
|---|---|
| **Intent** | Create new objects by **copying** a ready sample, not from scratch |
| **Task in "Smachno + Taxi"** | The "Repeat order" button: take yesterday's order, change the date and perhaps one dish. Building it again takes a long time, and if you copy it by hand, field by field, it is easy to forget the nested lists |
| **Participants** | `Prototype` (the `clone()` method); `ConcretePrototype` (the order); a client that clones the object and changes the copy |
| **When to use it** | the object is expensive to create (a database query, complex setup), and you need similar copies; a set of order "templates" |
| **When not to use it** | the object is simple: calling the constructor is easier |
| **The Pythonic way** | `copy.deepcopy(obj)` or `dataclasses.replace(obj, field=...)`; your own `__deepcopy__` if some part must not be copied |

**The canonical GoF structure**, with the roles named as in the books:

```mermaid
classDiagram
    direction LR
    class Client {
        +operation()
    }
    class Prototype {
        <<interface>>
        +clone() Prototype
    }
    Client --> Prototype : clone()
    Prototype <|.. ConcretePrototype1
    Prototype <|.. ConcretePrototype2
```

**In "Smachno + Taxi":**

```mermaid
classDiagram
    direction LR
    class Prototype {
        <<interface>>
        +clone() Prototype
    }
    class Order {
        +str customer
        +list items
        +str day
        +clone() Order
    }
    Prototype <|.. Order
    Order ..> Order : clone() creates a copy
```

## Check your understanding

<details markdown="1">
<summary>If we changed <code>shallow.day</code>, would the day of the original change?</summary>

No. Assignment gives the copy a new value of the field. Even the day string may be shared before assignment. Rebinding one field affects only its owner. Mutating a shared list with `append` is visible through both orders.

</details>

<details markdown="1">
<summary>Does <code>dataclasses.replace</code> make a deep copy?</summary>

No. The fields you do not mention go into the new object as they are, so a nested list is shared. A tuple can still contain mutable lists. Check its contents too.

</details>

<details markdown="1">
<summary>An order holds a <code>threading.Lock</code>. What does <code>deepcopy</code> do?</summary>

It fails with `TypeError`: a lock cannot be copied. Then you write your own `__deepcopy__` or keep such resources out of the object.

</details>

**Change one requirement.** The order now has a payment number. Should the copy inherit it too? Where do you write this rule?

**What comes next.** A prototype makes a second object out of the first. And if there must be no second one at all: [singleton](singleton.md).

<!-- links -->

## Related pages and links

- **In this book:** [Builder Pattern in Python: Example, UML and dataclass](builder.md) · [Memento Pattern in Python: Undo with Snapshots](../behavioral/memento.md) · [Factory Method vs Abstract Factory vs Builder in Python](comparison.md)
- **Python Fundamentals:** [Who owns the receipts? Classes and instances](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/)
- **Python documentation:** [`copy`](https://docs.python.org/3/library/copy.html) · [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/prototype)
