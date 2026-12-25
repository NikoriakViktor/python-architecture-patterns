---
title: "SOLID principles in Python with examples"
description: "The SOLID principles with Python code: SRP, OCP, LSP, ISP and DIP. What a violation looks like, what it breaks and how to fix it."
---

# SOLID principles in Python with examples

These are five principles of Robert Martin. Here is each one as a short phrase, with a sign that the code breaks it:

| Principle | The idea | Sign of a violation | Patterns that help |
|---|---|---|---|
| **S** — Single Responsibility | a class has one reason to change | the class `OrderManager` calculates the price, writes to the database and sends an SMS | Facade, Command, Service Layer |
| **O** — Open/Closed | open for extension, closed for modification | a new tariff = a new `elif` in an old function | Strategy, Decorator, Observer, Template Method |
| **L** — Liskov Substitution | a subclass can be used in place of its parent | a subclass raises `NotImplementedError` or changes the meaning of a method | correct hierarchies, composition |
| **I** — Interface Segregation | many narrow interfaces are better than one wide one | a class implements 10 methods and needs only 2 of them | Adapter, a `Protocol` with 1–2 methods |
| **D** — Dependency Inversion | depend on abstractions, not on concrete things | `OrderService` itself creates `PostgresRepository()` | Factory, Dependency Injection, Repository |

Now each principle in code: the violation and the fix.

#### S: one reason to change

```python
class OrderManagerBad:                         # ❌ three reasons to change
    def place(self, customer, total):
        price = round(total * 1.2)             # 1) the business rule for the price
        saved = f"INSERT {customer} {price}"   # 2) the storage format
        sms = f"SMS {customer}: {price} UAH"   # 3) the text of the notification
        return price, saved, sms


def night_price(total):                        # ✅ each responsibility is separate
    return round(total * 1.2)


class OrderRepository:
    def save(self, customer, price):
        return f"INSERT {customer} {price}"


class Notifier:
    def text(self, customer, price):
        return f"SMS {customer}: {price} UAH"


price = night_price(300)
print(OrderManagerBad().place("Olena", 300) ==
      (price, OrderRepository().save("Olena", price), Notifier().text("Olena", price)))
```

```text
True
```

The behavior is the same, but a change in the SMS text no longer touches the class that counts money.

#### O: extend without modifying

```python
def fare_bad(kind, km):                        # ❌ a new way = an edit here
    if kind == "taxi":
        return km * 12
    elif kind == "courier":
        return 40
    raise ValueError(kind)


FARES = {                                      # ✅ a new way = a new line
    "taxi": lambda km: km * 12,
    "courier": lambda km: 40,
}
FARES["drone"] = lambda km: 25 + km * 5        # extended, the old code was not touched

print(fare_bad("taxi", 5), FARES["taxi"](5), FARES["drone"](5))
```

```text
60 60 50
```

#### L: a subclass must keep the parent's contract

Barbara Liskov (1987): if `S` is a subtype of `T`, then an object of type `T` in a program can be replaced with an object of type `S`, and the program stays correct. In simpler words: **code that works with the parent should not have to guess that it was given a subclass.**

Four rules for the methods of a subclass:

| Rule | What it means | A violation in "Smachno + Taxi" |
|---|---|---|
| **Do not strengthen preconditions** | the subclass does not demand more from the client than the parent does | `Delivery(order_id, district)` accepts any district, but `CourierDelivery` accepts only Podil |
| **Do not weaken postconditions** | the subclass guarantees at least as much as the parent | the parent promises `fare() >= 0`, the subclass returns `None` |
| **Keep the invariants** | the parent's integrity rules also hold in the subclass | the subclass allows a negative balance |
| **Do not raise new exceptions** | only those the parent's client is ready for | `save()` in the subclass raises `NotImplementedError` |

The classic violation is a "read-only" document that inherits from a document:

```python
class Receipt:
    def __init__(self, text):
        self.text = text

    def save(self, storage):
        storage.append(self.text)


class ArchivedReceipt(Receipt):                # ❌ "is a receipt" but cannot save
    def save(self, storage):
        raise PermissionError("an archived receipt cannot be changed")


def save_all(receipts, storage):               # the client was written for Receipt
    for receipt in receipts:
        receipt.save(storage)


storage = []
try:
    save_all([Receipt("#1"), ArchivedReceipt("#0")], storage)
except PermissionError as error:
    print("broken:", error)
```

```text
broken: an archived receipt cannot be changed
```

Now the client has to write `if not isinstance(r, ArchivedReceipt)`, so polymorphism is broken. The fix is to **split the contract**: everyone can "read", and only those who really know how can "save":

```python
class ReadableReceipt:
    def __init__(self, text):
        self.text = text

    def show(self):
        return f"receipt {self.text}"


class Receipt(ReadableReceipt):                # ✅ can do more, the parent's contract is intact
    def save(self, storage):
        storage.append(self.text)


class ArchivedReceipt(ReadableReceipt):        # ✅ does not promise save, and does not have to
    pass


def show_all(receipts):                        # for everyone
    return [r.show() for r in receipts]


def save_all(receipts: list[Receipt], storage):  # only for those who can
    for receipt in receipts:
        receipt.save(storage)


storage = []
save_all([Receipt("#1"), Receipt("#2")], storage)
print(show_all([Receipt("#1"), ArchivedReceipt("#0")]), storage)
```

```text
['receipt #1', 'receipt #0'] ['#1', '#2']
```

You have already seen a violation of LSP: `FriendlyPickup` in the chapter [Inheritance and polymorphism](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) ("A subclass that breaks its parent").

#### LSP in practice: five rules for Python

Python does not check contracts when a class is defined, so it is especially easy to break LSP here. This is what you need to check in a subclass.

**1. The constructor does not demand more than the parent's.** If the client creates objects through the class itself (a factory, a registry, `cls(...)`), a subclass with a new required argument breaks the creation. This is a real case from the chapter on inheritance: `TaxiDelivery` added a required `driver`.

```python
class Delivery:
    def __init__(self, order_id, district):
        self.order_id, self.district = order_id, district


class Pickup(Delivery):
    pass


class TaxiDelivery(Delivery):                       # ❌ a required driver
    def __init__(self, order_id, district, driver):
        super().__init__(order_id, district)
        self.driver = driver


class TaxiDeliveryFixed(Delivery):                  # ✅ the driver is assigned later
    def __init__(self, order_id, district, driver=None):
        super().__init__(order_id, district)
        self.driver = driver


def create_all(classes, order_id, district):        # the client knows only the Delivery contract
    for cls in classes:
        try:
            print(cls.__name__, "→", type(cls(order_id, district)).__name__)
        except TypeError as error:
            print(cls.__name__, "→ TypeError:", error)


create_all([Pickup, TaxiDelivery, TaxiDeliveryFixed], 1, "Obolon")
```

```text
Pickup → Pickup
TaxiDelivery → TypeError: TaxiDelivery.__init__() missing 1 required positional argument: 'driver'
TaxiDeliveryFixed → TaxiDeliveryFixed
```

If the extra thing really is required, that is a signal that "is a Delivery" does not fit here. Composition is better (a delivery **has** a driver, section [“OOP principles behind design patterns”](oop_principles.md)), or a separate alternative constructor with `@classmethod`.

**2. The arguments are not narrower, the result is not wider.** A subclass method may accept **wider** types than the parent (contravariance of arguments) and return **narrower** ones (covariance of the result), but not the other way round:

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    B["Tariff.cost<br>Order → Money"]
    OK1["✅ object → Money<br>accepts more"]
    OK2["✅ Order → DiscountMoney<br>returns a subtype"]
    BAD1["❌ NightOrder → Money<br>accepts less"]
    BAD2["❌ Order → object<br>promises less"]
    B --> OK1
    B --> OK2
    B --> BAD1
    B --> BAD2

    class B warning
    class OK1,OK2 success
    class BAD1,BAD2 error
```

The logic is simple. A client that works with `Tariff` passes any `Order`, so the subclass must accept it. The client expects `Money`, so the subclass must return it.

```python
class Order:
    def __init__(self, km):
        self.km = km


class NightOrder(Order):
    def __init__(self, km, hour):
        super().__init__(km)
        self.hour = hour


class Money(int):
    pass


class Tariff:
    def cost(self, order: Order) -> Money:
        return Money(order.km * 12)


class NightTariffBad(Tariff):
    def cost(self, order: NightOrder) -> object:        # ❌ narrower argument, wider result
        return Money(order.km * 18) if order.hour >= 23 else None


class NightTariff(Tariff):
    def cost(self, order: Order) -> Money:              # ✅ the parent's contract
        hour = getattr(order, "hour", 12)               # an ordinary order is a daytime one
        return Money(order.km * (18 if hour >= 23 else 12))


def total(tariff: Tariff, orders):                      # the client knows only Tariff
    return sum(tariff.cost(order) for order in orders)


orders = [Order(5), NightOrder(5, 23)]
print(total(NightTariff(), orders))
try:
    total(NightTariffBad(), orders)
except AttributeError as error:
    print("AttributeError:", error)
```

```text
150
AttributeError: 'Order' object has no attribute 'hour'
```

Python ran `NightTariffBad` without a single warning, and the error came out only on an ordinary order. A static analyzer finds it **before you run the code**. This is what `mypy` says about the class `NightTariffBad`:

```text
error: Return type "object" of "cost" incompatible with return type "Money" in supertype "Tariff"  [override]
error: Argument 1 of "cost" is incompatible with supertype "Tariff"; supertype defines the argument type as "Order"  [override]
note: This violates the Liskov substitution principle
```

So type annotations with `mypy`/`pyright` in CI are the main practical protection of LSP in Python.

**3. No "zeroed" methods and no new exceptions.** A subclass that overrides a working method with `raise NotImplementedError` / `PermissionError` / `pass` breaks the clients: see the `ArchivedReceipt` example above. There is an important difference here. `NotImplementedError` in an **abstract parent** (like `Delivery.fare()` in the chapter [Inheritance and polymorphism](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/)) is a normal placeholder: "subclass, define me". It is safer to write it with `ABC` and `@abstractmethod`. It is a violation when a **subclass** takes away behavior that the parent has already promised.

**4. Do not strengthen preconditions.** The parent works right away, but the subclass demands "call `connect()` first". A client written for the parent does not know this.

**5. Do not weaken postconditions.** The parent promises "a list of drivers sorted by distance", but the subclass returns `None` for an empty result, or an unsorted list.

The easiest way to catch violations of both rules is a **contract test**: one check of the parent's contract that you run for every implementation (in pytest, `@pytest.mark.parametrize` over the classes):

```python
class DriverFinder:
    DRIVERS = {"Taras": 3.1, "Maria": 1.2, "Oleksii": 6.0}

    def nearest(self, max_km):
        """Contract: a list of names sorted by distance; empty if there is nobody."""
        found = [(km, name) for name, km in self.DRIVERS.items() if km <= max_km]
        return [name for km, name in sorted(found)]


class CachedFinder(DriverFinder):                   # ❌ a stronger precondition
    def __init__(self):
        self.ready = False

    def connect(self):
        self.ready = True

    def nearest(self, max_km):
        if not self.ready:
            raise RuntimeError("call connect() first")
        return super().nearest(max_km)


class FastFinder(DriverFinder):                     # ❌ a weaker postcondition
    def nearest(self, max_km):
        found = [name for name, km in self.DRIVERS.items() if km <= max_km]
        return found or None                        # unsorted, and None instead of []


class LazyFinder(DriverFinder):                     # ✅ connects by itself
    def __init__(self):
        self.ready = False

    def nearest(self, max_km):
        self.ready = True                           # meets the precondition itself
        return super().nearest(max_km)


def check_contract(finder):                         # the contract test
    try:
        assert finder.nearest(5) == ["Maria", "Taras"], "not sorted"
        assert finder.nearest(0.5) == [], "an empty result must be []"
        return "✅ contract kept"
    except (AssertionError, RuntimeError) as error:
        return f"❌ {type(error).__name__}: {error}"


for cls in (DriverFinder, CachedFinder, FastFinder, LazyFinder):
    print(f"{cls.__name__:12}", check_contract(cls()))
```

```text
DriverFinder ✅ contract kept
CachedFinder ❌ RuntimeError: call connect() first
FastFinder   ❌ AssertionError: not sorted
LazyFinder   ✅ contract kept
```

A contract test turns LSP from advice into a check: a new implementation (`PostgresFinder`, or `FakeFinder` for tests) is added to the list of classes and automatically goes through the same check. This is exactly how the adapters of ports are tested in clean architecture (section [“Clean architecture in Python: layers, ports and adapters”](clean_architecture.md)).

**An LSP checklist for Python:**

| Check | Sign of a violation | Tool |
|---|---|---|
| the constructor | a new required argument in the subclass | a default value, composition, `@classmethod` |
| the types of arguments and results | the subclass narrows an argument or widens the result | annotations + `mypy`/`pyright` in CI (`[override]`) |
| exceptions | the subclass raises something the parent did not raise; `pass` instead of an action | split the interface (ISP), like `ReadableReceipt` |
| preconditions | "call X first", a narrower range of values | the subclass meets the precondition itself |
| postconditions and invariants | `None` instead of `[]`, lost sorting, a negative balance | a contract test for all implementations |
| client code | `if isinstance(obj, ChildClass)` in business logic | any of the above: look for the contract that is broken |
| a deep hierarchy | 3+ levels of inheritance for the sake of reuse | `typing.Protocol`: a contract for behavior without a hierarchy |

#### I: narrow interfaces

```python
from typing import Protocol


class Payable(Protocol):                       # ✅ each client gets its own contract
    def pay(self, amount: int) -> str: ...


class Refundable(Protocol):
    def refund(self, amount: int) -> str: ...


class Card:                                    # can do both
    def pay(self, amount):
        return f"card −{amount}"

    def refund(self, amount):
        return f"card +{amount}"


class Cash:                                    # can only pay, and does not have to
    def pay(self, amount):                     # write an empty refund()
        return f"cash −{amount}"


def checkout(method: Payable, amount):
    return method.pay(amount)


def cancel(method: Refundable, amount):
    return method.refund(amount)


print(checkout(Cash(), 120), "|", checkout(Card(), 120), "|", cancel(Card(), 120))
```

```text
cash −120 | card −120 | card +120
```

One "fat" interface `PaymentMethod` with `pay`, `refund`, `split` and `installments` would force `Cash` to implement three stubs that raise exceptions, and that already breaks L.

#### D: depend on abstractions

High-level modules (business rules) do not depend on low-level modules (the database, SMS). Both depend on an abstraction that **the high level defines**. This is exactly what we did in clean architecture (section [“Clean architecture in Python: layers, ports and adapters”](clean_architecture.md)): `PlaceOrder` declares the port `OrderRepository`, and `SqliteOrderRepository` implements it.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph BEFORE ["without inversion"]
        P1["PlaceOrder"] --> S1["SqliteRepository"]
    end
    subgraph AFTER ["with inversion"]
        P2["PlaceOrder"] --> I2["OrderRepository<br>port"]
        S2["SqliteRepository"] --> I2
    end
    BEFORE ~~~ AFTER

    class P1,P2 warning
    class S1 error
    class I2 success
    class S2 step
```

The arrow from `SqliteRepository` now goes **to** the abstraction: the dependency has been "inverted".

<!-- links -->

## Related pages and links

- **In this book:** [OOP principles behind design patterns](oop_principles.md) · [Clean architecture in Python: layers, ports and adapters](clean_architecture.md) · [Clean code in Python: smells, antipatterns and needless patterns](../choosing/clean_code.md)
- **Python Fundamentals:** [SOLID — review a change request](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/solid_principles/) · [Inheritance and polymorphism in delivery quotes](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
