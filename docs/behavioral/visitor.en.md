---
title: "Visitor Pattern in Python: Example with singledispatch"
description: "The Visitor pattern in Python: new operations without changing classes, double dispatch, singledispatch, match, an example and UML."
---

# Visitor Pattern in Python: Example with singledispatch

## Friday. What goes in the third box? { #packing }

On Anna’s desk at [Bread Basket](template_method.md#empty-reports) lay three lines from Marta Petrivna’s list. Borshch, uzvar, borshch. Solomiia put the two old labels Iryna had sent beside them.

“For packing I need one line for each item,” Marta Petrivna said. “And what will you put in the report? Three lunches?”

“Two portions and a bottle,” Anna replied. “Let me show you how we used to handle this.”

She opened her notebook from her days at Smachno. Methods in several colours of ink crowded the margins beside the dish and drink classes. Accounting had once needed a tax calculation, the kitchen a preparation time. Anna picked up a pen.

“We’ll add `pack()` and `unit()` to both classes. Two short methods each.”

“Why’s this page folded over?” Solomiia opened an old exercise.

All figures in the exercise are fictional. Predict which of the two calculations will stop at the drink.

```python
class PlainDish:
    def __init__(self, price):
        self.price = price

    def tax(self): return round(self.price * 0.2)
    def cook_minutes(self): return 15
    def calories(self): return 300


class PlainDrink:
    def __init__(self, price):
        self.price = price

    def tax(self): return round(self.price * 0.2)
    def cook_minutes(self): return 2


order = [PlainDish(120), PlainDrink(35)]
print("tax:", sum(item.tax() for item in order))
try:
    print("calories:", sum(item.calories() for item in order))
except AttributeError as error:
    print("AttributeError:", error)
```

```text
tax: 31
AttributeError: 'PlainDrink' object has no attribute 'calories'
```

“Now I remember. I added calories to the dish. Went to make tea, came back and thought I was done.”

“Could the uzvar have zero calories?”

“We don’t know. Put zero there and the numbers will add up. Nobody will notice we forgot drinks.”

Anna turned Marta Petrivna’s request into a table.

| Item | Packing | Reporting unit |
|---|---|---|
| Dish | Box | Portion |
| Drink | Bottle | Bottle |

“I keep working across rows. I open the dish class and add everything it needs. Then the drink. But Marta Petrivna’s asking for a whole column.”

She covered the other headings with her hand, leaving just Packing visible.

“I’ll write a separate function. If it’s a dish, use a box. If it’s a drink, use a bottle.”

“And for the second column?”

“I’ll ask what kind of item I’ve got all over again. And again for every new column.”

For two simple checks this would work perfectly well. Anna tried to avoid repeating the type check in every operation. She wrote `item.pack()` and crossed it out. She wrote `packing(item)` and crossed that out too.

“A dish knows perfectly well it’s a dish. But then I have to teach it about every report we write. Move the reports outside and each one has to recognise a dish on its own. How can I let each side keep just the half of the answer it already knows?”

Solomiia turned a label over. Someone had written “Kitchen” on the back.

“When people come here to collect signatures, do you explain what they should write down or just show them where the accountant sits?”

“I point them to her office. One person comes to check invoices, another to take inventory. Same office…”

Anna looked at the two lines she’d crossed out.

“What if I introduce the item to whoever’s come in? A dish says ‘This way for dishes’, a drink says ‘This way for drinks’. Each person brings their own instructions for what to do once they’re through the door!”

“And what will you add to the dish tomorrow when someone wants another report?”

“Nothing. If I’ve really understood this, I’ll prove it with the second column.”

That’s **Visitor**. Anna adds an `accept` method once to each kind of item. It passes the item itself to the appropriate visitor method. From then on she can add a new operation separately.

## The operation apart, the menu apart

Run the blocks in order with Python 3.10+. Each row here represents one physical unit. In this exercise every dish goes in a box and every drink in a bottle. The `price` values come from the practice menu. They don’t represent the foundation’s expenses.

> Trace the second row. Which object receives the `accept` call? Who writes the label for the bottle?

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Dish:
    name: str
    price: int

    def accept(self, visitor):
        return visitor.visit_dish(self)


@dataclass(frozen=True)
class Drink:
    name: str
    price: int

    def accept(self, visitor):
        return visitor.visit_drink(self)


class PackingVisitor:
    def visit_dish(self, dish):
        return f"BOX: {dish.name}"

    def visit_drink(self, drink):
        return f"BOTTLE: {drink.name}"


items = [Dish("borshch", 120), Drink("uzvar", 35), Dish("borshch", 120)]
packing = PackingVisitor()
print([item.accept(packing) for item in items])
```

```text
['BOX: borshch', 'BOTTLE: uzvar', 'BOX: borshch']
```

“I almost put out three boxes,” Solomiia said. “The third item goes in the second box. There’s a bottle in between.”

Two decisions happen for the uzvar. Python finds `Drink.accept` because the current item is a drink. That method explicitly names `visit_drink`. Python looks up the implementation of that name on the visitor it received. For `packing` that’s `PackingVisitor.visit_drink`. This chain is called **double dispatch**. Python doesn’t infer the type from the argument’s name.

### Anna’s promise

“Hold my notebook.” Anna handed it to Solomiia. “Make sure I don’t open either class.”

> Do two identical entries count once or twice? Do we need a visitor to add prices when every item has the same field?

```python
from collections import Counter


class UnitVisitor:
    def visit_dish(self, dish):
        return "portion"

    def visit_drink(self, drink):
        return "bottle"


units = UnitVisitor()
counts = Counter(item.accept(units) for item in items)
print(counts["portion"], counts["bottle"])
print(sum(item.price for item in items))
```

```text
2 1
275
```

`Counter` counts occurrences of each unit. Both bowls made it into the total. A plain `sum` sufficed for prices.

“Let’s try another old request from the kitchen,” Anna suggested. “How many minutes do these three items take to prepare?”

“How many free workstations have we got?” Solomiia asked.

Anna put down the pen. She hadn’t thought of that.

```python
class CookTimeVisitor:
    def visit_dish(self, dish):
        return 15

    def visit_drink(self, drink):
        return 2


timer = CookTimeVisitor()
minutes = [item.accept(timer) for item in items]
print(minutes)
print(sum(minutes), max(minutes, default=0))
```

```text
[15, 2, 15]
32 15
```

Assume each unit is prepared separately. In sequence that takes 32 minutes. If all three start together and nobody has to wait, 15 minutes elapse. The visitor returns a duration for each item. How we combine those values depends on the workflow.

### What if we can’t edit the classes at all?

“What if Iryna had sent us a library without `accept`?”

Anna wrote the same operation two ways. Look for a call to `accept` inside either function. The final loop uses the previous implementation as a reference.

```python
from functools import singledispatch


@singledispatch
def label(item):
    raise TypeError(type(item).__name__)


@label.register
def _(item: Dish):
    return f"BOX: {item.name}"


@label.register
def _(item: Drink):
    return f"BOTTLE: {item.name}"


def label_by_pattern(item):
    match item:
        case Dish(name=name):
            return f"BOX: {name}"
        case Drink(name=name):
            return f"BOTTLE: {name}"
        case _:
            raise TypeError(type(item).__name__)


for item in items:
    assert label(item) == label_by_pattern(item) == item.accept(packing)
print(label(items[1]))
```

```text
BOTTLE: uzvar
```

`singledispatch` chooses an implementation by the type of the first argument. New registrations can live separately. `match` tries patterns from top to bottom. For two short cases it’s handy to see them side by side. Both versions produce the same labels here.

### What changes when we add a row?

Marta Petrivna came back.

“Tomorrow our partners will send sealed kits. Borshch and uzvar inside. One line on the sheet.”

Anna drew a third row in the table. Both cells were blank.

> What happens to the old `UnitVisitor`? Which function handles a kit if there’s no registration for it?

```python
@dataclass(frozen=True)
class Kit:
    parts: tuple

    def accept(self, visitor):
        return visitor.visit_kit(self)


kit = Kit((items[0], items[1]))
try:
    kit.accept(units)
except AttributeError:
    print("visit_kit?")
try:
    label(kit)
except TypeError as error:
    print(error)
```

```text
visit_kit?
Kit
```

Each visitor that needs to support the new `Kit` type needs a `visit_kit` method. For `label` the default function ran. The `match` version also rejects the unknown type. An explicit error helped expose a missing rule.

“For the volunteer it’s one sealed package,” Marta Petrivna explained. “For my report, count the contents. Just don’t count the package itself as a third item.”

“Now I see the cost of my promise,” Anna said. “Adding a column was easy. For a new row I have to revisit the existing columns.”

**Try it.** Support kits in packing and reporting. Have each reporting method return a `Counter`, even for a single item. For kits, combine the results of calling `part.accept(self)` on the contents. Test an empty kit, two identical drinks and a nested kit. Remember [Composite](../structural/composite.md).

### Beyond the menu

- **Museum.** A painting and a sculpture each need an audio guide and shipping instructions. Which two methods will each visitor have? What will you need to reconsider if the museum accepts a video installation?
- **Foundation map.** A collection point is a point, a route a line and a service area a polygon. How would you add export and geometry checks when a third-party library owns the types?

<details markdown="1">
<summary>Anna’s reasoning</summary>

At the museum both operations would have `visit_painting` and `visit_sculpture`. A new kind of exhibit needs a decision for both the audio guide and shipping. For the map I’d start with two `singledispatch` functions if the library has distinct geometry classes. If every object has the same class and only a field distinguishes the shapes, type dispatch alone won’t tell them apart.

</details>

## Visitor: roles and diagram

The loop chooses the operation. The element (Dish or Drink) routes the call. A concrete visitor supplies both methods. The Visitor and Element interfaces in the diagram show conventions followed by the Python classes.

```mermaid
classDiagram
    direction LR
    class Visitor {
        <<interface>>
        +visit_dish(dish)
        +visit_drink(drink)
    }
    class Element {
        <<interface>>
        +accept(visitor)
    }
    Visitor <|.. PackingVisitor
    Visitor <|.. UnitVisitor
    Element <|.. Dish
    Element <|.. Drink
    Dish ..> Visitor : visitor.visit_dish(self)
    Drink ..> Visitor : visitor.visit_drink(self)
```

```mermaid
sequenceDiagram
    participant C as Client
    participant D as Dish
    participant V as PackingVisitor
    C->>D: accept(packing)
    D->>V: visit_dish(self)
    V-->>D: BOX: borshch
    D-->>C: BOX: borshch
```

## Friday. What changed?

Solomiia took a picture of the table. A message from Taras lit up her screen. “I’ve picked the next book. This time you draw the owl and I’ll bring the cups.”

“Real ones at last,” she said, only then realising she’d read it aloud.

Anna sent Maksym a photo of the two crossed-out lines. “Solomiia was the one giving hints today.”

“And you?”

“I knew when to stop talking.”

Marta Petrivna set the revised sheet on the table.

“Now tell me without using any names from the book. When are we changing the way we calculate something, when is the request itself changing and when do we just need to tell everyone the batch has been collected?”

**What comes next.** [How do we distinguish behavioural patterns by intent?](comparison.md)

<!-- links -->

## Related pages and links

- **In this book:** [Composite Pattern in Python: a Tree Example with UML](../structural/composite.md) · [Interpreter Pattern in Python: a Small Rule Language](interpreter.md)
- **Python Fundamentals:** [Inheritance and polymorphism in delivery quotes](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [the match statement](https://docs.python.org/3/reference/compound_stmts.html#the-match-statement)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/visitor)
