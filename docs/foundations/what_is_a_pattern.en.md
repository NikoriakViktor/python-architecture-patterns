---
title: "What Is a Design Pattern? The 23 GoF Patterns Explained"
description: "What a design pattern is in simple words: a Python example, the three groups of the 23 GoF patterns, a short history and when a pattern is not needed."
---

# What Is a Design Pattern? The 23 GoF Patterns Explained

## Wednesday. Who’s thirty hryvnias short? { #wednesday }

[On Tuesday](../tuesday.md) Solomiia had asked Anna how she knew the price of a kilometre. On Wednesday morning Anna wrote another question in the margin of her notebook. “How much will the driver get?”

At half past eight Marta Petrivna put the Bread Basket report in front of Anna and showed her two screenshots.

“Yesterday’s food parcel run, number seventy-three. The receipt says ninety. The driver sees sixty. I have to approve the charity’s expenses by noon. What did we promise him?”

“Has he been paid yet?”

“I’ll check with our partner’s accounts team. Could you call the driver? Solomiia’s got his number.”

On her way to breakfast at Smachno, Anna put together an example without names, addresses or phone numbers. She kept the distance, the rate and the two amounts.

Maksym was just setting two coffees on the table. He had to move one. Anna’s laptop took up almost the whole of their little table.

“I’ve got about forty minutes today,” he said. “Then I’m off to buy a frame.”

“I thought you hadn’t decided where to hang it.”

“The kitchen. Twice over breakfast I turned round to look at a blank wall.”

Anna smiled.

“Forty minutes will do. Yesterday I told Marta Petrivna it was a five-minute job.”

### Three green ticks

The charity’s agreement with the carrier now included a fourth rate. A daytime delivery in the rain on this route earned the driver twelve hryvnias per kilometre plus thirty per trip. Anna reproduced yesterday’s change in a practice example.

Here’s how the receipt calculated the charge before the agent’s edit.

```python
def cost(kind, km):
    if kind == "distance":
        return km * 12
    elif kind == "partner":
        return 60
    elif kind == "night":
        return round(km * 12 * 1.2)


print([cost(kind, 5) for kind in ("distance", "partner", "night")])
# Dispatch gained a new rate on Tuesday
print(cost("rain", 5))
```

```text
[60, 60, 72]
None
```

The old function has no answer for rain. Anna showed Maksym what she’d asked the agent to do.

*Add the rain rate to the receipt. Check that five kilometres comes to ninety hryvnias and the old tests still pass.*

“Look. Ninety. Both old checks are green too. Maybe the driver’s still running yesterday’s version of the app?”

Maksym opened the agent’s changes.

“What will the driver get on our laptop?”

For now we’ll keep just the daytime distance and rain rates. This example runs on its own. Before running it, predict which of the three tests will fail.

```python
def receipt(km, kind):
    if kind == "rain":
        return km * 12 + 30
    return km * 12


def driver_app(km):
    return km * 12


assert receipt(5, "rain") == 90
assert receipt(5, "distance") == 60
assert driver_app(5) == 60
print(receipt(5, "rain"), driver_app(5))
```

```text
90 60
```

“None of them,” Anna said. “I wrote that driver test myself ages ago. Five kilometres on a dry day. Where does it say it was dry?”

She covered the last line with her finger.

“I’ll pass the rate into the app. Copy the extra thirty over there.”

Ihor sent an extract for reconciliation with the carrier’s accounts team. Anna found order 73. Five kilometres. Amount due, sixty hryvnias.

“And copy it here too,” she said, more quietly.

A message from Marta Petrivna lit up her phone. The payments hadn’t gone out yet. The accountant had set this line aside until they could confirm the amount.

Anna started typing “Found all three…” and deleted it.

“Maksym, I can show you three places where we work out the price. How can I prove there isn’t a fourth? I didn’t even know about this file until Ihor sent it.”

He pushed her coffee towards her. This time she got through several sips.

> You have a receipt, a driver’s screen and a line in a payroll file. What could you give all three so they won’t have to agree on the price all over again tomorrow?

“What did the dispatcher tell you yesterday about order forty-two?” Maksym asked.

“That they’d picked the partner rate. I told you. If we’d divided sixty by five…”

She turned back to the laptop.

“Hang on. They’d already picked the rate. By the time the order was confirmed they knew the price. Why does the accountant need to know whether it rained yesterday?”

Anna drew a small rectangle on a napkin and wrote “Confirmed · No. 73 · UAH 90” inside it. She drew three arrows leading out.

“I was going to give all three the same function. But once we’ve confirmed the price, what they need is the amount. The carrier could change the rate today. If I reprint yesterday’s receipt tomorrow, it still has to be yesterday’s receipt.”

“Where does your function go, then?”

“Where we agree on the price. Remember taking a card instead of cash at the café? We passed the checkout a payment method. Here I’ll pass in a way to calculate the charge.”

### One calculation per order

Anna recognised **Strategy**. All four functions take a distance and return an amount in whole hryvnias. The dispatcher selects the rule. The `confirm` function applies it once and returns a record of the agreed amount. The receipt displays it, the app passes it on to the driver and the report adds it to the other charges.

Run this example separately. Here a single `Charge` object lives in memory. A real system needs to store the confirmed amount with the order so it can still be retrieved after a restart.

```python
from dataclasses import dataclass


def by_distance(km):
    return km * 12


def for_partner(km):
    return 60


def at_night(km):
    return round(by_distance(km) * 1.2)


def in_rain(km):
    return by_distance(km) + 30


@dataclass(frozen=True)
class Charge:
    order_id: int
    amount: int


def confirm(order_id, km, tariff):
    return Charge(order_id, tariff(km))


def receipt(charge):
    return f"{charge.order_id}: {charge.amount} UAH"


def driver_app(charge):
    return charge.amount


def report(charges):
    return sum(charge.amount for charge in charges)


rain = confirm(73, 5, in_rain)
assert receipt(rain) == "73: 90 UAH"
assert driver_app(rain) == 90
assert report([rain]) == 90

first = confirm(41, 5, by_distance)
second = confirm(42, 5, for_partner)
assert first.amount == second.amount == 60
assert report([confirm(43, 6, by_distance), confirm(44, 6, for_partner)]) == 132
assert confirm(45, 5, at_night).amount == 72
print(receipt(rain), driver_app(rain), report([rain]), sep=" | ")
```

```text
73: 90 UAH | 90 | 90
```

“What if all three say sixty?” Maksym asked. “They’d still agree.”

“That’s why I kept ninety in the test. Solomiia checked the amount against the agreement before I gave the agent the task.”

**Try breaking it.** Remove the surcharge in `in_rain`. Will the three results still agree? Which test catches the mistake first? Put the surcharge back. Now, after creating `second`, add a new rule, `def new_partner(km): return 65`, and confirm another order with it. Check that `second.amount` is still 60.

Changing the wording on a receipt means editing `receipt`. Changing the surcharge means editing the pricing rule. Those are two different reasons to change. Anna will meet them again in [SOLID](solid.md). We can pass a new rate function into `confirm` without editing it. We’ll still need to add the option to the dispatch menu.

### Before lunch

“I’d send it to Ihor now,” Maksym said, checking his watch.

“I’ve still got one call to make.”

Anna dialled the driver.

“Hello, this is Anna from Bread Basket. Could you tell me when you first saw sixty?”

“When I marked it delivered. It said ninety when I took the job. That’s why I took it. I’ve got an empty van all the way back.”

Anna circled the word “confirmed” on the napkin. Now she knew when the driver had made his decision.

Maksym was already putting on his jacket.

“I’d have skipped that call too, you know.”

“I know. You just gave me permission to send the whole thing off.”

“Permission?”

“Old habit,” Anna said. “I used to want you to tell me I could go ahead.”

“And now?”

“Now I want you to save me at least one nail for Friday. I did promise to bring the spirit level.”

“I’ll buy the frame today. The nail can wait.”

He stopped at the door.

“Anna, what about those same five kilometres at night in the rain?”

She wrote 72 on the napkin and 30 beside it. Below that she put 60 and 30 in brackets and multiplied their sum by 1.2.

“Now I’ve got two perfectly good calculations and no answer for the driver.”

Once Maksym had left, Anna called Ihor.

Ihor checked the accepted order log. The carrier’s accountant corrected the entry and confirmed the driver was due UAH 90. Anna called him back. Solomiia checked the corrected extract against the receipt and Marta Petrivna approved the charity’s expense.

She sent Ihor the example separately and asked him to trace a copy of the order all the way from the driver’s acceptance to payroll. The one-off correction had bought them time to do that.

**Your turn.** Work out both totals. What decision is Anna missing? Write down one question for Marta Petrivna about the agreement before you open [Strategy](../behavioral/strategy.md).

[Thursday. Show me what it’ll look like](solid.md#thursday)

**In short.** A design pattern is a name and a scheme for a solution that repeats in different programs. It is not a library or ready code but roles: who knows what and who calls whom. There are 23 classic patterns: creational, structural and behavioral.

## A solution with a name

A **pattern** is a name for a solution that keeps coming back: "a problem of this type is solved by code of this shape". It is not a library and not ready-made code. It is a **scheme of roles**: who knows what, who calls whom, and what can be replaced.

The name gives you two things:

1. **A vocabulary.** "This is an Observer" replaces a paragraph of explanation in a code review.
2. **Known consequences.** Together with the shape you get the knowledge of what it gives and what you pay for it.

> **Predict first:** a pattern gives you a name and known consequences. Does it give you ready code to paste into your project?

<details markdown="1">
<summary>Check yourself</summary>

No. It gives you roles and the links between them. Our `by_distance` is a function, while in another project a tariff may be a class with three methods, and it is still a Strategy.

</details>

## The twenty-three GoF patterns

In 1994 Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides, the "Gang of Four" (**GoF**), described 23 patterns of object-oriented design. They are grouped by purpose:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    GOF["23 GoF patterns"]
    C["Creational<br>how to create an object"]
    S["Structural<br>how to put objects together"]
    B["Behavioral<br>who does what and how they talk"]
    C1["Factory Method · Abstract Factory<br>Builder · Prototype · Singleton"]
    S1["Adapter · Bridge · Composite · Decorator<br>Facade · Flyweight · Proxy"]
    B1["Chain · Command · Interpreter · Iterator<br>Mediator · Memento · Observer"]
    B2["State · Strategy<br>Template Method · Visitor"]

    GOF --> C
    GOF --> S
    GOF --> B
    C --> C1
    S --> S1
    B --> B1
    B1 --> B2

    class GOF warning
    class C,S,B decision
    class C1,S1,B1,B2 step
```

## A short history of patterns

| Year | Who | What | Why it matters |
|---|---|---|---|
| 1977 | Christopher Alexander | *A Pattern Language*: 253 patterns of the **architecture of buildings and towns** | the word "pattern" itself and the form "context → problem → solution" |
| 1987 | Kent Beck, Ward Cunningham | a talk at OOPSLA: Alexander's patterns applied to interfaces in Smalltalk | the idea came to programming |
| 1987 | Barbara Liskov | the substitution principle (L in SOLID) | the rule of correct inheritance |
| 1994 | Gamma, Helm, Johnson, Vlissides (**GoF**) | *Design Patterns*: 23 OOP patterns in C++ and Smalltalk | a shared vocabulary for the whole industry |
| 1999 | Martin Fowler | *Refactoring*: a catalog of smells and refactorings | how to get to a pattern from working code |
| 2000 | Robert Martin | the paper *Design Principles and Design Patterns* → later the acronym **SOLID** | the principles from which patterns "follow" |
| 2002 | Martin Fowler | *Patterns of Enterprise Application Architecture* | Repository, Unit of Work, Service Layer, Active Record |
| 2003 | Eric Evans | *Domain-Driven Design* | Entity, Value Object, Aggregate, Bounded Context |
| 2005 | Alistair Cockburn | hexagonal architecture (ports and adapters) | a business core that does not depend on infrastructure |
| 2008 | Robert Martin | *Clean Code* | smells G1–G36, F.I.R.S.T. |
| 2012–2017 | Robert Martin | the article and the book *Clean Architecture* | the 4 circles and the dependency rule |
| 2020 | Harry Percival, Bob Gregory | *Architecture Patterns with Python* ("Cosmic Python") | all of the above, in Python with pytest |

You can see a trend: patterns moved up **from the level of classes to the level of systems**. This chapter goes in the opposite direction: first the big frame (clean architecture), then the language of diagrams (UML), then the bricks (GoF), and finally how to put it all together on code you have already written.

## How each pattern is described in this book

The chapter [Classes and instances](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/) taught you to **design** a class first and write it afterwards, using a class card (what it is / what it knows / what it can do / what its rules are / what it does not do). A pattern gets the same kind of card:

| Card field | Question |
|---|---|
| **Intent** | What problem it solves, in one sentence |
| **The problem in "Smachno + Taxi"** | Where exactly it came up in our system |
| **Participants** | Which roles (classes or functions) there are, and what each one knows and can do |
| **When to use it** | Signs in the code that the pattern will pay off |
| **When not to use it** | When it will only add one more layer to read |
| **The Pythonic way** | How to do the same with Python's own tools, often without classes |

After that come a **UML class diagram** (the structure), an **interaction diagram** (how the roles talk at run time), the **code** and the **output**.

!!! note "Python is not Java"

    Most GoF patterns were described for languages where you cannot pass a function as a value or create a class "on the fly". In Python, functions are first-class objects ([Functions as first-class objects](https://nikoriak.dev/python-fundamentals/en/03_functions/04_function_objects/)), and there are duck typing, generators, decorators and modules. That is why some patterns shrink to a few lines in Python or are built into the language. For each pattern, the part "The Pythonic way" shows this shorter form. You still need to know the classic form: you will meet it in Django, in FastAPI, in libraries and at job interviews.

## When you do not need a pattern

If there were one tariff that did not change for years, a single function would be better: it is shorter to read. A pattern pays off when a change **repeats**. That is why the order in this book is always the same: first the pain, then the shape, and only then the name.

## Check your understanding

<details markdown="1">
<summary>What did Anna recognise in the version using strategies?</summary>

She recognised the roles. The context (`confirm`) calls a pricing function (`by_distance` or `in_rain`) through the same interface.

</details>

<details markdown="1">
<summary>A project has no named pattern at all. Is that bad architecture?</summary>

Not necessarily. Code can separate what changes well without the word Strategy. It is bad when the same change touches many places every time.

</details>

<details markdown="1">
<summary>Why did the first version return <code>None</code> and not an error?</summary>

No branch matched, so the function reached the end without a `return`. Validate the rate before selecting a strategy. Never silently fall back to the distance rate.

</details>

**Change one requirement.** Marta Petrivna wants both surcharges to apply on a rainy night. Is one more function enough? And if there are five surcharges? [Decorator](../structural/decorator.md) comes back to this.

**What comes next.** Before arranging a few classes, let us decide where in the program each of them lives: [clean architecture](clean_architecture.md).

<!-- links -->

## Related pages and links

- **In this book:** [Which Design Pattern to Use: a Table from Problem to Pattern](../choosing/how_to_choose.md) · [Creational Patterns in Python and the Simple Factory](../creational/index.md) · [Structural patterns](../structural/index.md) · [Behavioral patterns](../behavioral/index.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
