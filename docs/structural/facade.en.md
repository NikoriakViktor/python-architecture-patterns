---
title: "Facade Pattern in Python: Example and UML"
description: "The Facade pattern in Python: one simple entrance to a complex subsystem. An example with placing an order, UML and the limits of a facade."
---

# Facade Pattern in Python: Example and UML

## Saturday. Two coffees and one reservation { #two-coffees }

“Did you zoom in on the [photo](decorator.md#night-fare)?” Solomiia asked the next morning.

“Yes. Two coffees. You got both of them, didn’t you?”

“Because Taras gave me his. He got a black coffee for himself. He never drinks it black.”

Anna looked again. One of the cups was sitting on three unopened sugar packets.

“If the bot gave you a number, it got to the end. They must have run out of milk after they reserved it.”

“How can we see when they reserved it?”

Anna asked Iryna for the records of both orders. She found the times when the two numbers were issued. She found both requests to the barista. Only Taras’s number appeared in the stock log.

“Maybe the log dropped a line,” she said. “Let’s replay both paths without taking any money.”

Anna borrowed three steps from an old Smachno exercise about ordering borscht. She traced the calls on paper. Look for two mistakes. One happened with the coffee. Anna is about to make the other herself.

```python
site = ["reserve", "charge", "cook"]
bot = ["charge", "cook"]
print(set(site) - set(bot))

patched = bot + ["reserve"]
print(set(site) == set(patched), site == patched)
```

```text
{'reserve'}
True False
```

The replay showed no stock request from the bot. On the second line, the first value compares sets of steps. The second compares sequences.

“I skipped the reservation in the bot. I’ll copy it from the website.”

She added “reserve” below the last line. The two lists now had the same set of steps.

“When the stockroom says there’s no milk,” Solomiia asked, “what am I supposed to do about the coffee I’ve already paid for?”

Anna crossed out her fix.

“Fine. I’ll give everyone a numbered checklist. The website team, the bot team, whoever builds the app.”

“We had a checklist yesterday. It’s still hanging behind the counter.”

Anna put down the phone. Three times she wrote “reserve first.” Then she remembered that a pickup order didn’t need a driver and began adding exceptions. Halfway through the third copy she stopped.

“If I spell out every detail, whoever draws the button has to know how the entire café works. If all I leave on the button is ‘Order’, who makes sure anything actually happens behind it?”

> Cover one of the three lists with your hand. How much of the rest does the person building the button need to know? Where should the other work happen?

The doorbell rang. Maksym had brought his neighbour’s dog. The blue pencil stuck out of his shirt pocket.

“Hold this for me?” He handed her the lead and bent down to tie his shoe.

On their walk they stopped at a photo shop. Maksym handed over a claim ticket.

“I’m here for my prints.”

The woman behind the counter checked the number, took an envelope from a drawer, counted the prints and marked the order as collected. Maksym couldn’t even see the printer.

“What if you’d come yesterday while they were still printing?” Anna asked outside.

“They’d have told me when to come back. Why?”

Anna borrowed his pencil. On the back of the ticket she wrote “collect prints” and underneath it “place order.”

“I’ve spent all morning telling people how to work behind the counter. All they need to do on this side is say what they want and get an answer. The website and the bot can make the same request. Someone behind the counter checks the reservation, waits for payment and only then passes the order on.”

“And makes the coffee too?”

“Why? We already have a barista.”

Anna circled the second line. The book she and Maksym had studied together called this simpler way into several subsystems a **Facade**.

## One door to several subsystems

Back home Anna returned to the exercise about delivering borscht and uzvar for 155 UAH. She kept the website and the bot on the customer’s side of the counter. Behind it were stock, payments, the kitchen, driver dispatch and notifications.

Read just `place_order` and the last few lines first. Where does the order stop if there are no ingredients? What if the ingredients are available but the bank declines the payment?

This model handles one order per run. Each run has its own stock and log. The exercise uses a fixed price. No money changes hands and no messages go out.

```python
class Stock:
    def __init__(self, available, log):
        self.available = available
        self.log = log
        self.reserved = False

    def reserve(self, dishes):
        self.log.append("reserve")
        self.reserved = all(dish in self.available for dish in dishes)
        return self.reserved

    def release(self):
        self.reserved = False
        self.log.append("release")


class Payments:
    def __init__(self, approved, log):
        self.approved = approved
        self.log = log

    def charge(self, customer, amount):
        self.log.append(f"charge {amount}")
        return self.approved


class Kitchen:
    def __init__(self, log):
        self.log = log

    def cook(self, dishes):
        self.log.append(f"cook {len(dishes)}")


class Drivers:
    def __init__(self, log):
        self.log = log

    def assign(self):
        self.log.append("assign")
        return "D1"


class Notices:
    def __init__(self, log):
        self.log = log

    def confirm(self, customer, driver):
        self.log.append(f"notify {customer} {driver}")


class OrderFacade:
    def __init__(self, stock, payments, kitchen, drivers, notices):
        self.stock, self.payments = stock, payments
        self.kitchen, self.drivers, self.notices = kitchen, drivers, notices

    def place_order(self, customer, dishes, amount):
        if not self.stock.reserve(dishes):
            return "unavailable"
        if not self.payments.charge(customer, amount):
            self.stock.release()
            return "declined"
        self.kitchen.cook(dishes)
        driver = self.drivers.assign()
        self.notices.confirm(customer, driver)
        return "accepted"


menu = ("borscht", "uzvar")


def setup(available=menu, approved=True):
    log = []
    orders = OrderFacade(Stock(available, log), Payments(approved, log),
                         Kitchen(log), Drivers(log), Notices(log))
    return orders, log


orders, log = setup()
print(orders.place_order("Olena", menu, 155))
print(log)
```

```text
accepted
['reserve', 'charge 155', 'cook 2', 'assign', 'notify Olena D1']
```

### One request, two callers

The website reads a form and the bot gets a name from the chat. Run the same fixed lunch through two fresh simulations. The logs should match.

```python
def from_site(orders, form):
    return orders.place_order(form["name"], menu, 155)


def from_bot(orders, name):
    return orders.place_order(name, menu, 155)


web, web_log = setup()
chat, chat_log = setup()
assert from_site(web, {"name": "Olena"}) == "accepted"
assert from_bot(chat, "Olena") == "accepted"
assert web_log == chat_log
print(web_log == chat_log)
```

```text
True
```

“Why check every line when the last one says the order was accepted?” Solomiia asked when Anna called back.

“Because yesterday we already had a number.”

### Two ways to miss lunch

Predict both logs. Which should show a reservation being released? In which would even attempting payment be a mistake?

```python
for available, approved in [(("uzvar",), True), (menu, False)]:
    orders, log = setup(available, approved)
    print(orders.place_order("Olena", menu, 155), log)
    assert not orders.stock.reserved
```

```text
unavailable ['reserve']
declined ['reserve', 'charge 155', 'release']
```

Stock knows whether the ingredients are available. Payments knows whether the bank approved the charge. The facade knows when to stop and whom to ask to release the reservation. The website and the bot display the result.

**Limits of the example.** Here the bank gives a definite refusal. If the connection drops after the request, the outcome is unknown. Check the payment status using the transaction ID. A facade alone cannot guarantee that all steps succeed or roll back together. A failed notification after cooking is no reason to run the whole order again either.

### Try both sides of the counter

1. **Library.** A reader wants to renew a book. Find the active loan, check for holds on that copy and update the due date. What do the librarian and the mobile app call? Which step must they skip if someone is waiting?
2. **Flood map.** A report needs a map for a specific hour. Find a raster, check its observation time, clip it to the basin and add a legend. What should happen if only yesterday’s image is available?
3. **Desk lamp.** The button already calls `lamp.turn_on()`. What complexity would another class with that same method hide?

<details markdown="1">
<summary>How Anna worked it out</summary>

The librarian and the app call `renew(loan_id)`. If there’s a hold, the service explains the refusal and leaves the due date alone. The library system owns the rules for holds.

Anna proposed `make_map(basin, observed_at)`. If that hour is missing, return “no data for this time” and the timestamp of the latest available image. Yesterday’s map can be requested separately. Clipping it and labelling it with today’s date would mislead the reader.

There’s nothing to simplify with the lamp yet. Revisit the idea when one button also needs to lower the blinds and turn on a projector.

</details>

## Facade: roles and diagram

| Card | |
|---|---|
| **Intent** | Give one simple entrance to a complex subsystem |
| **Task in "Smachno + Taxi"** | Placing an order involves the restaurant's stock, the payment, the kitchen, the search for a driver and the notifications. The "Order" button, the bot and the API must all do it in the same way and know nothing about the five subsystems |
| **Participants** | `Facade` (knows whom to call and in what order); the subsystem classes (they work without the facade too); the client (knows only the facade) |
| **When to use it** | several clients repeat the same sequence of calls; you need to hide the complexity of a library |
| **When not to use it** | the facade is turning into a "god object" that does everything and knows everything: split it into several |
| **The Pythonic way** | a module or a function of the service layer: `place_order(...)` (section [“Architecture Patterns in Python: Repository, DDD, CQRS and More”](../architecture/index.md), Service Layer) |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Client
    class Facade {
        +operation()
    }
    Client --> Facade
    Facade --> SubsystemA
    Facade --> SubsystemB
    Facade --> SubsystemC
```

**In "Smachno + Taxi":**

```mermaid
sequenceDiagram
    participant C as Client
    participant F as OrderFacade
    participant S as Stock
    participant P as Payments
    C->>F: place_order(...)
    F->>S: reserve(dishes)
    alt unavailable
        F-->>C: unavailable
    else reserved
        F->>P: charge(Olena, 155)
        alt declined
            F->>S: release()
            F-->>C: declined
        else approved
            Note over F: Fulfilment (diagram 2)
            F-->>C: accepted
        end
    end
```

```mermaid
sequenceDiagram
    participant F as OrderFacade
    participant K as Kitchen
    participant D as Drivers
    participant N as Notices
    F->>K: cook(dishes)
    F->>D: assign()
    D-->>F: D1
    F->>N: confirm(Olena, D1)
```

## Check your understanding

<details markdown="1">
<summary>Where would you change the wording of the SMS confirmation?</summary>

In `Notices.confirm`. It already gets the driver ID. The facade and clients need no changes.

</details>

<details markdown="1">
<summary>Is it forbidden to call <code>Kitchen</code> directly?</summary>

No. A facade gives a convenient entrance, but it does not lock the subsystem.

</details>

<details markdown="1">
<summary>How do you notice that a facade has become a god object?</summary>

People change it for different reasons: payments today, reports tomorrow, then the driver schedule. Split it by use case.

</details>

**Change one requirement.** Add pickup. Skip driver assignment but keep the acceptance notice. Check the log. Did the bot have to learn how to find a driver?

That evening Maksym sent two shots of a print from the envelope. It was the bench they’d once photographed twice. On the back, in blue pencil, he’d written “You pick the third angle.”

“You’ve taken it again,” he wrote.

Anna felt the pencil in her pocket.

“Guess we’ll have to meet again.”

Solomiia sent a photo too. Three sugar packets and a note from Taras. “You order next time. I already know how you take yours.”

**Next.** Iryna wants to see a hundred thousand rides on a map of the day. How many copies of the same car icon do we need? [Flyweight](flyweight.md#one-taxi).

<!-- links -->

## Related pages and links

- **In this book:** [Adapter Pattern in Python: Example and UML](adapter.md) · [Service Layer Pattern in Python: One Use Case, Many Entrances](../architecture/service_layer.md) · [Adapter vs Decorator vs Proxy vs Facade in Python](comparison.md)
- **Python Fundamentals:** [Facade — one request to the dispatcher](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_facade/)
- **Notes Chat App (Django):** [Django Services — the business logic layer](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_services_full/)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/facade)
