---
title: "Distributed System Patterns: Circuit Breaker, Saga, Retry"
description: "Patterns of distributed systems and APIs: Circuit Breaker, Saga, Retry, Outbox, an idempotency key, API Gateway, pagination. Python examples."
---

# Distributed System Patterns: Circuit Breaker, Saga, Retry

Anna replays a payment from an old exercise in a test environment. Olena pays for her borscht. The bank took the money, but the answer got lost in the network. The program thinks there was no payment and politely tries again.

Anna paused the replay just before the second attempt.

“Retry and I might charge twice. Stop and someone might miss lunch. What does silence actually prove?”

> Draw a disconnect before the bank receives the request and another after the debit. What does the app see?

“The same timeout. I’ll keep the payment identifier and check its status with the bank. Silence alone can’t justify a new payment.”

**In short.** These patterns live between programs, where the network can lose a request or a response. Retry repeats after a short failure, Circuit Breaker stops bothering a dead service, an idempotency key does not let you charge money twice, Saga cancels the steps already done. While there is one application, you do not need most of them.

```python
class Bank:
    def __init__(self):
        self.charges = []

    def pay(self, amount):
        self.charges.append(amount)
        if len(self.charges) == 1:
            raise TimeoutError("the answer got lost")
        return "paid"


bank = Bank()
for attempt in (1, 2):
    try:
        print(bank.pay(155))
        break
    except TimeoutError as error:
        print("TimeoutError:", error)
print("charged:", sum(bank.charges))
```

```text
TimeoutError: the answer got lost
paid
charged: 310
```

> 🤔 **Predict first:** inside one program a function either worked or did not. What third answer appears between two servers?

"I do not know." The money was charged twice, and nobody is to blame: trying again was reasonable. One thing is missing: the bank cannot tell that it is the same payment. Let us give it a name.

```python
class CarefulBank:
    def __init__(self):
        self.done = {}

    def pay(self, key, amount):
        # we have seen this request
        if key in self.done:
            return "already paid"
        self.done[key] = amount
        raise TimeoutError("the answer got lost")


bank = CarefulBank()
for attempt in (1, 2):
    try:
        print(bank.pay("order-17", 155))
    except TimeoutError as error:
        print("TimeoutError:", error)
print("charged:", sum(bank.done.values()))
```

```text
TimeoutError: the answer got lost
already paid
charged: 155
```

This is an **idempotency key**, one of the patterns that live between programs and not between classes.

## A map of the patterns between services

When "Smachno + Taxi" grows from one application into several services, patterns of another scale will appear. Here is only a map, so that you recognize the names; for details see the books in the section "Sources".

| Pattern | Problem | Idea |
|---|---|---|
| **API Gateway** | the client would have to know the addresses of ten services | one entrance: routing, authentication, rate limiting |
| **Backend for Frontend (BFF)** | the mobile app and the admin panel need different data | a separate thin backend for each type of client |
| **Strangler Fig** | an old monolith cannot be rewritten at once | new features go into a new service; requests are switched over step by step, and the old system "withers" |
| **Message queue** (Celery + Redis, RabbitMQ, Kafka) | heavy work blocks the HTTP response; services must live independently | a producer puts in a message, consumers process it at their own pace ([Introduction to concurrency](https://nikoriak.dev/python-fundamentals/en/07_concurrency/01_concurrency_intro/)); [an example with a worker](monolith_workers.md) |
| **Transactional Outbox** | the data was written to the database, but the event did not reach the queue | the event is written to an `outbox` table in the same transaction, and a separate process sends it |
| **Saga** | a transaction covers several services | a sequence of local transactions with compensating actions if something fails |
| **Circuit Breaker** | a partner service is down, but we keep sending requests and waiting for timeouts | after N errors we "open the circuit" and stop the calls for a while, and answer at once |
| **Retry + Backoff** | the network sometimes fails | repeat with a growing pause (Decorator from section [“Decorator Pattern in Python: Example and @decorator”](../structural/decorator.md)) |
| **Idempotency Key** | the client repeated a payment because of a timeout | a key for the request: a repeated request with the same key is not executed a second time |
| **Pagination** (offset / cursor) | 100,000 orders in one response | `?limit=20&cursor=...`: in portions; a cursor is more stable than an offset |
| **API versioning** | we changed the response and broke old clients | `/api/v1/…`, `/api/v2/…` or a version header |

## When a partner does not answer at all

The Circuit Breaker row says "wait for timeouts". Let us count how long. Each request to the dead service hangs for 30 seconds, and there are a hundred customers:

```python
TIMEOUT = 30


def waiting(customers, limit=None):
    seconds = failures = 0
    for _ in range(customers):
        # the breaker is open
        if limit and failures >= limit:
            continue
        seconds += TIMEOUT
        failures += 1
    return seconds


print("without a breaker:", waiting(100) // 60, "min")
print("a breaker after 3 errors:", waiting(100, limit=3), "s")
```

```text
without a breaker: 50 min
a breaker after 3 errors: 90 s
```

The rest of the customers see an honest "try again later" at once. A real breaker also tries one request from time to time, to find out whether the partner is back.

## User interface patterns (an overview)

> 🤔 **Predict first:** the dispatcher looks at the screen for two seconds between calls. A customer spends five minutes placing an order. Can the same screen suit both?

There are patterns in the UI too: repeated solutions for screens.

| Pattern | When | In "Smachno + Taxi" |
|---|---|---|
| **Dashboard** | many figures that you need to take in at a glance | the dispatcher's panel: active orders, free drivers, average time |
| **Wizard** (step by step) | a long form with dependent steps | checkout: restaurant → dishes → address → payment (Builder on the backend) |
| **Tabs** | several independent sections of one object | a driver's card: profile / trips / payouts |
| **Grid / table** with filters | viewing and searching a large number of records | a list of orders with sorting and pagination (a CQRS read) |
| **Master–Detail** | a list next to the details of the selected element | orders on the left, the route on the right |
| **MVC / MVT / MVVM** | separate the data, the display logic and the handling of actions | Django is MVT: model, view, template |

On the backend, the same code patterns stand behind each UI pattern: Builder and State behind a Wizard; CQRS reads behind a Dashboard; pagination and Specification/Interpreter for the filters behind a Grid.

## Check your understanding

<details markdown="1">
<summary>There is one application and one database. Which rows of the first table do you need already?</summary>

A retry with a pause, an idempotency key and pagination. A monolith also has partner services and long lists. The Gateway, BFF and Saga wait until there are several services.

</details>

<details markdown="1">
<summary>Why can't you just repeat the request until it works?</summary>

If the service is overloaded, the repeats will finish it off. That is why the pause grows, the number of attempts is limited, and the breaker stops everybody.

</details>

<details markdown="1">
<summary>Who should make up the idempotency key: the client or the server?</summary>

The client, and before the first attempt. If the server creates the key, the second request comes without it and looks new.

</details>

**Change one requirement.** The restaurant did not accept an order that has already been paid for. The money is in one service, the order in another. Which row of the table describes the refund? There is an example in the chapter ["All together"](all_together.md).

**What comes next.** Whether to split an application into services at all is decided by need, not by patterns: [a monolith with workers](monolith_workers.md).

<!-- links -->

## Related pages and links

- **In this book:** [Architecture Patterns in Python: Repository, DDD, CQRS and More](index.md) · [Proxy Pattern in Python: Cache and Access Control Example](../structural/proxy.md)
- **News Hub (FastAPI):** [Rate limit: алгоритми й місце в системі](https://nikoriak.dev/news_hub/06_middleware_cache_jobs/rate_limiting/) (in Ukrainian) · [Мікросервіси: коли варто](https://nikoriak.dev/news_hub/10_docker_and_ci/microservices/) (in Ukrainian)
