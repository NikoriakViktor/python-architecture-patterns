---
title: "CQRS, domain events and a message bus in Python"
description: "CQRS and domain events in Python: commands separate from queries, event handlers and a message bus."
---

# CQRS, domain events and a message bus in Python

**CQS** (Bertrand Meyer): a method either **changes** state (a command) or **returns** data (a query), but not both. **CQRS** (Command-Query Responsibility Segregation, Greg Young) applies this idea to the architecture: the write path goes through aggregates, the UoW and the rules; the read path is direct and fast (raw SQL, a ready projection, a cache) and does not load the heavy objects of the model.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    UI["client"] -- "command<br>PlaceOrder" --> W["service → aggregate<br>→ UoW.commit"]
    W --> DB[("storage")]
    DB --> V["read projection<br>orders_view"]
    UI -- "query<br>my orders" --> V

    class UI step
    class W warning
    class DB decision
    class V success
```

## Domain events and the message bus

A **Domain Event** is an immutable object that records a **fact** that has already happened: `OrderPaid`, `DriverAssigned`. The aggregate only **writes** the event to its own list; it does not know who will react to it.

A **Message Bus** is a dispatcher: it receives a command or an event and calls the registered **handlers**, functions that work through the UoW. This is Observer (section [“Observer pattern in Python: events and subscribers”](../behavioral/observer.md)) raised to the level of architecture: the processes "payment" and "notification" do not know about each other.

```mermaid
sequenceDiagram
    participant API as FastAPI route
    participant B as MessageBus
    participant H1 as pay_order
    participant U as UnitOfWork
    participant O as Order
    participant H2 as notify_customer
    API->>B: handle(PayOrder("A-1"))
    B->>H1: pay_order(cmd, uow)
    H1->>U: with uow
    H1->>O: order.pay()
    O->>O: events.append(OrderPaid)
    H1->>U: commit()
    B->>U: collect new events
    B->>H2: notify_customer(OrderPaid, uow)
```

<!-- links -->

## Related pages and links

- **In this book:** [Observer pattern in Python: events and subscribers](../behavioral/observer.md) · [Command pattern in Python: undo and history](../behavioral/command.md) · [Architecture patterns together: a complete Python example](all_together.md)
- **Notes Chat App (Django):** [Django Selectors — the data reading layer](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_selectors_full/) · [Django Tasks — Celery and Asynchronous Tasks](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_tasks_full/)
- **Read more:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
