---
title: "Strategy Pattern in Python: Example Instead of if/elif"
description: "The Strategy pattern in Python: interchangeable algorithms instead of if/elif, a class or a function as an argument, UML and Strategy vs State."
---

# Strategy Pattern in Python: Example Instead of if/elif

## Thursday. Two rates for one trip { #rates }

Anna did pick up [a blank card](state.md#receipts). She wrote “Partner” on it and laid it over “New”.

“Seven and a half kilometres,” Iryna reminded her. “Twelve hryvnias per kilometre on the first rate sheet. Forty for the whole trip on the second. We can use either. Which price would you show?”

“Forty. The first comes to ninety.”

“Good. Now the customer changes their mind. How much do you refund for lunch?”

Anna lifted Partner and peeked underneath.

“Why are you looking under there?” Iryna smiled.

“I’ve covered up the answer.”

She wrote “New, partner rate”. Beside it she put “Cooking, partner rate”. On the third card she ran out of room.

“I could just give the rates names and pass the name to a function,” Anna decided.

For this exercise Iryna added a night version of each rate with a 50% surcharge. Anna wrote down four prices. For the last one she worked out 40 times 1.5 on paper.

> Before running the code, suppose the partner raises the price to 46 UAH. Mentally change only the 40. The block below shows the original prices. What should a night trip cost under the agreement? What will the program show?

```python
def cost(kind, km):
    if kind == "per_km":
        return round(km * 12)
    elif kind == "partner":
        return 40
    elif kind == "per_km_night":
        return round(km * 12 * 1.5)
    elif kind == "partner_night":
        return 60
    raise ValueError(kind)

print(cost("per_km_night", 7.5), cost("partner_night", 7.5))
```

```text
135 60
```

“Sixty-nine,” Iryna said.

“The screen says sixty. I changed forty, but how could sixty possibly know it used to be forty plus a surcharge?”

Anna replaced 60 with 69. Then Iryna suggested another formula for weekends. Anna opened the same function again and stopped.

“I want you to be able to compare two ways of pricing a trip. If I make the rate a state, I lose track of lunch. If I pass a name, I have to teach the calculator every name in advance. How can it use a rule that isn’t even in it?”

She stared at the empty parentheses after `cost`. Meanwhile Maksym spread the receipts out on the table.

“Could you sort these by amount?”

“`sorted` with the amount as the key.”

“And by time?”

“Same `sorted`, different key… Wait. I don’t ask Python to add a ‘Lviv receipts by time’ mode. I give it a function that gets the time from one receipt.”

Anna crossed out “name”.

“What if I give the calculator the formula itself? It knows the distance. It can pass that to the formula and get a price back. Give me that weekend rate. I want to add it without opening up the calculator.”

### Trying a third rate

Run the blocks in order with Python 3.10+. Keep the original 40 UAH for this first experiment. Test Anna’s idea at two distances. Is the partner always cheaper?

```python
from typing import Callable

Rule = Callable[[float], int]

def per_km(km: float) -> int:
    return round(km * 12)

def partner(km: float) -> int:
    return 40

def quote(km: float, rule: Rule) -> int:
    if km < 0:
        raise ValueError("negative distance")
    return rule(km)

route = 7.5
print(quote(route, per_km), quote(route, partner))
print(quote(2, per_km), quote(2, partner))

def weekend(km: float) -> int:
    return round(km * 10)

print(quote(route, weekend))
```

```text
90 40
24 40
75
```

“For two kilometres I’d take the first one,” Iryna said, handing back the receipts. “Where did you put the weekend rule?”

“Here’s the `weekend` function. I left `quote` alone. See how I pass `weekend` without parentheses? If I wrote `weekend(7.5)`, I’d be handing it the number 75. How do you ask a number to price a two-kilometre trip?”

Anna had discovered **Strategy**. There are several ways to perform one calculation. The caller of `quote` picks one. Each follows the same agreement, `Callable[[float], int]`. Give it kilometres and get a price in whole hryvnias. The distance check is common to all three.

## A tariff you can pass around

### Who remembers the 46 hryvnias?

“Tomorrow one partner might charge forty and another forty-six. Will you write a function for each?”

Anna placed the sheets side by side.

“One formula, different numbers. I’ll give each instance its own number. At night I’ll ask the base rate to do the calculation first, then multiply the result.”

A `Protocol` describes what a tariff must be able to do. A `cost(km)` method with compatible types is enough. In `Delivery.price`, Anna passes a particular tariff’s method to the familiar `quote` function. That method already knows which object it belongs to.

> There is only one delivery in the loop. Predict the last two lines. Where in the program does the number 69 live now?

```python
from dataclasses import dataclass
from typing import Protocol

class Tariff(Protocol):
    def cost(self, km: float) -> int: ...

@dataclass(frozen=True)
class PerKm:
    rate: int

    def cost(self, km: float) -> int:
        return round(km * self.rate)

@dataclass(frozen=True)
class Partner:
    fixed: int

    def cost(self, km: float) -> int:
        return self.fixed

@dataclass(frozen=True)
class Night:
    base: Tariff
    factor: float

    def cost(self, km: float) -> int:
        return round(self.base.cost(km) * self.factor)

@dataclass
class Delivery:
    km: float
    tariff: Tariff

    def price(self) -> int:
        return quote(self.km, self.tariff.cost)

trip = Delivery(7.5, PerKm(12))
for tariff in (PerKm(12), Partner(40), Night(PerKm(12), 1.5),
               Night(Partner(40), 1.5), Night(Partner(46), 1.5)):
    trip.tariff = tariff
    print(trip.km, trip.price())
```

```text
7.5 90
7.5 40
7.5 135
7.5 60
7.5 69
```

“Nowhere!” Iryna checked the answer. “I can change forty to forty-six without having to remember the night rate.”

Here `round` rounds to a whole hryvnia at each step. Exact ties go to the even integer. A real agreement needs to specify precision and when rounding happens. Anna is comparing quotes. The amount on a confirmed receipt is stored separately.

## Marta Petrivna’s napkin

Anna dug out an old napkin. A month after [the first rate change](../foundations/what_is_a_pattern.md), Marta Petrivna had brought her the charity’s contract amendment. Those figures were different. Five kilometres at 12 UAH each, **20% extra on the drive alone** at night, and another 30 UAH for rain at any hour.

“Remember how you got 102 and I got 108?” Anna had asked.

“Did you charge the night rate on the rain too?”

> Find the extra six hryvnias without running the code. Which operation belongs last?

```python
@dataclass(frozen=True)
class Rain:
    base: Tariff

    def cost(self, km: float) -> int:
        return self.base.cost(km) + 30

road = PerKm(12)
agreed = Rain(Night(road, 1.2))
alternative = Night(Rain(road), 1.2)
print(Delivery(5, agreed).price(), Delivery(5, alternative).price())
assert agreed.cost(5) == 102
```

```text
102 108
```

The contract gives `60 × 1.2 + 30 = 102`. The alternative gives `(60 + 30) × 1.2 = 108`. The extra six hryvnias are 20% of the rain surcharge.

## Strategy or State

“Now I see three different questions.” Anna spread the cards out.

| What do I want to know? | What do I do? |
|---|---|
| Can we still cancel lunch? | [State](state.md#receipts) determines which actions are allowed at this stage |
| How should we price this trip? | Choose a strategy such as `PerKm(12)` or `Partner(40)` |
| How do we add a surcharge to the chosen formula? | A [Decorator](../structural/decorator.md) calls the wrapped tariff and adjusts its result |

All three can work together. Switching rates doesn’t mean the kitchen has started cooking. A wrapped tariff still works as a strategy.

### Who should collect the bag?

The names are illustrative. Each row holds a name, a rating and a distance from the café. Iryna asks for the nearest driver, then the highest-rated driver. Anna uses `min` both times. Why the minus sign in the second key?

```python
drivers = [("Taras", 4.9, 3.1), ("Mariia", 4.7, 1.2), ("Oleksii", 5.0, 6.0)]

def nearest(driver):
    return driver[2]

def highest_rating(driver):
    return -driver[1]

for criterion in (nearest, highest_rating):
    print(min(drivers, key=criterion)[0])
```

```text
Mariia
Oleksii
```

Of the negated ratings, −5.0 is the smallest. Anna was back at Maksym’s hint. The algorithm for finding the minimum stays the same. The function you supply determines what counts as best.

**Try it on a map.** Two roads lead to one house. The first covers 4 km in 20 minutes, the second 6 km in 12 minutes. Write two keys for `min`. If the bridge on the second road closes, where do you exclude that route?

<details markdown="1">
<summary>Anna’s answer</summary>

For pairs of `(km, minutes)` I’d use `lambda road: road[0]` and `lambda road: road[1]`. First I’d filter out closed roads. Then I’d look for the shortest or fastest open route. If none are open, I’d say so before calling `min`. A preference can’t reopen a bridge.

</details>

## Strategy: roles and diagram

| Card | |
|---|---|
| **Intent** | A family of interchangeable algorithms behind one interface; the algorithm is chosen and replaced while the program runs |
| **Task in "Smachno + Taxi"** | The same task as in section [“What Is a Design Pattern? The 23 GoF Patterns Explained”](../foundations/what_is_a_pattern.md): the delivery price by distance, a fixed one for partners, one with a night surcharge. A new tariff should not touch the order code |
| **Participants** | `Context` (the order: holds a strategy and delegates the calculation to it); `Strategy` (the interface `cost(km)`); `ConcreteStrategy` (a tariff) |
| **When to use** | several versions of one algorithm, chosen by a setting or by data; an `if/elif` that chooses a formula |
| **When not to use** | there is only one version: do not invent an interface in advance |
| **Pythonic** | **a function as an argument**: `key=` in `sorted`, `min`, `max` is a Strategy |
| **Layer** | entities (rules) |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Context {
        -Strategy strategy
        +set_strategy(strategy)
        +do_work()
    }
    class Strategy {
        <<interface>>
        +execute(data)
    }
    Client ..> Context
    Client ..> ConcreteStrategyA : chooses
    Context o-- Strategy
    Strategy <|.. ConcreteStrategyA
    Strategy <|.. ConcreteStrategyB
```

## Check your understanding

<details markdown="1">
<summary>Who should decide that the night tariff applies now?</summary>

The code that creates `Delivery`: a use case or a factory. If `Delivery` looks at the clock itself, the `if/elif` comes back.

</details>

<details markdown="1">
<summary>Can you pass the function <code>weekend</code> to <code>Delivery</code>?</summary>

Pass it directly to `quote`. This `Delivery` expects an object with a `cost` method. Accessing `weekend.cost` raises `AttributeError`.

</details>

<details markdown="1">
<summary>Where have you already used a strategy without naming it?</summary>

In `sorted(..., key=...)`: the sorting is the same, and you pass the rule of comparison.

</details>

**Change one requirement.** An external service reports the weather. How can you compare both rates using the same observation even if the rain stops between calculations? Check how many times you call the service.

Solomiia sent a photo of the book with two owls on the first page. “I thought he meant read the line again. He meant the entire book.”

Anna showed Maksym the photo.

“Please don’t tell me you want to start over too.”

“Tomorrow at ten, right where you left off. I marked the page.”

Before leaving the Bread Basket office, Iryna took a printout and an error message from her bag. Anna had asked the café owner to bring an old example for a session with Solomiia.

“The dishes report and the drivers report. I asked for both to say “no data” when there’s nothing to report. Why does one still crash?”

Anna opened two functions and traced the identical lines with her finger.

“I copied the whole procedure just to change two steps.”

**What comes next.** [How can we keep the sequence and vary individual steps? Template Method](template_method.md#empty-reports).

<!-- links -->

## Related pages and links

- **In this book:** [State Pattern in Python: State Machine Example](state.md) · [Template Method Pattern in Python: Example and UML](template_method.md) · [Functions Instead of Classes in Python: Callable and partial](../foundations/functions_instead_of_classes.md)
- **Python Fundamentals:** [Strategy — choose a discount at checkout](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_strategy/)
- **Python documentation:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol) · [functional programming](https://docs.python.org/3/howto/functional.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/strategy)
