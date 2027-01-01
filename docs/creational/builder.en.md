---
title: "Builder Pattern in Python: Example, UML and dataclass"
description: "The Builder pattern in Python: a complex object step by step, a check that it is complete, UML and cases when a dataclass is enough."
---

# Builder Pattern in Python: Example, UML and dataclass

## Friday. Which sheet does Taras have? { #route }

That morning Anna found two paper clips under her keyboard. One still held a scrap of paper with [yesterday’s “7/12”](abstract_factory.md#b7) on it.

“Can I borrow those?” Solomiia asked. “Maybe now I can stop the thief who keeps making off with everything on my desk.”

“Taras?”

“The draught. Taras is over there.”

Taras sat by the window with a pencil behind his ear. Before he set off, Marta Petrivna wanted them to try planning a route on paper as the distribution points called in one by one. For the exercise they had six kits and two stops, A and B.

“Four for A,” she said. “Nobody’s picking up at B yet.”

Anna wrote the first line. The agent suggested checking immediately that all six kits had been allocated. Anna agreed. A message appeared in the window. “Two still unassigned.” She couldn’t save the line.

“I suppose once we finally reach B, I could call A back and ask how many they wanted again,” Solomiia offered.

“Very funny.”

Anna removed the check. Now the line went through. Taras slipped the sheet out from under her hand and folded it in two.

“Where are you going?”

“To A. Then home, I take it.”

“Wait, you’ve still got two kits in the van!”

“Show me where it says that on my sheet.”

Anna took the sheet back. She put the check back in. Once again she couldn’t write down four.

“Solomiia, this is going to sound ridiculous. I need to be able to save this line, and under no circumstances should I be allowed to save it like this. I’ve spent five minutes moving the same check back and forth.”

> Anna and Taras both say “save the route”. What does each want to have in hand afterwards? Which mistake could you spot during the first call?

Solomiia took a sheet of paper folded in quarters out of her folder. Tiny notes filled the margins.

“Remember my project defence? You asked me to show how I’d reached my conclusion.”

“And you brought this. There was half a table on the back.”

“How much of it did I put on the screen?”

Anna unfolded the sheet. At the top were three versions of the same heading.

“One. You kept the rest for yourself.”

She drew a line down the middle of a fresh page. On the left she wrote “For Solomiia until the next call”. On the right, “For Taras on the road”.

“You can have four out of six. He can only have six out of six. But I wouldn’t let you put minus four even on the left.”

“B’s picked up,” Marta Petrivna reminded them. “They’ll take two.”

Anna added a two on the left, copied both lines onto the right and tore off the right half for Taras.

“Change of plan,” Marta Petrivna said. “Both stops want three.”

Anna changed the four to a three. She looked up.

“Taras, what have you got now?”

He unfolded his half.

“Four and two. I’ve even put my pencil away.”

“Good,” Anna said. “At least I know exactly what I gave you. I can make a second sheet and ask you to replace the first.”

### When did the route come into existence?

Anna put the paper clips aside.

“Yesterday we had to work out which two things belonged together. Today I’ve spent all morning putting together one route. I need somewhere to make mistakes, correct them and wait for a call. And a separate step that turns all that into a sheet ready to take away.”

That’s **Builder**. It collects the parts of a future object. In this exercise `assign` checks one entry and `build` checks the whole allocation and creates an independent route. Assigning the same stop again replaces its quantity.

**Predict first.** Where will the first four kits be recorded after the failed attempt? When we change the split to three and three, what will `first.stops` show?

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Route:
    stops: tuple[tuple[str, int], ...]


class RouteBuilder:
    def __init__(self, total):
        if type(total) is not int or total <= 0:
            raise ValueError("invalid total")
        self._total = total
        self._stops = {}

    def assign(self, point, count):
        point = point.strip()
        if not point or type(count) is not int or count <= 0:
            raise ValueError("invalid stop")
        self._stops[point] = count
        return self

    def build(self):
        if sum(self._stops.values()) != self._total:
            raise ValueError("check total")
        return Route(tuple(self._stops.items()))


draft = RouteBuilder(6).assign("A", 4)
try:
    draft.build()
except ValueError as error:
    print(error)

first = draft.assign("B", 2).build()
draft.assign("A", 3).assign("B", 3)
second = draft.build()
print(first.stops)
print(second.stops)
assert first.stops == (("A", 4), ("B", 2))
assert second.stops == (("A", 3), ("B", 3))
```

```text
check total
(('A', 4), ('B', 2))
(('A', 3), ('B', 3))
```

**Try to break it.** After the first successful `build()`, change only B to three and call `build()` again. What happens to the first route? Now change A to three. Did you have to start with a blank sheet?

<details markdown="1">
<summary>Check your reasoning</summary>

Four plus three makes seven. The error stops a new route from being created. Catch the error and you can correct the draft. The first route has its own tuple of pairs of strings and integers. It holds no reference to the draft’s mutable dictionary. Here the draft lives only in memory. Saving it to disk and confirming that the driver replaced the old sheet are separate tasks.

</details>

### Where else would you need a draft?

- **A map for a report.** You choose an area, then add layers. One layer has no observation date. The report requires a date for each layer before export. Would you let the author save their work while they check the date? What happens to an already issued PDF after a correction?
- **A photo book.** After page three the photographer wants a preview. The printer accepts only even page counts. Should the printer’s rule keep you from adding a third page in the editor?
- **A cinema ticket.** You already know the film, screening and seat. What would a separate builder buy you if you could pass everything straight to the constructor?

Anna looked at the last example. A message from Maksym had just popped up on her phone.

*I picked short films this time. If we feel like leaving after the first one, at least we’ll know how it ends.*

*And if we feel like staying?*

*There are four more.*

Anna smiled and texted back that she’d go.

## From Anna’s old notebook. Where’s the courier going?

In the Smachno exercise Anna added dishes, an address, a promo code and a comment to an order. See which mistake named arguments fix and which one survives. Run the first two blocks together.

```python
class SimpleOrder:
    def __init__(self, restaurant, items, address=None, promo=None, comment=None):
        self.restaurant, self.items = restaurant, items
        self.address, self.promo, self.comment = address, promo, comment


order = SimpleOrder("Pizza Podil", [("Margherita", 210)], "SMACHNO50", "5 Khoryva St")
print("the courier goes to:", order.address)
```

```text
the courier goes to: SMACHNO50
```

Two strings are swapped, and the courier is looking for a street called SMACHNO50. The first thought is to name the arguments. That really cures the confusion:

```python
order = SimpleOrder("Pizza Podil", items=[], promo="SMACHNO50")
print("dishes:", len(order.items), "| address:", order.address)
```

```text
dishes: 0 | address: None
```

> 🤔 **Predict first:** the argument names are right now, but an order with no dishes and no address still exists. A customer really does choose dishes gradually. When exactly can you check that the order is complete?

You can check a price as soon as a dish is added. Check the completeness of the order at checkout. The example below checks the required fields.

## The draft is one thing, the order is another

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    restaurant: str
    items: tuple
    address: str
    discount: int = 0

    def total(self):
        return sum(price for _, price in self.items) - self.discount


class OrderBuilder:
    PROMOS = {"SMACHNO50": 50}

    def __init__(self):
        self._restaurant = None
        self._items = []
        self._address = None
        self._promo = None

    def from_restaurant(self, name):
        self._restaurant = name
        return self                       # return self → calls can be chained

    def add(self, dish, price):
        self._items.append((dish, price))
        return self

    def deliver_to(self, address):
        self._address = address
        return self

    def with_promo(self, code):
        self._promo = code
        return self

    def build(self):
        missing = [name for name, value in [("restaurant", self._restaurant),
                   ("dishes", self._items), ("address", self._address)] if not value]
        if missing:
            raise ValueError("missing: " + ", ".join(missing))
        discount = self.PROMOS.get(self._promo, 0)
        return Order(self._restaurant, tuple(self._items), self._address, discount)


order = (OrderBuilder()
         .from_restaurant("Pizza Podil")
         .add("Margherita", 210)
         .add("Lemonade", 60)
         .deliver_to("5 Khoryva St")
         .with_promo("SMACHNO50")
         .build())
print(order.restaurant, order.total())

def repeat_yesterday(builder):            # Director: a ready recipe of steps
    return (builder.from_restaurant("Borscht & Co")
            .add("Borscht", 120).add("Uzvar", 35)
            .deliver_to("12 Sichovykh Striltsiv St")
            .build())


print(repeat_yesterday(OrderBuilder()).total())

try:
    OrderBuilder().add("Borscht", 120).build()
except ValueError as error:
    print("ValueError:", error)
```

> 🤔 **Predict first:** the last call adds only borscht and asks for `build()` at once. What does the program print?

```text
Pizza Podil 220
155
ValueError: missing: restaurant, address
```

<details markdown="1">
<summary>Check yourself</summary>

`ValueError` with a list of what is missing: the restaurant and the address. The program did not create an incomplete order.

</details>

This `build()` rejects orders missing required fields. Calling `Order(...)` directly bypasses the check. If every creation path must enforce the rule, validate it in `Order` itself. `repeat_yesterday` plays the role of the **Director**: it knows the *order* of the steps but not how the builder carries them out. The `build()` method here is `get_result()` from the canonical diagram.

An object that assembles another object step by step and hands it over only when it is ready is called a **builder**.

## When a dataclass is enough

If all the parts are known at once, you do not need a draft. The check can go into `__post_init__`, and the fields are named in the call:

```python
from dataclasses import dataclass


# named arguments only
@dataclass(frozen=True, kw_only=True)
class QuickOrder:
    restaurant: str
    items: tuple
    address: str

    def __post_init__(self):
        if not self.items:
            raise ValueError("missing: dishes")


try:
    QuickOrder(restaurant="Pizza Podil", items=(), address="5 Khoryva St")
except ValueError as error:
    print("ValueError:", error)
```

```text
ValueError: missing: dishes
```

## Builder: roles and diagram

| Card | |
|---|---|
| **Intent** | Build a complex object **step by step** and get it only at the end, when it is complete and valid |
| **Task in "Smachno + Taxi"** | An order: the restaurant, the dishes (one or many), the address, and an optional promo code, comment and "contactless" flag. A constructor with 9 parameters is unreadable, and an order without an address must never appear at all |
| **Participants** | `Builder` (step methods that return `self`, and `build()`); `Product` (the finished immutable order); `Director` (optional: a ready recipe of steps, for example "repeat yesterday's order") |
| **When to use it** | many optional parts; integrity rules that can be checked only at the end; several representations from one process (an order → JSON, → a receipt) |
| **When not to use it** | all the data is available at once and the rules are simple: a `@dataclass` with default values and keyword arguments is already readable |
| **The Pythonic way** | `@dataclass(frozen=True)` + `__post_init__` for the checks; a Builder when the steps really happen one by one |

**The canonical GoF structure**, with the roles named as in the books:

```mermaid
classDiagram
    direction LR
    class Director {
        -Builder builder
        +construct()
    }
    class Builder {
        <<interface>>
        +reset()
        +build_part_a()
        +build_part_b()
    }
    class ConcreteBuilder {
        +build_part_a()
        +build_part_b()
        +get_result() Product
    }
    Director o-- Builder : directs the steps
    Builder <|.. ConcreteBuilder
    ConcreteBuilder ..> Product : constructs
    Client ..> Director
    Client ..> ConcreteBuilder : get_result()
```

**In "Smachno + Taxi":**

```mermaid
classDiagram
    direction LR
    class OrderBuilder {
        -str _restaurant
        -list _items
        -str _address
        -str _promo
        +from_restaurant(name) OrderBuilder
        +add(dish, price) OrderBuilder
        +deliver_to(address) OrderBuilder
        +with_promo(code) OrderBuilder
        +build() Order
    }
    class Order {
        <<dataclass frozen>>
        +str restaurant
        +tuple items
        +str address
        +int discount
        +total() int
    }
    OrderBuilder ..> Order : build()
```

```mermaid
sequenceDiagram
    participant C as Client
    participant B as OrderBuilder
    participant O as Order
    C->>B: from_restaurant("Pizza Podil")
    B-->>C: self
    C->>B: add("Margherita", 210)
    B-->>C: self
    C->>B: deliver_to("5 Khoryva St")
    B-->>C: self
    C->>B: build()
    activate B
    B->>B: check integrity
    B->>O: Order(...)
    O-->>B: order
    B-->>C: finished order
    deactivate B
```

## Check your understanding

<details markdown="1">
<summary>Why does every step return <code>self</code>?</summary>

So that you can call the next step at once: `.add(...).add(...).build()`. Without `return self` the second call would go to `None`.

</details>

<details markdown="1">
<summary>Why does <code>build()</code> turn <code>_items</code> into a tuple?</summary>

Otherwise the finished order would share a list with the builder, and the next `add` would change an order that is already placed.

</details>

<details markdown="1">
<summary>The customer mistypes the promo code. What does this code do?</summary>

It silently gives no discount: `PROMOS.get(self._promo, 0)` returns 0. It is kinder to report the mistake in `build()`.

</details>

**Change one requirement.** The minimum order is now 150 UAH. Into which method do you put the check, so that the customer does not see an error after the very first dish?

**What comes next.** Every Tuesday Olena orders the same thing. Why assemble the order again if last week's one already exists: [prototype](prototype.md).

<!-- links -->

## Related pages and links

- **In this book:** [Abstract Factory Pattern in Python: Example and UML](abstract_factory.md) · [Prototype Pattern in Python: copy vs deepcopy](prototype.md) · [Factory Method vs Abstract Factory vs Builder in Python](comparison.md)
- **Python Fundamentals:** [Properties and special methods](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/)
- **Python documentation:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/builder)
