---
title: "Django vs FastAPI vs Flask: Which One to Choose"
description: "Django, FastAPI or Flask: what each framework decides for you, the same use case behind three entrances, Django Ninja, the async trap, a decision record."
---

# Django vs FastAPI vs Flask: Which One to Choose

Anna looks back to when Smachno was preparing to take orders online. Anna has read three articles: one says FastAPI is the fastest, the second that Django is the most reliable, the third that Flask is the simplest. "Which is better?" she asks. "For what?" answers Maksym. "In a month Iryna will ask for a page to correct a price. Then a login for the staff. Then a new column in the database. Which of the three can already do that, and where will you be writing it yourself?"

Anna reread the headline about speed.

“The fastest response could cost an extra week before launch. Which speed did I promise Iryna?”

> Instead of serving a blank home page, try changing a price as a staff member.

“I’ll compare time to a working scenario with sign-in and permissions. Then measure response times under the same load.”

**In short.** A framework is a list of decisions someone has already made for you. Django has decided almost everything: the database, migrations, login, the admin. FastAPI has decided only what happens at the HTTP entry. Flask has decided even less. Choose by **which decisions you do not want to make yourself**, and keep your rules in ordinary functions, so that a wrong choice does not cost a rewrite.

The first and the last examples run on the standard library. Three blocks in the middle need Flask, FastAPI and Django Ninja; their output comes from a real run, and the versions are given.

## The naive attempt: "no framework needed"

To see what a framework does, let us try without one. Python has a standard for web applications, [WSGI](https://docs.python.org/3/library/wsgiref.html): a function receives the request as a dictionary and returns bytes.

```python
import io
import json

PRICES = {"latte": 75, "croissant": 80}


def place_order(dish, quantity):                # the use case: knows nothing about HTTP
    return {"dish": dish, "total": PRICES[dish] * quantity}


def app(environ, start_response):               # our "framework"
    if (environ["REQUEST_METHOD"], environ["PATH_INFO"]) != ("POST", "/orders"):
        start_response("404 Not Found", [])
        return [b"{}"]
    data = json.load(environ["wsgi.input"])
    answer = place_order(data["dish"], data["quantity"])
    start_response("201 Created", [("Content-Type", "application/json")])
    return [json.dumps(answer, ensure_ascii=False).encode()]


def call(path, data):
    status = []
    body = app({"REQUEST_METHOD": "POST", "PATH_INFO": path, "wsgi.input": io.StringIO(json.dumps(data))},
               lambda code, headers: status.append(code))
    return status[0], json.loads(b"".join(body))


print(call("/orders", {"dish": "latte", "quantity": 2}))
print(call("/menu", {}))
```

```text
('201 Created', {'dish': 'latte', 'total': 150})
('404 Not Found', {})
```

It works, and there is nothing extra. Now the site sends the quantity the way an ordinary form field gives it: as a string.

> 🤔 **Predict first:** the request has `"quantity": "2"`. Will it be an error, 150 or something else?

```python
status, answer = call("/orders", {"dish": "latte", "quantity": "2"})
print(status, len(answer["total"]), answer["total"][:20] + "…")
```

```text
201 Created 75 22222222222222222222…
```

The answer is "201 Created", and the total is a string of 75 twos: Python honestly repeated `"2"` seventy-five times. Checking the input is the first decision we did not make. Next in the queue: the database, migrations, user login, form protection, a page for Iryna, the API documentation. Each has to be either written or taken ready-made.

## Step 1. The same use case behind three entry points

The function `place_order` is the same in all three examples. We send two requests: with `"2"` and with `"two"`.

### Flask 3.1

```py
from flask import Flask, request


def place_order(dish, quantity):
    return {"dish": dish, "total": {"latte": 75}[dish] * quantity}


app = Flask(__name__)


@app.post("/orders")
def create():
    data = request.get_json()
    return place_order(data["dish"], data["quantity"]), 201


client = app.test_client()
for quantity in ("2", "two"):
    response = client.post("/orders", json={"dish": "latte", "quantity": quantity})
    print(response.status_code, str(response.json["total"])[:12])
```

```text
201 222222222222
201 twotwotwotwo
```

The route and the JSON parsing are ready, and Flask left the check to you, which is its deliberate position. The documentation says: "Flask will never have a database layer. It will not have a form library or anything else in that direction" ([Design Decisions](https://flask.palletsprojects.com/en/stable/design/)).

### FastAPI 0.168

```py
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel


def place_order(dish, quantity):
    return {"dish": dish, "total": {"latte": 75}[dish] * quantity}


class OrderIn(BaseModel):
    dish: str
    quantity: int


app = FastAPI()


@app.post("/orders", status_code=201)
def create(order: OrderIn):
    return place_order(order.dish, order.quantity)


client = TestClient(app)
print(client.post("/orders", json={"dish": "latte", "quantity": "2"}).json())
bad = client.post("/orders", json={"dish": "latte", "quantity": "two"})
print(bad.status_code, bad.json()["detail"][0]["msg"])
print(list(client.get("/openapi.json").json()["paths"]))
```

```text
{'dish': 'latte', 'total': 150}
422 Input should be a valid integer, unable to parse string as an integer
['/orders']
```

The type `int` became a check, a conversion and documentation at once. But the database, migrations, login and the admin are still yours.

### Django 6.1 + Django Ninja 1.8

```py
import django
from django.conf import settings

settings.configure(INSTALLED_APPS=[], ALLOWED_HOSTS=["*"])
django.setup()

from ninja import NinjaAPI, Schema, Status
from ninja.testing import TestClient


def place_order(dish, quantity):
    return {"dish": dish, "total": {"latte": 75}[dish] * quantity}


class OrderIn(Schema):
    dish: str
    quantity: int


class OrderOut(Schema):
    dish: str
    total: int


api = NinjaAPI()


@api.post("/orders", response={201: OrderOut})
def create(request, order: OrderIn):
    return Status(201, place_order(order.dish, order.quantity))


client = TestClient(api)
print(client.post("/orders", json={"dish": "latte", "quantity": "2"}).json())
bad = client.post("/orders", json={"dish": "latte", "quantity": "two"})
print(bad.status_code, bad.json()["detail"][0]["msg"])
```

```text
{'dish': 'latte', 'total': 150}
422 Input should be a valid integer, unable to parse string as an integer
```

The entry is almost the same as in FastAPI: the authors of [Django Ninja](https://django-ninja.dev/) write that they were inspired by it. The difference is what stands next to it: Django's models, migrations, user login and admin.

Compare the three blocks: only the entry has changed. The function `place_order` does not know who called it. This is the [service layer](service_layer.md), and it is what makes the choice of a framework reversible.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Page["a Django page"] --> Service["place_order()"]
    Api["API: Ninja / FastAPI"] --> Service
    Task["a background task"] --> Service
    Service --> Rules["rules and data"]

    class Page,Api,Task step
    class Service decision
    class Rules success
```

## Step 2. Who made the decision

✓ means "in the box", "you" means that you choose and maintain a library yourself.

| Decision | Django | Django + Ninja | FastAPI | Flask |
|---|---|---|---|---|
| routes | ✓ | ✓ | ✓ | ✓ |
| input checks | forms | schemas from types | schemas from types | you |
| API documentation | you | ✓ | ✓ | you |
| database and migrations | ✓ | ✓ | you: SQLAlchemy, Alembic | you |
| users, login, sessions | ✓ | ✓ | tools exist, you assemble | you |
| a page for Iryna (the admin) | ✓ | ✓ | you | you |
| HTML pages | ✓ | ✓ | you plug in templates | ✓ |
| background tasks | the definition is there, the worker is yours | the same | simple ones, in the same process | you |

About tasks the Django documentation says plainly: "It does not provide a worker mechanism to run Tasks" ([Tasks](https://docs.djangoproject.com/en/6.1/topics/tasks/)). It is a port whose adapter you choose.

The word "you" in the table is not a defect. If you already have a database with another schema, another login system and no pages, Django's ready-made decisions will get in the way. The only bad thing is not noticing that the decision is now yours.

Django Ninja has a "you" of its own: permissions. "Authentication identifies who's calling; what they're allowed to do is up to you" ([documentation](https://django-ninja.dev/guide/authentication/)). The older option for an API on Django is Django REST Framework; in the [2026 survey](https://lp.jetbrains.com/django-developer-survey-2026/) 73% of Django developers named it and 17% named Ninja, so in someone else's project you are more likely to meet DRF.

## Step 3. "Async, therefore fast"

The argument for speed usually sounds like this: the framework is asynchronous, so it will serve more people. Let us check on three requests, each of which waits 0.2 seconds for someone else's service.

> 🤔 **Predict first:** the first function is declared `async def` but calls an ordinary waiting library inside. How long will three requests take together: 0.2 or 0.6 seconds?

```python
import asyncio
import time


async def blocking():
    time.sleep(0.2)                             # an ordinary library: holds the whole process


async def waiting():
    await asyncio.sleep(0.2)                    # a library with await: lets others go


async def in_thread():
    await asyncio.to_thread(time.sleep, 0.2)    # an ordinary library in a separate thread


async def three(handler):
    start = time.perf_counter()
    await asyncio.gather(handler(), handler(), handler())
    return round(time.perf_counter() - start, 1)


for handler in (blocking, waiting, in_thread):
    print(f"{handler.__name__:<10}", asyncio.run(three(handler)))
```

```text
blocking   0.6
waiting    0.2
in_thread  0.2
```

The word `async` by itself sped nothing up: a blocking call inside stopped everyone. That is why the FastAPI documentation advises: "If you just don't know, use normal `def`" ([async](https://fastapi.tiangolo.com/async/)); FastAPI runs an ordinary function in a separate thread, as in the third line.

Async is really needed when the application **waits for others** a lot: many requests to other services, a streamed answer from a [language model](llm_port.md), live notifications. For "read an order from the database and show it" the speed is decided by the [queries to the database](cqrs_and_events.md), not by the framework. Other people's speed tables measure an empty application; measure your own.

## How to choose

| Your situation | Start with | Why |
|---|---|---|
| a site with users, pages and data someone edits | Django | login, admin and migrations are there at once |
| the same, plus an API for an app or a separate frontend | Django + Ninja | an API from types next to ready-made Django |
| only an API, the database already exists or there is none | FastAPI | types, documentation, async; imposes nothing extra |
| a gateway to a model or many external services | FastAPI | long waits and streamed answers |
| a small service or page where you choose every part yourself | Flask | the minimum is decided for you |

This is a guideline from reasoning, not the result of measurements. And one more thing that is not in the table: if the team already knows one of the three well, that is a weighty argument for it.

### Django and FastAPI together

It is possible, but these are two applications to deploy, update and keep in agreement about users. First ask whether Django with Ninja is enough. Fowler noticed that successful microservice stories almost always started with a monolith that got too big ([MonolithFirst](https://martinfowler.com/bliki/MonolithFirst.html)).

## How many patterns to put on top of Django

This book shows the [repository](repository.md) and the [Unit of Work](unit_of_work.md), and Django already has an ORM that does part of their job. The authors of Architecture Patterns with Python say honestly that these patterns on top of Django "are going to be quite a lot of work", and advise a simpler step: put the logic in a separate `logic.py` in every app ([appendix D](https://www.cosmicpython.com/book/appendix_django.html)).

So in Django start with service functions, and add a repository where there are many rules and the [class no longer looks like a table](classes_and_tables.md). FastAPI has no ORM of its own, so you will have to draw the layers yourself from the start.

## Write the decision down

```markdown
# Decision 5: Django 6.1 with Django Ninja
- **We do not want to write ourselves:** login, the admin, migrations
- **We keep for ourselves:** permissions, the rules of orders (services.py)
- **Rejected:** FastAPI: we would have to assemble the admin and login; Flask: the same plus input checks
- **We will revisit if:** most requests wait for other services rather than for our database
```

It is the same kind of ADR as in the [chapter on the database](choose_database.md); the format was proposed by Michael Nygard ([article](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)).

## Check your understanding

<details markdown="1">
<summary>Why did Flask answer "201" to <code>"quantity": "two"</code> while FastAPI and Ninja refused?</summary>

In FastAPI and Ninja the schema says that `quantity` is an integer, and the request is checked before the function is called. Flask passes the data as is. It is not a bug of Flask but a decision it left to you.

</details>

<details markdown="1">
<summary>The schema checked that the quantity is a number. Will an order for −3 croissants pass?</summary>

Yes, in our examples it will: `int` says nothing about the sign. The entry checks the format, and the rule "the quantity is positive" must live in a [class or a service](class_design.md), because an order may arrive bypassing this entry.

</details>

<details markdown="1">
<summary>What changes in <code>place_order</code> if you move from Flask to Django Ninja?</summary>

Nothing. The entry function changes, and so does where the data comes from. If `place_order` took a `request`, it would have to be rewritten too.

</details>

**Change one requirement.** Iryna says there will be no pages: only an API for a mobile app, and the users already exist in another system. Which rows of the table of decisions no longer matter, and would your choice change?

**What comes next.** The table of decisions had a line "HTML pages". The [chapter on the frontend](choose_frontend.md) looks at when the templates from that line are no longer enough.

<!-- links -->

## Related pages and links

- **In this book:** [Service Layer](service_layer.md) · [Composition Root](composition_root.md) · [How to choose a frontend](choose_frontend.md) · [Which database to choose](choose_database.md) · [Classes and tables](classes_and_tables.md)
- **Other books:** [the Django book](https://nikoriak.dev/notes_chat_app/) · [the FastAPI book](https://nikoriak.dev/news_hub/)
- **Documentation:** [Django](https://docs.djangoproject.com/en/6.1/) · [Django Ninja](https://django-ninja.dev/) · [FastAPI](https://fastapi.tiangolo.com/) · [Flask](https://flask.palletsprojects.com/en/stable/) · [async in Django](https://docs.djangoproject.com/en/6.1/topics/async/) · [streamed answers in FastAPI](https://fastapi.tiangolo.com/tutorial/server-sent-events/)
- **Read more:** [MonolithFirst (Fowler)](https://martinfowler.com/bliki/MonolithFirst.html) · [Django Styleguide (HackSoft)](https://github.com/HackSoftware/Django-Styleguide) · [Cosmic Python: the Django appendix](https://www.cosmicpython.com/book/appendix_django.html)
