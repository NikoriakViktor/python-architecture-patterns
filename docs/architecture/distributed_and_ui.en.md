---
title: "Patterns of distributed systems, APIs and user interfaces"
description: "A map of patterns for distributed systems, APIs and user interfaces: Retry, Circuit Breaker, Outbox and others, and when you need them."
---

# Patterns of distributed systems, APIs and user interfaces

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
| **Retry + Backoff** | the network sometimes fails | repeat with a growing pause (Decorator from section [“Decorator pattern in Python”](../structural/decorator.md)) |
| **Idempotency Key** | the client repeated a payment because of a timeout | a key for the request: a repeated request with the same key is not executed a second time |
| **Pagination** (offset / cursor) | 100,000 orders in one response | `?limit=20&cursor=...`: in portions; a cursor is more stable than an offset |
| **API versioning** | we changed the response and broke old clients | `/api/v1/…`, `/api/v2/…` or a version header |

## User interface patterns (an overview)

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

<!-- links -->

## Related pages and links

- **In this book:** [Architecture patterns in Python](index.md) · [Proxy pattern in Python](../structural/proxy.md)
- **News Hub (FastAPI):** [Rate limit: алгоритми й місце в системі](https://nikoriak.dev/news_hub/06_middleware_cache_jobs/rate_limiting/) (in Ukrainian) · [Мікросервіси: коли варто](https://nikoriak.dev/news_hub/10_docker_and_ci/microservices/) (in Ukrainian)
