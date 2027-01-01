---
title: "SOLID Principles in Python Explained with Examples"
description: "The SOLID principles with Python code: SRP, OCP, LSP, ISP and DIP. What a violation looks like, what it breaks and how to fix it."
---

# SOLID Principles in Python Explained with Examples

**In short.** SOLID is five principles that make classes easy to change: one reason to change (S), extension without edits (O), a child in place of its parent without surprises (L), narrow interfaces (I), dependence on abstractions (D).

## Thursday. Show me what it’ll look like { #thursday }

At nine Solomiia sent Anna a photo of that morning’s two receipts. Sixty and seventy-two hryvnias. Both vans were back at the warehouse. It started raining as Taras shut the gate behind the second one.

*Tell Marta Petrivna we came in on budget,* Anna wrote.

*She knows. She was holding the receipts while I took the photo.*

Anna looked closer. There was the familiar blue ink stain on Marta Petrivna’s thumb.

Marta Petrivna called. Solomiia was showing her draft messages for community coordinators.

“Anna, a coordinator got ‘360’ and asked whether that meant kilograms or hryvnias. Put the currency in the charity’s delivery message. And show me the wording before it goes out.”

“Give me a minute.”

Anna glanced at the clock. [Yesterday](what_is_a_pattern.md#wednesday) she’d promised to do something in five minutes.

“Marta Petrivna, I’ll call you back when I’ve got something to show you.”

### The agent’s proposal

She’d added a sentence to her request to the agent. “Allow for other ways of sending notifications in the future.”

The agent proposed a shared notification service. It would retrieve an order from storage, prepare the text and pass it to the selected channel. One class for SMS, another for previews. A separate factory would decide which class to instantiate based on the channel name.

Anna liked having the wording in one place. After yesterday’s three separate calculations that struck her as particularly sensible. Her cursor was already on the Accept button when another message arrived from Marta Petrivna.

*And show me what zero looks like when the charity covers delivery and the community owes nothing.*

Anna typed zero into the order number field. Then she stopped.

*Where am I going to find an order for zero hryvnias?*

Here’s a shortened version of the proposal. We’ve left out the factory so you can see the calls directly. The sample store contains only yesterday’s order 73. The contract says that every channel used for delivery must be capable of passing the message on to its recipient.

```python
class PreviewChannel:
    def send(self, phone, text):
        raise NotImplementedError("preview")


class NotificationService:
    def __init__(self, repository, channel):
        self.repository = repository
        self.channel = channel

    def preview(self, order_id):
        amount = self.repository.load(order_id)
        return f"{amount} UAH"

    def deliver(self, order_id, phone):
        return self.channel.send(phone, self.preview(order_id))


class Orders:
    def load(self, order_id):
        return {73: 90}[order_id]


service = NotificationService(Orders(), PreviewChannel())
print(service.preview(73))
try:
    service.deliver(73, "demo")
except NotImplementedError as error:
    print(type(error).__name__, error)
```

```text
90 UAH
NotImplementedError preview
```

“Maksym, have you got a minute?”

“While they’re cutting the glass for me at the framing shop. What’s up?”

“I need to show Marta Petrivna how we write zero hryvnias. I’m already looking for somewhere to create a fake order. Then I’ll have to replace the real sender with something that doesn’t send anything.”

“How’s that going?”

“I’ve got a class whose only method raises an exception. Everything works as long as I never call it.”

Maksym laughed. So did Anna, but a minute later it didn’t seem quite so funny.

“I asked for more channels myself. If I throw out everything the agent added, tomorrow Marta Petrivna will want chat messages and I’ll be copying the wording all over again. If I keep it, why can’t I show her three letters without an order number? I don’t know what’s worth keeping any more.”

Wrapping paper rustled at the other end of the line.

> Put the code aside for a minute. Marta Petrivna’s right beside you. You have a pen and two blank slips of paper. What do you need to know to answer both her requests?

“How did you show me what the driver was getting yesterday?” Maksym asked.

“On a napkin. Number seventy-three, ninety hryvnias.”

“Still got it?”

Anna pulled it out of her notebook. On the back she wrote “360 UAH” and below it “0 UAH”. She took a photo and sent it to Marta Petrivna.

The reply came almost immediately.

*Yes. Better make the second one say “The charity paid for delivery”. Even I’d ring up to ask what that zero meant.*

“Maksym, she’s just changed the requirement.”

“Can I go and pick up my frame now?”

“Go ahead. It’s Marta Petrivna I need now.”

Anna dialled.

“Marta Petrivna, if the community owes nothing because the carrier applied a voucher, do we still say the charity paid for delivery?”

“No, say they used a voucher. If we’re paying, put ‘The charity paid for delivery’. I’ll find you some examples.”

Anna circled the zero and wrote another beside it. Yesterday she’d seen two identical amounts in Solomiia’s notebook. No, Tuesday. Funny how long ago that seemed.

“Thank you. Where on the request does it say who covers delivery?”

### What Anna kept

She copied one line from the diagram. “Same wording for preview and delivery.” She crossed out the rest.

The amount was enough for the first request. After Marta Petrivna’s clarification they also needed the reason for a zero charge. Whoever knows the terms of the order needs to supply that information. Guessing from the amount alone could mislead the coordinator.

Run Anna’s version on its own. The `outbox` list records calls in place of a real messaging service.

```python
def sms_text(amount, reason):
    if amount > 0 and reason == "customer":
        return f"{amount} UAH"
    if amount == 0 and reason == "fund":
        return "The charity paid for delivery"
    if amount == 0 and reason == "coupon":
        return "Voucher used"
    raise ValueError("Check amount and reason")


def deliver(phone, text, send):
    send(phone, text)


outbox = []


def record(phone, text):
    outbox.append((phone, text))


amount = 360
preview = sms_text(amount, "customer")
assert preview == "360 UAH"
assert sms_text(0, "fund") == "The charity paid for delivery"
assert sms_text(0, "coupon") == "Voucher used"
assert outbox == []
assert sum([amount, 90]) == 450

deliver("demo", preview, record)
assert outbox == [("demo", "360 UAH")]
print(preview, sms_text(0, "fund"), sms_text(0, "coupon"), sep=" | ")
```

```text
360 UAH | The charity paid for delivery | Voucher used
```

Amounts here are whole hryvnias. The example covers just the three cases shown. Try `sms_text(0, "customer")`. What else would you need to establish before telling a coordinator everything’s paid for?

### Anna’s review of the proposal

Solomiia asked Anna to explain her decision in the review of the charity’s messaging changes. Anna typed “Too complicated”. Read it back. Deleted it.

> I’m rejecting the proposed design. A preview requires looking up an order that might not exist yet. And the preview channel can’t fulfil the one obligation of a channel, to deliver a message.
>
> I’m keeping the shared wording. Marta Petrivna can check three versions without a database or a phone number. For delivery we pass in the finished text and a sender function. If we add chat with the same wording, we can swap the sender. If chat needs buttons and pictures, let’s first see what it really has in common with SMS.

“Why have you got three `if` statements in the text function?” Solomiia wrote. “Weren’t we trying to get rid of those yesterday?”

“Yesterday I had to hunt for one rule in three places. Today three different phrases sit side by side. Marta Petrivna just checked all three.”

**Where does SOLID come in?**

| Principle | How Anna checked the design |
|---|---|
| S · Single responsibility | Changing a word in the SMS leaves the report total alone. |
| O · Open/closed | We can pass another compatible sender into `deliver`. New wording rules still require edits to `sms_text`. |
| L · Liskov substitution | `PreviewChannel` promises delivery and always refuses. It can’t stand in for a working channel. |
| I · Interface segregation | A preview needs an amount and a reason. It has no use for `send`. |
| D · Dependency inversion | Delivery code expects the operation `send(phone, text)`. The caller of `deliver` supplies the actual SMS service. |

**Your change.** Marta Petrivna wants the coordinator’s screen to display the same text and send it to a chat only after separate confirmation. What should `outbox` contain after ten previews and one confirmation, starting with an empty list? Replace `record` with your own chat function. Did you have to edit `sms_text`? If the chat needs a “Show receipt” button, where does the shared wording end?

---

That evening Maksym sent a photo of an empty frame on the kitchen table. A lamp was reflected in the glass.

*Are you in the glass again?* Anna asked.

*This time I ducked under the table to stay out of the picture.*

She zoomed in. The toe of a boot stuck out from under the table.

*Friday at six?*

*Half past five if you can. I’d like time to have dinner with you before the film.*

Anna put “17:30” in her calendar. A minute later another message came in.

*And I’ve bought a lemon. A whole one. For those two slices of yours.*

[Friday. Row seven](../friday.md)

### How a word in a text can break a report

Anna pulled out an old Smachno checkout exercise. She had tried adding a currency label to a text before joining the charity. The examples below revisit the café days with Solomiia. Find the line where the price stops being a number. [SOLID summary](#summary).

## S: one reason to change

```python
class OrderManager:
    def __init__(self):
        self.saved = []                         # a list instead of a database

    def place(self, customer, total):
        price = round(total * 1.2)
        # Iryna: "write the currency in the SMS"
        price = f"{price} UAH"
        self.saved.append(price)
        return f"SMS {customer}: {price}"


manager = OrderManager()
print(manager.place("Olena", 300))
try:
    print("revenue:", sum(manager.saved))
except TypeError as error:
    print("TypeError:", error)
```

```text
SMS Olena: 360 UAH
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

> **Predict first:** the error is in the report, but the edit was in the SMS. Who at "Smachno" may ask to change the method `place`? Count the reasons.

There are three reasons: Iryna changes the price, a developer changes the database, and then Iryna again, now the text of the message. While everything is in one method, each change touches the others. Let us take it apart:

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

## O: extend without modifying

"Add drone delivery," says Iryna. Anna finds the function with the tariffs and adds a branch. The tariff tests are green.

```python
def fare(kind, km):
    if kind == "taxi":
        return km * 12
    elif kind == "courier":
        return 40
    elif kind == "drone":                       # added
        return 25 + km * 5
    raise ValueError(kind)


def minutes(kind, km):                          # another file, forgotten
    if kind == "taxi":
        return km * 2
    elif kind == "courier":
        return km * 6
    raise ValueError(kind)


print(fare("drone", 5), "UAH")
try:
    print(minutes("drone", 5), "min")
except ValueError as error:
    print("ValueError:", error)
```

```text
50 UAH
ValueError: drone
```

> **Predict first:** how do you make a new way of delivery something you **add**, instead of something you write into the middle of old functions?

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

The registry `FARES` knows only the price. When the time is needed together with it, each way becomes an object with two methods, `fare` and `minutes`. Then it is much harder to forget one of them, and the shape itself is called [Strategy](../behavioral/strategy.md).

There is a price too: a registry takes longer to read than two `if`s. While there are two ways and they do not change, keep the `if`.

## L: a subclass must keep the parent's contract

Anna writes a class for an archived receipt. An archived receipt is a receipt too, so inheritance seems natural.

> **Predict first:** the function `save_all` saves a list of receipts and has worked for years. What happens when an archived one, which must not be saved, gets into the list?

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

Nobody touched the function, and yet it broke. The word "is" let us down: an archived receipt is a receipt in conversation, but it does not do what the class `Receipt` promised.

Barbara Liskov (1987): if `S` is a subtype of `T`, then an object of type `T` in a program can be replaced with an object of type `S`, and the program stays correct. In simpler words: **code that works with the parent should not have to guess that it was given a subclass.**

Four rules for the methods of a subclass:

| Rule | What it means | A violation in "Smachno + Taxi" |
|---|---|---|
| **Do not strengthen preconditions** | the subclass does not demand more from the client than the parent does | `Delivery(order_id, district)` accepts any district, but `CourierDelivery` accepts only Podil |
| **Do not weaken postconditions** | the subclass guarantees at least as much as the parent | the parent promises `fare() >= 0`, the subclass returns `None` |
| **Keep the invariants** | the parent's integrity rules also hold in the subclass | the subclass allows a negative balance |
| **Do not raise new exceptions** | only those the parent's client is ready for | `save()` in the subclass raises `NotImplementedError` |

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

### LSP in practice: five rules for Python

Python does not check contracts when a class is defined, so it is especially easy to break LSP here. This is what you need to check in a subclass.

> **Predict first:** a factory creates deliveries from a list of classes. A taxi needs a driver, so Anna made the driver a required argument. Which of the three classes below will not be created?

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

If the extra thing really is required, that is a signal that "is a Delivery" does not fit here. Composition is better (a delivery **has** a driver, section [“OOP Principles in Python: Examples, Composition or Inheritance”](oop_principles.md)), or a separate alternative constructor with `@classmethod`.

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

> **Predict first:** the four classes below have the same method `nearest`. Which of them will break code written for the first one?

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

A contract test turns LSP from advice into a check: a new implementation (`PostgresFinder`, or `FakeFinder` for tests) is added to the list of classes and automatically goes through the same check. This is exactly how the adapters of ports are tested in clean architecture (section [“Clean Architecture in Python: Example with Ports and Adapters”](clean_architecture.md)).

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

## I: narrow interfaces

Iryna wants payment by card, by instalments and refunds. Anna describes a "real" payment method and adds cash:

```python
from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount): ...

    @abstractmethod
    def refund(self, amount): ...

    @abstractmethod
    def installments(self, amount, months): ...


class Cash(PaymentMethod):
    def pay(self, amount):
        return f"cash −{amount}"


try:
    print(Cash().pay(120))
except TypeError as error:
    print("TypeError:", error)
```

```text
TypeError: Can't instantiate abstract class Cash without an implementation for abstract methods 'installments', 'refund'
```

> **Predict first:** nobody pays cash by instalments. Should you add two empty methods to `Cash` so that Python goes quiet, or change the contract? How many methods does the till really call?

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

## D: depend on abstractions

The last request comes from Anna herself: to calculate the sum of an order on a laptop, on a train, without the internet.

```python
class PostgresRepository:
    def __init__(self):
        raise ConnectionError("no database")    # this is what happens on a train

    def save(self, customer, total): ...


class OrderService:
    def __init__(self):
        self.repo = PostgresRepository()        # it chose by itself what to work with

    def place(self, customer, price, qty):
        total = price * qty
        self.repo.save(customer, total)
        return total


try:
    print(OrderService().place("Olena", 120, 2))
except ConnectionError as error:
    print("ConnectionError:", error)
```

```text
ConnectionError: no database
```

> **Predict first:** you do not need a database to multiply 120 by 2. Which single line is in the way?

```python
class OrderService:
    def __init__(self, repo):                   # anything with a method save is passed in
        self.repo = repo

    def place(self, customer, price, qty):
        total = price * qty
        self.repo.save(customer, total)
        return total


class MemoryRepository:
    def __init__(self):
        self.rows = []

    def save(self, customer, total):
        self.rows.append((customer, total))


repo = MemoryRepository()
print(OrderService(repo).place("Olena", 120, 2), repo.rows)
```

```text
240 [('Olena', 240)]
```

High-level modules (business rules) do not depend on low-level modules (the database, SMS). Both depend on an abstraction that **the high level defines**. This is exactly what we did in clean architecture (section [“Clean Architecture in Python: Example with Ports and Adapters”](clean_architecture.md)): `PlaceOrder` declares the port `OrderRepository`, and `SqliteOrderRepository` implements it.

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

## All five in one table { #summary }

These are five principles of Robert Martin. Here is each one as a short phrase, with a sign that the code breaks it:

| Principle | The idea | Sign of a violation | Patterns that help |
|---|---|---|---|
| **S** — Single Responsibility | a class has one reason to change | the class `OrderManager` calculates the price, writes to the database and sends an SMS | Facade, Command, Service Layer |
| **O** — Open/Closed | open for extension, closed for modification | a new tariff = a new `elif` in an old function | Strategy, Decorator, Observer, Template Method |
| **L** — Liskov Substitution | a subclass can be used in place of its parent | a subclass raises `NotImplementedError` or changes the meaning of a method | correct hierarchies, composition |
| **I** — Interface Segregation | many narrow interfaces are better than one wide one | a class implements 10 methods and needs only 2 of them | Adapter, a `Protocol` with 1–2 methods |
| **D** — Dependency Inversion | depend on abstractions, not on concrete things | `OrderService` itself creates `PostgresRepository()` | Factory, Dependency Injection, Repository |

The principles help you find the cause of a pain, not decorate the code. A hundred-line script that nobody changes may break all five and still be a good script.

## Check your understanding

<details markdown="1">
<summary>A class has ten methods. Does it break S?</summary>

The number of methods proves nothing. Ask how many different people or reasons make you change it. Ten methods about one thing may have one reason.

</details>

<details markdown="1">
<summary>Why does a stub <code>refund()</code> with <code>raise NotImplementedError</code> in <code>Cash</code> break two principles at once?</summary>

The contract is too big for cash, that is I. And code that calls `refund` for any payment will break exactly on this subclass, that is L.

</details>

<details markdown="1">
<summary>A service receives its repository through the constructor, but one of its methods has <code>if isinstance(repo, PostgresRepository)</code>. Is D kept?</summary>

No. The object is passed in, but the service still depends on a concrete class. Passing a dependency in and depending on an abstraction are different things.

</details>

**Change one requirement.** Iryna asks to send the receipt by e-mail too, but only for orders above 1000 UAH. Which class of this chapter changes, and which ones should not find out?

**What comes next.** The registry of tariffs held functions instead of classes. When that is enough and when you need a class: [functions instead of classes](functions_instead_of_classes.md).

<!-- links -->

## Related pages and links

- **In this book:** [OOP Principles in Python: Examples, Composition or Inheritance](oop_principles.md) · [Clean Architecture in Python: Example with Ports and Adapters](clean_architecture.md) · [Clean Code in Python: Code Smells and Antipatterns](../choosing/clean_code.md)
- **Python Fundamentals:** [SOLID — review a change request](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/solid_principles/) · [Inheritance and polymorphism in delivery quotes](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
