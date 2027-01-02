---
title: "Refactoring Python Code to Patterns: Step-by-Step Example"
description: "Refactoring Python code step by step: code smells, Strategy, Decorator, Factory, State, Repository and Observer in one project."
---

# Refactoring Python Code to Patterns: Step-by-Step Example

Anna rewrote delivery and fixed a price at the same time. The old test failed. “How can I tell a deliberate change from an accidental break?”

> Set the new price aside. What should the old program return for the same orders?

“I’ll capture current behaviour, then change the structure in small steps. The new price gets a separate change and test.”

**In short.** Refactoring is a change in the structure of code without a change in its behavior. Do it in small steps: find a smell, fix one thing, run the check, compare the result. Here a whole delivery service goes through it, and each pattern appears only where there is a problem.

People rarely write patterns "from scratch". Usually there is working code in which some pain has appeared, and the pattern removes exactly this pain. **Refactoring** is a change to the internal structure of code **without a change in its behavior**. So each step below ends with the same check: the output before and after is the same.

The order of work is always the same:

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    T["1 · a test records<br>the current behavior"] --> S["2 · find the smell<br>and name the pain"]
    S --> P["3 · choose a pattern<br>for this pain"]
    P --> R["4 · one small<br>refactoring step"]
    R --> C{"is the test<br>green?"}
    C -- yes --> S
    C -- no --> R

    class T,R step
    class S warning
    class P decision
    class C decision
```

## The starting code: "Smachno + Taxi" before refactoring

This is what the system looked like at the end of the chapter [Inheritance and polymorphism](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) (shortened): a hierarchy of deliveries, a night mixin, and the service from the chapter [Classes and instances](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/).

```python
class Delivery:
    kind = "Delivery"

    def __init__(self, order_id, district):
        self.order_id, self.district = order_id, district

    def fare(self):
        raise NotImplementedError

    def eta(self):
        return 30

    def describe(self):
        return f"{self.kind} #{self.order_id}: {self.district}, {self.fare()} UAH, ~{self.eta()} min"


class TaxiDelivery(Delivery):
    kind = "Taxi"
    FEES = {"Podil": 60, "Obolon": 80, "Pechersk": 90}

    def __init__(self, order_id, district, driver):
        super().__init__(order_id, district)
        self.driver = driver

    def fare(self):
        return self.FEES[self.district]

    def eta(self):
        return 25


class CourierDelivery(Delivery):
    kind = "Courier"

    def __init__(self, order_id, district):
        if district != "Podil":
            raise ValueError(f"the courier does not go to {district}")
        super().__init__(order_id, district)

    def fare(self):
        return 40

    def eta(self):
        return 45


class Pickup(Delivery):
    kind = "Pickup"

    def fare(self):
        return 0

    def eta(self):
        return 15


class NightMixin:
    def fare(self):
        return round(super().fare() * 1.3)

    def describe(self):
        return super().describe() + " (night)"


class NightTaxi(NightMixin, TaxiDelivery):
    pass


class DeliveryService:
    def __init__(self):
        self.deliveries = {}

    def add_delivery(self, kind, order_id, district, driver=None, night=False):
        if order_id in self.deliveries:
            raise ValueError(f"order #{order_id} already has a delivery")
        if kind == "taxi":
            delivery = NightTaxi(order_id, district, driver) if night \
                else TaxiDelivery(order_id, district, driver)
        elif kind == "courier":
            delivery = CourierDelivery(order_id, district)
        elif kind == "pickup":
            delivery = Pickup(order_id, district)
        else:
            raise ValueError(kind)
        self.deliveries[order_id] = delivery
        print(f"SMS: delivery #{order_id} created")          # the notification is here too
        return delivery

    def report(self):
        return sum(d.fare() for d in self.deliveries.values())


service = DeliveryService()
service.add_delivery("taxi", 1, "Obolon", "D-3")
service.add_delivery("courier", 2, "Podil")
service.add_delivery("taxi", 5, "Pechersk", "D-2", night=True)
for d in service.deliveries.values():
    print(d.describe())
print("Total:", service.report(), "UAH")
```

```text
SMS: delivery #1 created
SMS: delivery #2 created
SMS: delivery #5 created
Taxi #1: Obolon, 80 UAH, ~25 min
Courier #2: Podil, 40 UAH, ~45 min
Taxi #5: Pechersk, 117 UAH, ~25 min (night)
Total: 237 UAH
```

For a chapter on inheritance this is good code: it showed inheritance, `super()` and the MRO. Now the business has new requirements:

1. a promo code of −20% for any delivery, and a night tariff for the courier too;
2. a new way to deliver: a drone;
3. delivery statuses: created → on the way → delivered; a delivery can be cancelled only before departure;
4. notifications not only by SMS but also in Telegram, plus analytics;
5. store the deliveries in a database, but run the tests without a database.

## Diagnosis: code smells

> 🤔 **Predict first:** before you read the table, go through the five requirements and mark the lines you will have to open for each. Which class is touched most often?

| Smell (Clean Code / Fowler) | Where | The pain with a new requirement | Pattern as a cure |
|---|---|---|---|
| **Class explosion** from combinations of features | `NightMixin` + `NightTaxi` | "a night courier with a promo code" = 3 more classes | **Strategy** for the price + **Decorator** for the extra charges |
| **Switch on type** (Clean Code G23) | `if kind == "taxi" … elif` in `add_delivery` | a drone = an edit in the service | **Factory** with a registry |
| **Magic data in a class** | `TaxiDelivery.FEES` | a new district = an edit in the class | move the data into the tariff (Strategy with parameters) |
| **A strengthened precondition** (LSP) | `CourierDelivery.__init__` raises `ValueError` for a district that `Delivery` accepts | a client of `Delivery` has to know about the courier | check the zone in the tariff or factory, not in the subclass constructor |
| **Status as a string without rules** | (will appear with requirement 3) | `if status == …` in every method | **State** |
| **SRP violation** | `DeliveryService` creates, stores, validates and sends SMS | Telegram = an edit in the service | **Repository**, **Observer** / events, **Service Layer** |
| **Dependency on concrete details** (DIP) | `self.deliveries = {}` and `print` right in the service | a test without a database is impossible | ports + adapters (section [“Clean Architecture in Python: Example with Ports and Adapters”](../foundations/clean_architecture.md)) |

<details markdown="1">
<summary>Check yourself</summary>

`DeliveryService`: the drone, the notifications, the database and the tests all lead to it. This is a hint that several different jobs live in it.

</details>

## Step 1: Strategy + Decorator instead of mixins

The first requirement: "a promo code on any delivery, and the night tariff for the courier". Let us try it the same way as before, with mixins:

```python
class PromoMixin:
    def fare(self):
        return round(super().fare() * 0.8)


class NightCourier(NightMixin, CourierDelivery):
    pass


class NightPromoCourier(PromoMixin, NightMixin, CourierDelivery):
    pass


print(NightCourier(6, "Podil").fare(), NightPromoCourier(6, "Podil").fare())
ways, surcharges = 3, 2
print("classes for all the combinations:", ways * 2 ** surcharges)
```

```text
52 42
classes for all the combinations: 12
```

> 🤔 **Predict first:** the prices are right, but there are already twelve classes, and a drone will add four more. What does "night" really change: the delivery or only its price?

The price is the thing that **varies** (section [“OOP Principles in Python: Examples, Composition or Inheritance”](../foundations/oop_principles.md)). We move it out of the hierarchy into a **strategy function**, and turn the extra charges into **decorators** of strategies. Now a delivery **has** a tariff; it **is** not a night taxi.

```python
from dataclasses import dataclass
from typing import Callable

Tariff = Callable[[str], int]                      # district → price


def zones(fees: dict) -> Tariff:                   # a strategy with parameters
    def tariff(district):
        if district not in fees:
            raise ValueError(f"{district} is outside the zone")
        return fees[district]
    return tariff


def flat(price) -> Tariff:
    return lambda district: price


def night(tariff: Tariff) -> Tariff:               # a decorator of a strategy
    return lambda district: round(tariff(district) * 1.3)


def promo(tariff: Tariff, percent=20) -> Tariff:   # one more: they combine freely
    return lambda district: round(tariff(district) * (100 - percent) / 100)


taxi = zones({"Podil": 60, "Obolon": 80, "Pechersk": 90})
courier = zones({"Podil": 40})


@dataclass
class Delivery:                                    # one class instead of five
    kind: str
    order_id: int
    district: str
    tariff: Tariff
    eta: int
    note: str = ""

    def fare(self):
        return self.tariff(self.district)

    def describe(self):
        return (f"{self.kind} #{self.order_id}: {self.district}, "
                f"{self.fare()} UAH, ~{self.eta} min{self.note}")


print(Delivery("Taxi", 1, "Obolon", taxi, 25).describe())
print(Delivery("Courier", 2, "Podil", courier, 45).describe())
print(Delivery("Taxi", 5, "Pechersk", night(taxi), 25, " (night)").describe())
print(Delivery("Courier", 6, "Podil", promo(night(courier)), 45).describe())  # new
```

```text
Taxi #1: Obolon, 80 UAH, ~25 min
Courier #2: Podil, 40 UAH, ~45 min
Taxi #5: Pechersk, 117 UAH, ~25 min (night)
Courier #6: Podil, 42 UAH, ~45 min
```

The first three lines are the same as before the refactoring. The fourth is the new requirement, "a night courier with a promo code", **without a single new class**. The zone check moved from the courier's constructor into the tariff, and the LSP violation is gone: `Delivery` no longer has subclasses that strengthen preconditions.

```mermaid
classDiagram
    direction LR
    class Delivery {
        +str kind
        +int order_id
        +str district
        +Tariff tariff
        +fare() int
        +describe() str
    }
    class Tariff {
        <<Callable district → int>>
    }
    Delivery o-- Tariff : Strategy
    Tariff <|.. zones
    Tariff <|.. flat
    Tariff <|.. night : Decorator
    Tariff <|.. promo : Decorator
    night o-- Tariff : wraps
    promo o-- Tariff : wraps
```

## Step 2: a Factory with a registry instead of `if kind == …`

The second requirement: a drone. The current service does not know about it:

```python
try:
    DeliveryService().add_delivery("drone", 9, "Podil")
except ValueError as error:
    print("ValueError:", error)
```

```text
ValueError: drone
```

> 🤔 **Predict first:** to teach it, you have to open a method that also checks the numbers, stores and sends SMS. Why should a new way of delivery touch this method at all?

We move the creation of deliveries by name into a **factory**. Each way to deliver **registers itself** with a decorator. A new way (the drone) is added as a new function, and the service does not change (the O in SOLID).

```python
from dataclasses import dataclass
from typing import Callable


@dataclass
class Delivery:
    kind: str
    order_id: int
    district: str
    tariff: Callable
    eta: int

    def fare(self):
        return self.tariff(self.district)


FACTORIES: dict[str, Callable] = {}


def register(kind):                                # a registry of factories
    def decorator(factory):
        FACTORIES[kind] = factory
        return factory
    return decorator


@register("taxi")
def make_taxi(order_id, district):
    return Delivery("Taxi", order_id, district, {"Podil": 60, "Obolon": 80}.get, 25)


@register("pickup")
def make_pickup(order_id, district):
    return Delivery("Pickup", order_id, district, lambda d: 0, 15)


@register("drone")                                 # a new requirement: a new block, not an edit
def make_drone(order_id, district):
    return Delivery("Drone", order_id, district, lambda d: 55, 12)


def create_delivery(kind, order_id, district):     # a simple factory
    try:
        return FACTORIES[kind](order_id, district)
    except KeyError:
        raise ValueError(f"unknown kind: {kind}; available: {sorted(FACTORIES)}") from None


for kind in ("taxi", "drone", "pickup"):
    d = create_delivery(kind, 1, "Obolon")
    print(d.kind, d.fare(), d.eta)
try:
    create_delivery("bike", 2, "Podil")
except ValueError as error:
    print("ValueError:", error)
```

```text
Taxi 80 25
Drone 55 12
Pickup 0 15
ValueError: unknown kind: bike; available: ['drone', 'pickup', 'taxi']
```

## Step 3: State for the delivery statuses

The third requirement: statuses. The simplest way is to store a string:

```python
def cancel(trip):
    trip["status"] = "cancelled"


trip = {"id": 1, "status": "on the way"}
cancel(trip)
print(trip["status"])
```

```text
cancelled
```

> 🤔 **Predict first:** the courier is already on the way, and the delivery is cancelled. The program made no mistake: nobody told it the rule. Where should this rule be written so that nobody can get around it?

The new requirement: statuses and the rule "a delivery can be cancelled only before departure". Instead of `if self.status == …` in every method, we use a transition table (the Pythonic form of State from section [“State Pattern in Python: State Machine Example”](../behavioral/state.md)), and we draw it as a state diagram **before** the code:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> created
    created --> on_the_way : depart
    created --> cancelled : cancel
    on_the_way --> delivered : arrive
    delivered --> [*]
    cancelled --> [*]
```

```python
from enum import Enum


class Status(Enum):
    CREATED = "created"
    ON_THE_WAY = "on the way"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


TRANSITIONS = {
    (Status.CREATED, "depart"): Status.ON_THE_WAY,
    (Status.CREATED, "cancel"): Status.CANCELLED,
    (Status.ON_THE_WAY, "arrive"): Status.DELIVERED,
}


class Lifecycle:
    def __init__(self):
        self.status = Status.CREATED

    def apply(self, event):
        key = (self.status, event)
        if key not in TRANSITIONS:
            raise ValueError(f"'{event}' is not possible in the state '{self.status.value}'")
        self.status = TRANSITIONS[key]
        return self.status


trip = Lifecycle()
print(trip.apply("depart").value)
try:
    trip.apply("cancel")
except ValueError as error:
    print("ValueError:", error)
print(trip.apply("arrive").value)
```

```text
on the way
ValueError: 'cancel' is not possible in the state 'on the way'
delivered
```

The allowed transitions are now in **one** place, and they match the diagram line by line.

## Step 4: splitting `DeliveryService` into Repository, Observer, Service Layer

The fourth and fifth requirements: Telegram, a database, and tests without them. Anna shows Solomiia the first test for the practice copy of the old service:

```python
def test_pickup_is_free():
    service = DeliveryService()
    assert service.add_delivery("pickup", 1, "cafe").fare() == 0


test_pickup_is_free()
```

```text
SMS: delivery #1 created
```

> 🤔 **Predict first:** the test passed, but what else happened? If this were a real SMS service, who would get the message?

<details markdown="1">
<summary>Check yourself</summary>

Olena would, about a delivery that does not exist. The test cannot check the price without sending an SMS, because both jobs are in one method.

</details>

`DeliveryService` did four things. We put them into the circles of clean architecture (section [“Clean Architecture in Python: Example with Ports and Adapters”](../foundations/clean_architecture.md)):

| It was in `DeliveryService` | It becomes | Circle | Pattern |
|---|---|---|---|
| `self.deliveries = {}` | `DeliveryRepository` (a port) + `InMemoryRepository` (an adapter) | the port: use cases; the adapter: adapters | Repository |
| `if kind == …` | `create_delivery` with a registry | assembly | Factory (step 2) |
| `print("SMS …")` | the event `DeliveryCreated` + subscribers | entities / adapters | Observer |
| the check "already has a delivery" + orchestration | `AssignDelivery` | use cases | Service Layer |

```mermaid
classDiagram
    direction LR
    class AssignDelivery {
        -DeliveryRepository repo
        -Events events
        +execute(kind, order_id, district) Delivery
    }
    class DeliveryRepository {
        <<interface>>
        +add(delivery)
        +get(order_id) Delivery
        +all() list
    }
    class InMemoryRepository
    class Events {
        +on(handler)
        +emit(event)
    }
    class Delivery {
        +fare() int
        +lifecycle Lifecycle
    }
    AssignDelivery --> DeliveryRepository
    AssignDelivery --> Events
    AssignDelivery ..> Delivery : create_delivery()
    DeliveryRepository <|.. InMemoryRepository
    Events ..> sms : notify
    Events ..> telegram : notify
    Events ..> analytics : notify
```

## The result: all together

> 🤔 **Predict first:** the first seven lines of the output must match the original ones. Why does a refactoring need such a check?

```python
from dataclasses import dataclass, field
from typing import Callable, Protocol


# ── domain ─────────────────────────────────────────────────────────
def zones(fees):
    def tariff(district):
        if district not in fees:
            raise ValueError(f"{district} is outside the zone")
        return fees[district]
    return tariff


def night(tariff):
    return lambda district: round(tariff(district) * 1.3)


TRANSITIONS = {("created", "depart"): "on the way", ("created", "cancel"): "cancelled",
               ("on the way", "arrive"): "delivered"}


@dataclass
class Delivery:
    kind: str
    order_id: int
    district: str
    tariff: Callable
    eta: int
    status: str = "created"

    def fare(self):
        return self.tariff(self.district)

    def apply(self, event):
        try:
            self.status = TRANSITIONS[(self.status, event)]
        except KeyError:
            raise ValueError(f"'{event}' is not possible in the state '{self.status}'") from None

    def describe(self):
        return f"{self.kind} #{self.order_id}: {self.district}, {self.fare()} UAH, ~{self.eta} min"


@dataclass(frozen=True)
class DeliveryCreated:
    order_id: int
    kind: str
    fare: int


# ── factory ────────────────────────────────────────────────────────
TAXI = zones({"Podil": 60, "Obolon": 80, "Pechersk": 90})
FACTORIES = {
    "taxi": lambda i, d, n: Delivery("Taxi", i, d, night(TAXI) if n else TAXI, 25),
    "courier": lambda i, d, n: Delivery("Courier", i, d, zones({"Podil": 40}), 45),
    "pickup": lambda i, d, n: Delivery("Pickup", i, d, lambda _: 0, 15),
}


def create_delivery(kind, order_id, district, night=False):
    return FACTORIES[kind](order_id, district, night)


# ── application: port + use case ───────────────────────────────────
class DeliveryRepository(Protocol):
    def add(self, delivery: Delivery) -> None: ...
    def get(self, order_id: int) -> Delivery | None: ...
    def all(self) -> list[Delivery]: ...


class Events:
    def __init__(self):
        self.handlers = []

    def on(self, handler):
        self.handlers.append(handler)
        return handler

    def emit(self, event):
        for handler in self.handlers:
            handler(event)


class AssignDelivery:
    def __init__(self, repo: DeliveryRepository, events: Events):
        self.repo, self.events = repo, events

    def execute(self, kind, order_id, district, night=False):
        if self.repo.get(order_id):
            raise ValueError(f"order #{order_id} already has a delivery")
        delivery = create_delivery(kind, order_id, district, night)
        self.repo.add(delivery)
        self.events.emit(DeliveryCreated(order_id, delivery.kind, delivery.fare()))
        return delivery


# ── adapters ───────────────────────────────────────────────────────
class InMemoryRepository:
    def __init__(self):
        self._items = {}

    def add(self, delivery):
        self._items[delivery.order_id] = delivery

    def get(self, order_id):
        return self._items.get(order_id)

    def all(self):
        return list(self._items.values())


# ── composition root ───────────────────────────────────────────────
repo, events = InMemoryRepository(), Events()
events.on(lambda e: print(f"SMS: delivery #{e.order_id} created"))
assign = AssignDelivery(repo, events)

assign.execute("taxi", 1, "Obolon")
assign.execute("courier", 2, "Podil")
assign.execute("taxi", 5, "Pechersk", night=True)
for d in repo.all():
    print(d.describe())
print("Total:", sum(d.fare() for d in repo.all()), "UAH")

# new requirements, with no changes in the code above:
events.on(lambda e: print(f"[telegram] {e.kind} #{e.order_id}: {e.fare} UAH"))
assign.execute("pickup", 7, "café")
repo.get(1).apply("depart")
for attempt in (lambda: repo.get(1).apply("cancel"), lambda: assign.execute("taxi", 1, "Podil")):
    try:
        attempt()
    except ValueError as error:
        print("ValueError:", error)
```

```text
SMS: delivery #1 created
SMS: delivery #2 created
SMS: delivery #5 created
Taxi #1: Obolon, 80 UAH, ~25 min
Courier #2: Podil, 40 UAH, ~45 min
Taxi #5: Pechersk, 117 UAH, ~25 min
Total: 237 UAH
SMS: delivery #7 created
[telegram] Pickup #7: 0 UAH
ValueError: 'cancel' is not possible in the state 'on the way'
ValueError: order #1 already has a delivery
```

The first seven lines match the output of the starting code (only the "(night)" mark is missing: if you need it, the description now adds it, not a mixin), so the behavior is preserved. After them come the new requirements, added **without changes** in the classes that were already written.

A test of the use case now needs neither a database nor SMS:

```python
# continued: the classes from the example above are already defined
def test_assign_emits_event():
    sent = []
    events = Events()
    events.on(sent.append)
    AssignDelivery(InMemoryRepository(), events).execute("taxi", 1, "Obolon")
    assert sent == [DeliveryCreated(1, "Taxi", 80)]
```

## Before and after

| | Before (classes and inheritance) | After |
|---|---|---|
| Delivery classes | 5 (+ one class for each combination) | 1 `Delivery` + tariff functions |
| A night courier with a promo code | +2–3 classes | `promo(night(courier))` |
| A new way to deliver (drone) | an edit in `add_delivery` | a new entry in the factory registry |
| A new notification channel | an edit in `add_delivery` | `events.on(...)` in the composition root |
| Statuses | — | a transition table = the state diagram |
| A test without a database and SMS | impossible | fakes in the ports |
| Patterns | inheritance, mixin | Strategy, Decorator, Factory, State, Observer, Repository, Service Layer |

!!! warning "Do not do everything at once"

    In a real project these steps are spread over time: each one is done **when the matching requirement arrives**. If there will never be a drone or promo codes, `NightTaxi` from the chapter on inheritance is perfectly normal code. Refactoring for imaginary requirements is already an antipattern (section [“Clean Code in Python: Code Smells and Antipatterns”](../choosing/clean_code.md), YAGNI).

## Check your understanding

<details markdown="1">
<summary>Why do the steps go in this order: price, creation, statuses, service?</summary>

Each one is simpler after the previous one. A factory is easier when the delivery is already one class. The service is easy to split when creation has already been moved out of it.

</details>

<details markdown="1">
<summary>What do you do if the output changed after a step?</summary>

Take the step back. Refactoring does not change behaviour, so a difference means a mistake. That is why the steps are small and each has its own commit.

</details>

<details markdown="1">
<summary>Only one requirement of the five has come: Telegram. Which steps do you take?</summary>

Only a part of the fourth: the event and the subscribers. The rest waits for its own requirement.

</details>

**Change one requirement.** If the courier has not left within an hour, the delivery is cancelled by itself. Which of the four steps help, and what do you have to add?

**What comes next.** The same way of thinking on data instead of a service: [the Titanic analysis](titanic.md).

<!-- links -->

## Related pages and links

- **In this book:** [Clean Code in Python: Code Smells and Antipatterns](../choosing/clean_code.md) · [Which Design Pattern to Use: a Table from Problem to Pattern](../choosing/how_to_choose.md) · [Specification Pattern in Python: Filters You Can Combine](titanic.md)
- **Python Fundamentals:** [Who owns the receipts? Classes and instances](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/) · [Inheritance and polymorphism in delivery quotes](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/)
