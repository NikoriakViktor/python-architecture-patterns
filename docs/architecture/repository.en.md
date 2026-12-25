---
title: "Repository, Unit of Work and Service Layer in Python"
description: "The Repository, Unit of Work and Service Layer patterns in Python: hide the database behind a port and keep a use case in one place."
---

# Repository, Unit of Work and Service Layer in Python

| Card | |
|---|---|
| **Intent** | The illusion of a collection of objects in memory: `add()` and `get()`, while *how* they are stored is hidden |
| **Problem** | Use cases should not know about SQL, an ORM or files; tests need a fast fake instead of a database |
| **Interface** | minimal: `add(order)`, `get(ref)`, sometimes `list()` |
| **Layer** | the port is in the use cases, the implementations are in the adapters |
| **Pythonic form** | a `Protocol` + a dictionary as a fake; in Django the manager `Order.objects` partly plays the role of a repository |

```mermaid
classDiagram
    direction LR
    class OrderRepository {
        <<interface>>
        +add(order)
        +get(ref) Order
    }
    class SqlOrderRepository {
        -session
        +add(order)
        +get(ref) Order
    }
    class FakeOrderRepository {
        -dict _orders
        +add(order)
        +get(ref) Order
    }
    OrderRepository <|.. SqlOrderRepository
    OrderRepository <|.. FakeOrderRepository
    PlaceOrder --> OrderRepository
```

## Unit of Work

| Card | |
|---|---|
| **Intent** | Join all the changes of one use case into an **atomic operation**: either everything is saved (`commit`) or nothing is (`rollback`) |
| **Problem** | Paying for an order changes both the order and the driver's balance. If the second change fails, the first one must not stay half saved |
| **Participants** | the UoW (gives access to the repositories; `commit()`, `rollback()`); the use case (works inside `with uow:`) |
| **Pythonic form** | a **context manager** ([Context managers](https://nikoriak.dev/python-fundamentals/en/04_program/07_context_managers/)): `__exit__` does a `rollback` if there was no `commit` or if an exception happened |
| **Layer** | the port is in the use cases, the implementation (a SQLAlchemy session, `transaction.atomic` in Django) is in the adapters |

## Service Layer

A **use case** as a function or a class: get the aggregate through the UoW or repository → check → call a method of the model → `commit`. The HTTP route only translates the request into a service call, and the result into a response. This is the same thing as circle 2 in section [“Clean architecture in Python: layers, ports and adapters”](../foundations/clean_architecture.md).

<!-- links -->

## Related pages and links

- **In this book:** [DDD in Python: entity, value object and aggregate](ddd_building_blocks.md) · [Architecture patterns together: a complete Python example](all_together.md)
- **Notes Chat App (Django):** [Services and Selectors](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/services_selectors/)
- **News Hub (FastAPI):** [Патерн Repository](https://nikoriak.dev/news_hub/05_databases/repository_pattern/) (in Ukrainian) · [Сесія на запит і COMMIT до відповіді](https://nikoriak.dev/news_hub/tutorials/03_sqlalchemy_alembic/session_per_request/) (in Ukrainian)
- **Python documentation:** [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Read more:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
