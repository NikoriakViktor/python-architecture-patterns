---
title: "Decorator Pattern in Python: Example and @decorator"
description: "The Decorator pattern in Python: add behavior with wrappers, the order of wrappers, UML and how it differs from the @decorator syntax."
---

# Decorator Pattern in Python: Example and @decorator

## Friday evening. Does the dog cost more after ten? { #night-fare }

“Go ahead,” [Anna texted back](composite.md#bookmarks).

Her phone rang straight away.

“Do you like dogs?”

“Love them. Why did you write yourself a reminder in the margin?”

“Because the first time I tried to ask, you spent half an hour convincing me that dogs get more expensive after ten at night.”

Anna opened the notebook. Under a large “255” she’d written “definitely right” and underlined it twice.

“Hang on. Let me remember why.”

In Iryna’s old exercise, a kilometre cost 12 UAH. After ten the distance charge went up by half. A pet cost an extra 50 UAH at any hour.

“I figured every fare deserved a class of its own. For a night ride with a dog I’d inherit from both. I’d tested them both, after all.”

> Take three imaginary ten-kilometre rides. Travel at night without a dog, by day with one, then at night together. Write down the three fares before running the code.

```python
class Ride:
    def __init__(self, km):
        self.km = km

    def cost(self):
        return self.km * 12


class PetRide(Ride):
    def cost(self):
        return super().cost() + 50


class NightRide(Ride):
    def cost(self):
        return round(super().cost() * 1.5)


class NightPetRide(NightRide, PetRide):
    pass


print(NightRide(10).cost(), PetRide(10).cost(), NightPetRide(10).cost())
```

```text
180 170 255
```

“180 and 170 check out. Where did the extra 25 come from?”

Anna ran her pencil from `NightRide` to `super()`. She stopped.

“I thought I’d go straight to `Ride` here. What if I don’t?”

```python
print([cls.__name__ for cls in NightPetRide.__mro__])
```

```text
['NightPetRide', 'NightRide', 'PetRide', 'Ride', 'object']
```

“There’s the dog. For this object, the next class after `NightRide` is `PetRide`. On the way back out, I get 120 + 50 first, then 170 × 1.5. Half of fifty is my missing twenty-five.”

She reversed the order of the base classes. The fare came to 230.

“All sorted?” Maksym asked.

“There’s a child seat for thirty on the next page.”

The page held four new names. A seat on its own, a seat at night, a seat with a dog, a seat at night with a dog.

“I’ve fixed one ride. Now I have to work out the order all over again for every new name. What if I just change the price on the ride itself?”

She wrote 120, rubbed it out and wrote 180. Further down the page Iryna had asked to show the passenger both quotes side by side.

“How do I get my 120 back now? If I save every combination as a class, I’ll be writing them forever. If I keep changing the same price, I lose the very thing I wanted to compare it with.”

Maksym could hear her blowing eraser crumbs off the page.

> Leave the original quote on the table. What could you hand the next rule so it can change both the amount and the caption beneath it?

“What did you cover my note with that day?” Maksym asked.

“Tracing paper. I was drawing the route.”

Anna found a thin sheet between the pages. She’d outlined a city block in blue pencil. A street name showed through.

“Look. I can add a stop and still see the original route. And I can lay another sheet over both. The driver still sees one map.”

She held the sheet up to the light.

“I can do that with the quote. The night rule asks the ride for a price and description. It returns its own price and adds ‘night’ to the description. Then I hand the night quote to the pet rule. It doesn’t care what’s inside as long as it can ask for `cost()` and `describe()` again.”

“And the daytime quote?”

“Still under the tracing paper. I never touched it.”

Now Anna recognised **Decorator**. A wrapper takes one object and offers the same operations itself. That lets the result of one step stand in for the original object at the next step.

## Wrappers that can be stacked

```python
class BaseRide:
    def __init__(self, km):
        self.km = km

    def cost(self):
        return self.km * 12

    def describe(self):
        return f"ride {self.km} km"


class Extra:                                    # base decorator
    def __init__(self, ride):
        self.ride = ride                        # the same interface inside


class Night(Extra):
    def cost(self):
        return round(self.ride.cost() * 1.5)

    def describe(self):
        return self.ride.describe() + " + night"


class ChildSeat(Extra):
    def cost(self):
        return self.ride.cost() + 30

    def describe(self):
        return self.ride.describe() + " + seat"


class Pet(Extra):
    def cost(self):
        return self.ride.cost() + 50

    def describe(self):
        return self.ride.describe() + " + pet"


ride = Pet(Night(BaseRide(10)))                 # the order of wrappers affects the price
print(ride.describe(), "=", ride.cost())
print(ChildSeat(BaseRide(10)).cost())
```

```text
ride 10 km + night + pet = 230
150
```

### What the passenger sees

Build three quotes from one object. For the third, add a seat to a night ride with a dog. Then swap the night and pet rules. Which order breaks Iryna’s rule?

```python
day = BaseRide(10)
night = Night(day)
with_dog = Pet(night)
with_seat = ChildSeat(with_dog)

assert Night(Pet(day)).cost() == 255
assert Pet(ChildSeat(night)).cost() == with_seat.cost()
assert day.describe() == BaseRide(10).describe()
print(day.cost(), with_dog.cost(), with_seat.cost())
```

```text
120 230 260
```

“So I can still put together a bad fare,” Anna said. “At least now I can point to the line where I did it.”

Three independent yes-or-no options give eight selections including the basic ride. Anna’s original plan of naming every selection separately would take seven subclasses. Here three concrete wrappers suffice. There are still just as many selections to test.

With the [box of books](composite.md#bookmarks), Anna combined answers from several items. Here she changes the answer from a single ride. All `Extra` does is store a reference. Each concrete wrapper implements the ride methods.

### Try the idea somewhere else

1. **Photo printing.** Add a white border 1 cm wide on every side of a 10 × 15 cm print. Another operation doubles both dimensions. What size do you get in each order? Where should the border go if it must be exactly 1 cm wide on the finished print?
2. **Café.** Solomiia orders a coffee for 60 UAH. Syrup costs 10 and oat milk 15. Taras wants the same coffee without syrup. Do you have to remove anything from Solomiia’s order? Would you even write classes if the till only needed to total fixed extras?
3. **Taxi.** A voucher takes 20 UAH off. The fare must be at least 60 after all discounts. Try both orders on a six-kilometre ride with no extras.

<details markdown="1">
<summary>Open after working it out</summary>

Border then enlargement gives a 24 × 34 cm print with a 2 cm border. Enlargement then border gives 22 × 32 cm with the required 1 cm border. The outermost wrapper performs the last operation.

One base can give you two independent quotes of 85 and 75 UAH. A list of extras and `sum` will do for fixed prices. Wrappers become useful when each option also changes the description or preparation in its own way.

Six kilometres cost 72 UAH. Discount then minimum gives 60. Reverse them and you get 52. If the minimum applies even without a voucher, it makes sense as a separate outer wrapper.

</details>

## The same idea for functions

**The Pythonic way:** a decorator function adds behavior to a **function**. Here it retries when an external API fails:

```python
from functools import wraps


def retry(times):
    def decorator(func):
        @wraps(func)                            # keep the name and the docstring
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ConnectionError as error:
                    print(f"attempt {attempt}: {error}")
            raise RuntimeError("no attempts left")
        return wrapper
    return decorator


calls = iter([ConnectionError("timeout"), ConnectionError("timeout"), "7 drivers nearby"])


@retry(times=3)
def free_drivers():
    result = next(calls)
    if isinstance(result, Exception):
        raise result
    return result


print(free_drivers(), "|", free_drivers.__name__)
```

```text
attempt 1: timeout
attempt 2: timeout
7 drivers nearby | free_drivers
```

!!! note "What @ does"

    Here `@retry(times=3)` is equivalent to writing `free_drivers = retry(times=3)(free_drivers)` after the undecorated function definition. The wrapper retries a read of the driver list. Retrying a payment after a timeout could charge someone twice if the first payment went through.

    Python’s `@` syntax applies a decorator to a function or class. The result need not be a wrapper. The ride example implements the pattern without `@`.

## Decorator: roles and diagram

| Card | |
|---|---|
| **Intent** | Add responsibilities to an object dynamically by wrapping it in an object with **the same interface** |
| **Task in "Smachno + Taxi"** | The price of a ride: a base tariff, and on top of it a night surcharge, a child seat, "a pet in the car". There are dozens of combinations, and you cannot write a class for each one |
| **Participants** | `Component` (the interface: `cost()`, `describe()`); `ConcreteComponent` (the base ride); `Decorator` (holds another `Component` and has the same interface); `ConcreteDecorator` (an extra) |
| **When to use it** | behavior has to be added and combined at run time; inheritance would cause an explosion of classes |
| **When not to use it** | there is only one addition and it is permanent: put it in the class |
| **The Pythonic way** | for **functions**, `@` decorators ([Decorators](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/)): logging, caching, retries, access checks |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Component {
        <<interface>>
        +operation()
    }
    class Decorator {
        -Component wrapped
        +operation()
    }
    Component <|.. ConcreteComponent
    Component <|.. Decorator
    Decorator o-- Component : wraps
    Decorator <|-- ConcreteDecoratorA
    Decorator <|-- ConcreteDecoratorB
```

**In "Smachno + Taxi":**

```mermaid
classDiagram
    direction LR
    class Ride {
        <<interface>>
        +cost() int
        +describe() str
    }
    class BaseRide {
        +int km
    }
    class Extra {
        -Ride ride
    }
    Ride <|.. BaseRide
    Ride <|.. Pet
    Ride <|.. Night
    Ride <|.. ChildSeat
    Extra o-- Ride
    Extra <|-- Night
    Extra <|-- ChildSeat
    Extra <|-- Pet
```

```mermaid
sequenceDiagram
    participant C as Client
    participant P as Pet
    participant N as Night
    participant B as BaseRide
    C->>P: cost()
    P->>N: cost()
    N->>B: cost()
    B-->>N: 120
    N-->>P: 180 (×1.5)
    P-->>C: 230 (+50)
```

## Check your understanding

<details markdown="1">
<summary>Why does <code>Night</code> hold a ride instead of inheriting from <code>BaseRide</code>?</summary>

This way it wraps anything with `cost` and `describe`: a base ride or one that is already wrapped. This avoids naming every combination separately.

</details>

<details markdown="1">
<summary>Can you read <code>ride.km</code> on a wrapped ride?</summary>

No, you get `AttributeError`: `Pet` implements only `cost` and `describe`. You can delegate the rest with `__getattr__`.

</details>

<details markdown="1">
<summary>What about <code>Night(Night(BaseRide(10)))</code>?</summary>

270: the surcharge is applied twice. The pattern itself does not protect you. Check such a rule where the wrappers are put together.

</details>

“By the way, whose dog is it?” Anna asked.

“My neighbour’s. I promised I’d walk him tomorrow. I wanted to ask if you’d come along.”

“What if I’d said I didn’t like dogs?”

“I’d have walked him earlier.”

“Bring him, then. And bring that pencil.”

After the call Anna opened a message from Solomiia. The photo showed two coffees and a receipt. “Taras ordered on the website. I repeated the order in the bot. How come I have an order number but no milk was reserved for my coffee?”

**Next.** Anna will compare the checkout steps on the website and in the bot in [Facade](facade.md#two-coffees).

<!-- links -->

## Related pages and links

- **In this book:** [Proxy Pattern in Python: Cache and Access Control Example](proxy.md) · [Adapter vs Decorator vs Proxy vs Facade in Python](comparison.md) · [Chain of Responsibility Pattern in Python: Example and UML](../behavioral/chain_of_responsibility.md)
- **Python Fundamentals:** [Decorator — record a successful quote](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_decorator/) · [Decorators and the missing receipt](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/)
- **News Hub (FastAPI):** [Middleware: Layers around the App](https://nikoriak.dev/news_hub/en/06_middleware_cache_jobs/middleware/)
- **Python documentation:** [decorator](https://docs.python.org/3/glossary.html#term-decorator) · [`functools`](https://docs.python.org/3/library/functools.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/decorator)
