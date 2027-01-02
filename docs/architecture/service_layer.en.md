---
title: "Service Layer Pattern in Python: One Use Case, Many Entrances"
description: "The Service Layer pattern in Python: one use case for the website, the bot and the tests. What belongs in the route, the service and the model."
---

# Service Layer Pattern in Python: One Use Case, Many Entrances

Anna recreates an old Smachno failure for Solomiia. The order is already on the stove, and the customer cancelled it in Telegram and got the money back. The website does not allow this: Anna added a check in the summer. "The check is there," she says. "It is at one door," answers Maksym. "How many doors do we have?"

Anna opened both versions side by side.

“I’ll copy the rule into the bot. How can I be sure tomorrow’s fix will reach both copies?”

> Cross out the channel on both requests. What remains beside the order number?

“The same request to cancel. Both entry points can call one use case. The order can decide whether cancellation is still allowed.”

**In short.** A service layer gathers the steps of one use case into one function, for example `cancel_order`. The site, the bot and the tests call it, so they behave the same way. The function knows nothing about HTTP and does not hold the rules: the model checks them, and the entrance chooses the response code.

| Card | |
|---|---|
| **Intent** | Keep the steps of one **use case** in one place, no matter who starts it |
| **Problem** | The website, the bot, a background job and a test repeat the same steps, and the copies drift apart |
| **Steps of a use case** | get the aggregate through the UoW or repository → call a method of the model → `commit` → return the result |
| **Layer** | circle 2 in the chapter [“Clean architecture”](../foundations/clean_architecture.md) |
| **Pythonic form** | a plain function; a class is useful when several use cases share the same dependencies |

The examples on this page continue one another: run them from top to bottom.

## The naive attempt: the use case inside the entrance

To avoid installing a web framework, a route here is a function that takes a dictionary and returns a status code.

```python
orders = {"A-1": {"total": 155, "status": "cooking"}}
refunds = []


def web_cancel(request):
    order = orders[request["ref"]]
    if order["status"] != "new":
        return 409, "already cooking"
    order["status"] = "cancelled"
    refunds.append(order["total"])
    return 200, "cancelled"


def bot_cancel(text):
    order = orders[text.split()[1]]             # a copy made in the spring
    order["status"] = "cancelled"
    refunds.append(order["total"])
    return "Cancelled, we will return the money"


print(web_cancel({"ref": "A-1"}))
print(bot_cancel("/cancel A-1"))
print(orders["A-1"]["status"], refunds)
```

```text
(409, 'already cooking')
Cancelled, we will return the money
cancelled [155]
```

> 🤔 **Predict first:** which lines of the two functions are really different, and which should be shared?

Only the first and the last: how to read the number and how to answer. Everything between them is the use case "cancel an order", and there is one of it.

## The solution: thin entrances and one use case

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Web["website route"] --> Service["cancel_order(ref, uow)"]
    Bot["bot command"] --> Service
    Test["test"] --> Service
    Service -->|"1. get"| Repo["repository"]
    Service -->|"2. cancel()"| Order["Order: the rule"]
    Service -->|"3. commit"| Done["saved"]

    class Web,Bot,Test,Repo step
    class Service warning
    class Order decision
    class Done success
```

```python
from dataclasses import dataclass, replace


class OrderError(Exception):
    """The use case is impossible: the text may be shown to the customer."""


class OrderNotFound(OrderError):
    pass


class TooLate(OrderError):
    pass


@dataclass
class Order:
    ref: str
    total: int
    status: str = "new"

    def cancel(self):                           # the rule lives in the model
        if self.status != "new":
            raise TooLate(f"{self.ref}: the kitchen has already started")
        self.status = "cancelled"


class FakeUnitOfWork:                           # the program has SqlUnitOfWork here
    def __init__(self, *orders):
        self.saved = {order.ref: order for order in orders}

    def __enter__(self):
        self.changed = {}
        return self

    def __exit__(self, *exc):
        self.changed = {}

    def get(self, ref):
        if ref not in self.saved:
            raise OrderNotFound(f"{ref}: no such order")
        return replace(self.saved[ref])

    def save(self, order):
        self.changed[order.ref] = order

    def commit(self):
        self.saved.update(self.changed)


def cancel_order(ref, uow):                     # the use case: the order of steps
    with uow:
        order = uow.get(ref)
        order.cancel()
        uow.save(order)
        uow.commit()
    return order.total                          # how much to return


def web_cancel(request, uow):                   # an entrance: translate in and out
    try:
        refund = cancel_order(request["ref"], uow)
    except OrderNotFound as error:
        return 404, str(error)
    except TooLate as error:
        return 409, str(error)
    return 200, {"refund": refund}


def bot_cancel(text, uow):
    try:
        refund = cancel_order(text.split()[1], uow)
    except OrderError as error:
        return f"Sorry. {error}"
    return f"Cancelled, we will return {refund} UAH"


uow = FakeUnitOfWork(Order("A-1", 155, "cooking"), Order("A-2", 60), Order("A-3", 90))
print(web_cancel({"ref": "A-1"}, uow), "|", bot_cancel("/cancel A-1", uow))
print(web_cancel({"ref": "A-2"}, uow), "|", bot_cancel("/cancel A-3", uow))
print(web_cancel({"ref": "A-9"}, uow))
```

```text
(409, 'A-1: the kitchen has already started') | Sorry. A-1: the kitchen has already started
(200, {'refund': 60}) | Cancelled, we will return 90 UAH
(404, 'A-9: no such order')
```

Now both entrances refuse in the same way, each in its own language: the website with the code 409, the bot with a sentence. The use case knows nothing about HTTP or Telegram.

## A test of three lines

```python
uow = FakeUnitOfWork(Order("T-1", 100))
assert cancel_order("T-1", uow) == 100
assert uow.saved["T-1"].status == "cancelled"
try:
    cancel_order("T-1", uow)
except TooLate as error:
    print("TooLate:", error)
```

```text
TooLate: T-1: the kitchen has already started
```

No server, no request, no database. But look at the message.

> 🤔 **Predict first:** is it true that the kitchen has started cooking T-1?

<details markdown="1">
<summary>Check yourself</summary>

No, the order is already cancelled. The rule refused correctly and explained it wrongly: the condition `!= "new"` joined two different reasons. A test that prints the message showed it before a customer did. Fix it in `Order.cancel`, and both entrances get the new explanation without any change.

</details>

## What goes where

| Question | Where the answer lives |
|---|---|
| Is the request well formed? Who is this user? | the entrance: a route, a form, a bot command |
| What to load, what to call, when to save? | the service |
| May this order be cancelled? | the model: `Order.cancel()` |
| How to write it to a table? | the [repository](repository.md) |
| Which status code to return? | the entrance |

## Two traps

**The service knows about HTTP.** If `cancel_order` takes a `request` or raises `HTTPException`, the bot and a background job can no longer call it. A service takes plain values and raises its own exceptions.

**All the rules are in the service.** The check of the status easily settles in `cancel_order`, and `Order` becomes a bag of fields. Then the use case "cancel all orders of the shift" writes it a second time. Such a model is called **anemic**. A rule about one order belongs to the order, and the service decides only the order of steps.

## In real projects

- **Django.** The functions `create_note` and `update_note` in the [services of Notes Chat App](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_services_full/) take ready values and not a `request`, so both the pages and the API call them.
- **FastAPI.** A route gets the session through `Depends`, calls the function and translates its exceptions. [News Hub](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/) explains how `Depends` works (in Ukrainian). A shared translation of exceptions can live in `@app.exception_handler`.

## When you do not need it

- The service only calls `repository.get()` and returns the result. Such a layer decides nothing: let the route read directly.
- There is one entrance with two steps, and no second one in sight. Moving a function out later takes a few minutes.

## Check your understanding

<details markdown="1">
<summary>Why does the service return the amount and not the ready text "Cancelled, we will return 60 UAH"?</summary>

Only the bot needs the text. The website needs a number, and another language needs another sentence. The entrance decides how to show it.

</details>

<details markdown="1">
<summary>Why do <code>TooLate</code> and <code>OrderNotFound</code> share the parent <code>OrderError</code>?</summary>

The bot answers both in the same way and catches the parent. The website needs different codes, so it catches each one. And neither hides a real bug in the program, such as a `KeyError`.

</details>

<details markdown="1">
<summary>May one service call another?</summary>

It may, but watch the `commit`: if the inner one has saved its part and the outer one then fails, a half remains. It is better to move the shared steps into a function without `commit`, or to pass them on with an [event](domain_events.md).

</details>

**Change one requirement.** Iryna, the café owner, may cancel an order even when it is being cooked. What changes in the entrance, in the service and in the model?

**What comes next.** There is one scenario for every entry point. Yet after it an SMS must be sent and points added, and the service grows again: [events](domain_events.md).

<!-- links -->

## Related pages and links

- **In this book:** [Unit of Work: all or nothing](unit_of_work.md) · [Domain events](domain_events.md) · [Facade](../structural/facade.md)
- **Notes Chat App (Django):** [Services and Selectors](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/services_selectors/)
- **News Hub (FastAPI):** [Залежності: Depends](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/) (in Ukrainian)
- **Python Fundamentals:** [Service and aggregate](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_service_aggregate/)
- **Read more:** [Architecture Patterns with Python: Service Layer](https://www.cosmicpython.com/book/chapter_04_service_layer.html)
