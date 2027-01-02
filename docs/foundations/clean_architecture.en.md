---
title: "Clean Architecture in Python: Example with Ports and Adapters"
description: "Clean architecture on a delivery service: four circles, the dependency rule, ports and adapters, the same Python code before and after."
---

# Clean Architecture in Python: Example with Ports and Adapters

## Monday. What happens if I just look? { #preview }

[On Saturday Dmytro offered Maksym his first paid job since coming home from the front.](https://nikoriak.dev/news_hub/en/tutorials/15_cloud/checkpoint/#offer) Three hours to review one change to News Hub. At nine Maksym sat down at the kitchen table. Above him, the young man on the steps of Smachno smiled down from the frame.

He and Anna had arranged a fifteen-minute call at ten, just after her morning meeting at the charity.

“I think I’m done already,” Maksym said by way of hello. “How about you?”

“I think I’ve missed your first day at work. At least show me what you’ve been doing.”

Dmytro wanted the admin page to show what would happen to a queued job **if a worker picked it up right now**. They used Olena’s imaginary bus trip. She’d cancelled subscription 41 and taken out a new one, 42. A job from the old subscription was still in the queue.

“The agent used the same function the worker calls. I like that. No chance of two rules drifting apart. I opened the old job, got ‘old subscription’, checked the outgoing messages. Empty.”

“Who picked forty-one for the test?”

“The agent. I asked it to write the tests too.”

“Give it one more job. Ask it to find a case where its change breaks your promise to Dmytro. Tell it to leave the code alone for now.”

A minute later the agent suggested opening the current job. Maksym was already reaching for the mouse.

“On a copy,” Anna added.

### Two clicks

In this shortened example we supply fixed answers in place of `decide` and use a list instead of a messaging service. Predict what will be in the list after previewing the job for subscription 42.

```python
def process(job, decide, send):
    result = decide(job)
    if result == "send":
        send(job)
    return result


def preview(job, decide, send):
    return process(job, decide, send)


outbox = []
assert preview("41", lambda job: "old_subscription", outbox.append) == "old_subscription"
assert outbox == []
print(preview("42", lambda job: "send", outbox.append))
print(outbox)
```

```text
send
['42']
```

“Did I just send Dmytro’s mum a bus?” Maksym asked.

“Luckily for you, Dmytro’s mum is a list today.”

He read the first test again.

“When there was nothing to send, I checked that nothing went out. When there was something to send, I didn’t even look.”

“We could copy the conditions into a separate function for the page,” Anna suggested. “Leave out the sending part.”

“On Wednesday you wanted to copy those extra thirty hryvnias for the driver too.”

Anna leaned back in her chair.

“All right. Call the worker and I might send something. Copy the conditions and a month from now the admin page could say one thing and the worker do another. Where do I get the worker’s answer if I don’t want it to start work at all?”

Maksym disappeared from the screen. She heard his chair scrape back.

> Pause here. What facts would you put in front of Anna so she could explain why a job would be skipped even without access to News Hub?

Maksym came back with a paper bag.

“You still have the station plan?” Anna laughed.

“I do. Here, under the clock, I’ve written the subscription ID from the job. Forty-one. And on the right, where you drew the platform, the active subscription. Forty-two. What would you do?”

“Skip it. That job belongs to the old subscription.”

“What’s the name of the table in Dmytro’s database where I got forty-two?”

“How would I know? I’ve never even seen…”

She leaned closer to the screen.

“I’ve already answered you. It makes no difference to me where you got the numbers. Give me the revision from the job and the operator’s latest revision too. I can work out the rest.”

Anna drew two arrows on a sheet of paper. One from the preview page, one from the worker. Both pointed to `decide`.

“Let the worker handle delivery once it gets the answer. The page doesn’t even need a phone number.”

“Write down what you need from the database.”

“I told you I don’t know your tables.”

“Good.”

She wrote, “I give you a reader and a trip. Give me the active subscription ID or tell me there isn’t one, and give me the current revision for the trip.”

### Whose requirement is it?

Anna expressed that requirement in the language of the task. That’s a **port**. Maksym can fetch the data from a database or a dictionary as long as he honours that agreement. An implementation like that is an **adapter**. In clean architecture the rule imports nothing from FastAPI, Telegram or the database layer.

Run the example separately in Python 3.10 or later. For a known trip, `read` returns a pair of values. The checks run in sequence. For an old subscription with an outdated revision, the subscription is the first reason reported.

```python
from typing import Protocol


class Snapshot(Protocol):
    def read(self, reader: str, trip: int) -> tuple[int | None, int]: ...


def decide(job, active_id, current_revision):
    reader, trip, subscription_id, revision = job
    if active_id is None:
        return "cancelled"
    if active_id != subscription_id:
        return "old_subscription"
    if revision != current_revision:
        return "old_revision"
    return "send"


def preview(job, source: Snapshot):
    reader, trip, _, _ = job
    active_id, revision = source.read(reader, trip)
    return decide(job, active_id, revision)


class Memory:
    def __init__(self):
        self.rows = {("Olena", 17): (42, 3)}

    def read(self, reader, trip):
        return self.rows[reader, trip]


source = Memory()
old = ("Olena", 17, 41, 2)
current = ("Olena", 17, 42, 3)
assert preview(old, source) == "old_subscription"
assert preview(("Olena", 17, 42, 2), source) == "old_revision"
print(preview(current, source))

source.rows["Olena", 17] = (None, 3)
print(preview(current, source))
assert preview(current, source) == "cancelled"
```

```text
send
cancelled
```

“First it says ‘send’, then ‘cancelled’,” Anna said. “Which one are you showing Dmytro?”

“Both. I was going to label it ‘Will be sent’. Now I’ll put ‘If checked now’ and show the time of the check.”

The preview reads the state and returns a decision. It neither claims the job nor authorises future delivery. Before actual delivery the worker needs to get fresh data and apply the same rule again. Here the adapter only reads a dictionary. Writing `Protocol` doesn’t prevent another adapter from changing data. That property needs a separate test.

**Your turn.** After the first preview, keep subscription 42 active but change revision 3 to 4. What reason should Dmytro see for the revision 3 job? How would you check that ten previews left both the queue and the outgoing messages untouched? Which test can’t you run with just a dictionary?

“Anna, I thought you only had fifteen minutes.”

“I’ve still got two. Why didn’t you tell me yesterday you were nervous?”

Maksym turned the bag over.

“I was up till two last night trying to work out how to tell Dima I wouldn’t finish in time. And at ten this morning I nearly handed it over with that bug.”

“Can I tell you something too? If you hadn’t reminded me about those thirty hryvnias, I’d have two copies of the rule by now.”

He picked up a pen.

“Are you writing this down?”

“Where you went wrong? Of course. I’ve still got half a station free on the back.”

At 11:52 Dmytro received the example, both test results and a short explanation of why Maksym recommended rejecting the agent’s change. The admin page was still to be built.

*How’s tomorrow for you?* Dmytro wrote.

Maksym checked his calendar. Tuesday was empty.

*I’d like to sleep in tomorrow. I can do Wednesday from nine. Will you show me how your worker picks up a job first?*

He put the phone on the windowsill, took the pan off the stove and sat down to lunch while it was hot.

[Wednesday in News Hub. Why did Olena see the same correction twice?](https://nikoriak.dev/news_hub/en/tutorials/15_cloud/checkpoint/#two-workers)

### Anna’s old notebook

After the call with Maksym, Anna returned to the charity’s report. “Can I check the amount in the agreement without Ihor’s dispatch system?” She remembered her first attempt to isolate a rule back at the café. Here is that old Smachno exercise.

Iryna asks for a small thing: "Raise the minimum order to 150 UAH." Anna changes one number and wants to check it. For that she needs a database and a phone that will receive an SMS. Something is wrong here: a rule about money has nothing to do with a phone.

**In short.** Clean architecture separates business rules from the database, the framework and external services. There is one main rule: dependencies in the code point only inward. The inner code declares an interface (a port), and the outer code implements it (an adapter). That is why the rules can be tested without a database.

## The problem: everything in one function

This is what the first version of placing an order in "Smachno + Taxi" often looks like:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (customer TEXT, total INT, status TEXT)")


def handle_post_order(request_json):           # the "controller" does everything
    items = request_json["items"]
    total = sum(item["price"] * item["qty"] for item in items)
    if total < 100:                            # a business rule
        return {"status": 400, "error": "the minimum order is 100 UAH"}
    if request_json.get("night"):
        total = round(total * 1.2)             # one more business rule
    db.execute("INSERT INTO orders VALUES (?, ?, 'new')",
               (request_json["customer"], total))          # the database
    print(f"SMS {request_json['customer']}: accepted, {total} UAH")  # the notification
    return {"status": 201, "total": total}


print(handle_post_order({"customer": "Olena", "items": [{"price": 120, "qty": 1}]}))
```

```text
SMS Olena: accepted, 120 UAH
{'status': 201, 'total': 120}
```

It works. Now try three ordinary requests on this code.

> **Predict first:** what do you have to start in order to check only the rule "at least 100 UAH"? What happens to this rule when a Telegram bot starts taking orders too?

- to check the rule "at least 100 UAH", a test has to create a database and catch an SMS;
- a Telegram bot that also places orders will copy these rules, and in a month the two copies will differ;
- moving from SQLite to PostgreSQL will touch the function that holds the rules about money.

There is one cause: **the business rules are mixed with the details**, that is, the web, the database and SMS.

> **Predict first:** look at the lines of the function again. Who asks to change each of them: Iryna, or the person who changes the database? Which lines would make sense even if there were no program and orders were written in a notebook?

<details markdown="1">
<summary>Check yourself</summary>

The minimum sum and the night surcharge would work in a notebook too. SQL, JSON and SMS disappear without a program. So the function holds two different kinds of code, and they change for different reasons.

</details>

## Four circles

GoF patterns answer the question "how do I arrange a few classes?". But there is a bigger question to answer first: **where in the program does each class live, and what is it allowed to depend on?** Without this answer even a perfect Strategy ends up in an HTTP request handler next to SQL, and you can neither test it nor move it.

In the book *Clean Architecture* (2017), Robert Martin ("Uncle Bob") brought together the ideas of hexagonal architecture (Alistair Cockburn, "ports and adapters"), "onion" architecture (Jeffrey Palermo) and DDD in one scheme: **clean architecture**.

Clean architecture splits the code into concentric layers. The closer to the center, the more stable and valuable the code is, and the less it knows about the outside world.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph FW ["4 · Frameworks and drivers: FastAPI, Django, SQLite, Telegram API"]
        subgraph IA ["3 · Interface adapters: controllers, repositories, presenters"]
            subgraph UC ["2 · Use cases: PlaceOrder, CancelOrder"]
                EN["1 · Entities<br>Order, Money, rules"]
            end
        end
    end

    class EN success
```

| Circle | What lives there | In "Smachno + Taxi" | It changes when… |
|---|---|---|---|
| **1. Entities** | business objects and rules that would exist even without the program | `Order`, `Money`, the rule "at least 100 UAH", "the night surcharge is 20%" | the business itself changes |
| **2. Use Cases** | what the application *does*: the sequence of steps in one user action | `PlaceOrder`: check → save → notify | the product gets a new feature |
| **3. Interface Adapters** | translators between the format of the use cases and the format of the outside world | the HTTP controller, `SqliteOrderRepository`, `SmsNotifier`, the JSON presenter | the API, the database schema or the response format changes |
| **4. Frameworks & Drivers** | other people's code that we only configure | FastAPI, Django ORM, `sqlite3`, the Telegram library | a library is updated or we change the provider |

## The dependency rule

> **Predict first:** the circles are drawn. Which of them may know about the others: may `Order` call the database? And may the database know about `Order`?

Everything rests on one rule:

> **Dependencies in the code point only inward.** An inner circle knows nothing about an outer one: it does not import its modules and does not mention its classes, functions or data formats.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    F["Frameworks<br>FastAPI, sqlite3"] --> A["Adapters<br>controller, repository"]
    A --> U["Use cases<br>PlaceOrder"]
    U --> E["Entities<br>Order"]
    E -. "❌ forbidden" .-> A

    class F step
    class A decision
    class U warning
    class E success
```

`domain/order.py` does not do `import sqlite3` and does not do `from fastapi import ...`. You can check this literally, by searching for imports (large projects automate it with a tool called `import-linter`).

## How a use case calls the database if it cannot import it

The use case `PlaceOrder` has to save the order. The database is in the outer circle. How do you call something outside without depending on it?

> **Predict first:** you may not import the repository, and the order has to be saved. Then who should describe **what** a repository can do: the one that saves, or the one that needs the saving?

The answer is **dependency inversion** (the letter D in SOLID). The inner circle **itself declares the interface** it needs: a **port**. The outer circle **implements** it: an **adapter**. The call goes outward, but the dependency in the code points inward.

```mermaid
classDiagram
    direction LR
    class PlaceOrder {
        -OrderRepository repo
        -Notifier notifier
        +execute(customer, items, night) int
    }
    class OrderRepository {
        <<interface>>
        +add(order)
    }
    class Notifier {
        <<interface>>
        +send(customer, text)
    }
    class SqliteOrderRepository {
        +add(order)
    }
    class SmsNotifier {
        +send(customer, text)
    }
    PlaceOrder --> OrderRepository : port
    PlaceOrder --> Notifier : port
    OrderRepository <|.. SqliteOrderRepository : adapter
    Notifier <|.. SmsNotifier : adapter
```

`PlaceOrder` and both interfaces are in the inner circle. `SqliteOrderRepository` and `SmsNotifier` are in the outer one, and their realization arrows point **inward**.

At run time a request crosses the boundaries like this:

```mermaid
sequenceDiagram
    actor K as Customer
    participant C as Controller<br>adapter
    participant U as PlaceOrder<br>use case
    participant O as Order<br>entity
    participant R as SqliteOrderRepository<br>adapter
    participant N as SmsNotifier<br>adapter
    K->>C: POST /orders JSON
    C->>U: execute("Olena", items, night=True)
    U->>O: Order(...)
    O-->>U: the order, rules checked
    U->>R: add(order) through the port
    U->>N: send("Olena", ...) through the port
    U-->>C: 432
    C-->>K: 201 {"total": 432}
```

## The same code, split into layers

Below is the same scenario, split into circles. In a project these would be separate packages (we show them [below](#packages)). Here it is one file, so that you can run it.

```python
# ───────── 1. Entities: domain/ ─────────────────────────────────────
from dataclasses import dataclass
from typing import Protocol


class DomainError(Exception):
    pass


@dataclass(frozen=True)
class Item:
    dish: str
    price: int
    qty: int = 1


@dataclass
class Order:
    customer: str
    items: tuple
    night: bool = False
    status: str = "new"

    MIN_TOTAL = 100

    def __post_init__(self):
        if self.subtotal() < self.MIN_TOTAL:
            raise DomainError(f"the minimum order is {self.MIN_TOTAL} UAH")

    def subtotal(self):
        return sum(item.price * item.qty for item in self.items)

    def total(self):
        return round(self.subtotal() * 1.2) if self.night else self.subtotal()


# ───────── 2. Use cases: application/ (+ the ports they need) ───────
class OrderRepository(Protocol):
    def add(self, order: Order) -> None: ...


class Notifier(Protocol):
    def send(self, customer: str, text: str) -> None: ...


class PlaceOrder:
    def __init__(self, repo: OrderRepository, notifier: Notifier):
        self.repo, self.notifier = repo, notifier

    def execute(self, customer, items, night=False):
        order = Order(customer, tuple(Item(**i) for i in items), night)
        self.repo.add(order)
        self.notifier.send(customer, f"accepted, {order.total()} UAH")
        return order.total()


# ───────── 3. Adapters: adapters/ ───────────────────────────────────
import sqlite3


class SqliteOrderRepository:
    def __init__(self, connection):
        self.db = connection
        self.db.execute("CREATE TABLE IF NOT EXISTS orders (customer, total, status)")

    def add(self, order):
        self.db.execute("INSERT INTO orders VALUES (?, ?, ?)",
                        (order.customer, order.total(), order.status))


class SmsNotifier:
    def send(self, customer, text):
        print(f"SMS {customer}: {text}")


def post_order_controller(request_json, use_case):   # HTTP → use case → HTTP
    try:
        total = use_case.execute(request_json["customer"], request_json["items"],
                                 request_json.get("night", False))
        return {"status": 201, "total": total}
    except DomainError as error:
        return {"status": 400, "error": str(error)}


# ───────── 4. Assembly (composition root): main.py ─────────────────
use_case = PlaceOrder(SqliteOrderRepository(sqlite3.connect(":memory:")), SmsNotifier())
print(post_order_controller({"customer": "Olena", "night": True,
                             "items": [{"dish": "borscht", "price": 120, "qty": 3}]}, use_case))
print(post_order_controller({"customer": "Taras",
                             "items": [{"dish": "uzvar", "price": 35}]}, use_case))
```

```text
SMS Olena: accepted, 432 UAH
{'status': 201, 'total': 432}
{'status': 400, 'error': 'the minimum order is 100 UAH'}
```

> **Predict first:** in the first version checking a rule needed a database and an SMS. What do you now have to put in their place to test the night surcharge?

Now you can check the business rules **without a database, without HTTP and without SMS**: put simple fakes into the ports ([Testing with pytest](https://nikoriak.dev/python-fundamentals/en/04_program/09_pytest/)):

```python
from dataclasses import dataclass


class DomainError(Exception):
    pass


@dataclass
class Order:
    customer: str
    subtotal: int
    night: bool = False

    def __post_init__(self):
        if self.subtotal < 100:
            raise DomainError("the minimum order is 100 UAH")

    def total(self):
        return round(self.subtotal * 1.2) if self.night else self.subtotal


class PlaceOrder:
    def __init__(self, repo, notifier):
        self.repo, self.notifier = repo, notifier

    def execute(self, customer, subtotal, night=False):
        order = Order(customer, subtotal, night)
        self.repo.add(order)
        self.notifier.send(customer, f"accepted, {order.total()} UAH")
        return order.total()


class FakeRepo:                         # an adapter for tests: a list in memory
    def __init__(self):
        self.saved = []

    def add(self, order):
        self.saved.append(order)


class FakeNotifier:
    def __init__(self):
        self.sent = []

    def send(self, customer, text):
        self.sent.append((customer, text))


def test_night_surcharge():
    repo, notifier = FakeRepo(), FakeNotifier()
    assert PlaceOrder(repo, notifier).execute("Olena", 360, night=True) == 432
    assert len(repo.saved) == 1
    assert notifier.sent == [("Olena", "accepted, 432 UAH")]


def test_minimum_rejected_and_nothing_saved():
    repo = FakeRepo()
    try:
        PlaceOrder(repo, FakeNotifier()).execute("Taras", 35)
    except DomainError:
        pass
    assert repo.saved == []


test_night_surcharge()
test_minimum_rejected_and_nothing_saved()
print("the use case tests passed, with no database and no network")
```

```text
the use case tests passed, with no database and no network
```

## Layers as packages (the UML package diagram) { #packages }

In a real project the circles are packages. The arrows on a package diagram are the allowed `import`s:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    M["main.py<br>puts everything together"]
    API["adapters/api.py<br>FastAPI routes"]
    DB["adapters/sqlite_repo.py"]
    SMS["adapters/sms.py"]
    APP["application/<br>place_order.py, ports.py"]
    DOM["domain/<br>order.py, money.py"]
    M --> API
    M --> DB
    M --> SMS
    API --> APP
    DB --> APP
    SMS --> APP
    DB --> DOM
    APP --> DOM

    class M step
    class API,DB,SMS decision
    class APP warning
    class DOM success
```

```text
smachno_taxi/
├── domain/              # 1 · entities: pure Python, no framework imports
│   ├── order.py
│   └── money.py
├── application/         # 2 · use cases + ports (Protocol / ABC)
│   ├── ports.py
│   └── place_order.py
├── adapters/            # 3 · port implementations and inbound adapters
│   ├── api.py           #     FastAPI routes → a use case call
│   ├── sqlite_repo.py
│   └── sms.py
└── main.py              # 4 · composition root: creates adapters and passes them to use cases
```

The only place that knows **everything** is `main.py` (the **composition root**). This is where concrete adapters are plugged into the ports. In FastAPI this role is often played by `Depends(...)`, and in Django by `settings.py` and `apps.py`.

## The boundary between layers: what crosses it

**Plain data** crosses the boundary, not framework objects. The use case receives `customer: str` and a list of dictionaries, not a `fastapi.Request`. It returns a number or a `dataclass`, not a `JSONResponse`. Otherwise the inner circle starts to depend on the outer one through "foreign" types: the dependency rule is broken even though there is no `import`.

| What we pass across the boundary | What we do not pass |
|---|---|
| `str`, `int`, a `dataclass`, a DTO, a dictionary | `Request`, `HttpResponse`, a Django ORM model, a database cursor |
| the domain error `DomainError` | `HTTPException(status_code=400)` |
| an interface (a port) | a concrete adapter class |

## Where GoF patterns live in the layers

Clean architecture is the frame, and patterns are the details inside each circle. So later in the chapter, for each pattern, we will mention the layer where it usually appears.

| Layer | Typical patterns | What they do there |
|---|---|---|
| **Entities** | State, Strategy, Composite, Value Object, Specification | business behavior and rules without I/O |
| **Use cases** | Command, Template Method, Observer (domain events), Unit of Work, ports | orchestrate the steps of one action |
| **Adapters** | Adapter, Repository, Facade, Proxy (cache), Decorator (retries, logging), Presenter | translate to and from the outside world |
| **Assembly** | Factory, Abstract Factory, Builder, Singleton (one configuration) | create and connect objects |

## When clean architecture is too much

Four circles have a price: more files, more interfaces and more "translation" of data between layers. For a 200-line script, a weekend prototype or a simple CRUD admin in Django they do not pay off. Martin himself advises you to start simple and **draw boundaries when a change appears that you need protection from**: a second database, a second channel (a bot and a website), complex rules that have to be tested separately.

The minimal version, which almost always pays off: **move the business rules out of the handlers into ordinary functions or classes that import no framework**. That is already half of clean architecture.

> **More detail:** the layers Layers → Service Layer → Repository → Unit of Work are explained in section [“Architecture Patterns in Python: Repository, DDD, CQRS and More”](../architecture/index.md).

## Check your understanding

<details markdown="1">
<summary>The port <code>OrderRepository</code> is next to the use case, not next to SQLite. Why?</summary>

It is defined by the one who needs the saving. If the port were next to the adapter, the use case would import the outer circle, and the dependency rule would be broken.

</details>

<details markdown="1">
<summary>The use case does not import FastAPI, but it takes <code>request</code> and reads <code>request.json()</code>. Is the rule kept?</summary>

No. There is no import, but the use case knows the shape of somebody else's object. A Telegram bot has no `request`, so it cannot call this use case.

</details>

<details markdown="1">
<summary>Where in "Smachno" should the rule "no more than five orders per driver" go?</summary>

Into the entities: it would work with a notebook too. Where to get the number of the driver's orders is decided by the use case, through a port.

</details>

**Change one requirement.** A Telegram bot now takes orders too. Which files appear, and which do not change at all?

**What comes next.** The arrows in these diagrams have an exact meaning. Let us learn to read them: [UML for developers](uml.md).

<!-- links -->

## Related pages and links

- **In this book:** [SOLID Principles in Python Explained with Examples](solid.md) · [Architecture Patterns in Python: Repository, DDD, CQRS and More](../architecture/index.md) · [Dependency Injection in Python: Composition Root Example](../architecture/composition_root.md)
- **Python Fundamentals:** [Dependency injection — test an SMS gateway offline](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_dependency_injection/)
- **Notes Chat App (Django):** [Services and Selectors](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/services_selectors/)
- **News Hub (FastAPI):** [Патерн Repository](https://nikoriak.dev/news_hub/05_databases/repository_pattern/) (in Ukrainian)
- **Python documentation:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol) · [`abc`](https://docs.python.org/3/library/abc.html)
- **Read more:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
