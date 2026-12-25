---
title: "Architecture patterns together: a complete Python example"
description: "Service, Unit of Work, repository, events and CQRS in one Python example that you can run."
---

# Architecture patterns together: a complete Python example

This is a minimal but complete version. It has no database, so that you can run it. In a real project only the adapters change: `FakeRepository` → SQLAlchemy, `FakeUnitOfWork` → a session with a transaction, `print` → Telegram.

```python
from dataclasses import dataclass, field


# ── domain: aggregate and events ─────────────────────────────────────────
@dataclass(frozen=True)
class OrderPaid:                              # event: a fact, in the past tense
    ref: str
    customer: str
    total: int


@dataclass(frozen=True)
class PayOrder:                               # command: an intention, in the imperative
    ref: str


@dataclass(eq=False)                          # entity: identity by object, not by fields
class Order:
    ref: str
    customer: str
    total: int
    status: str = "new"
    events: list = field(default_factory=list)

    def pay(self):
        if self.status != "new":
            raise ValueError(f"{self.ref}: already {self.status}")
        self.status = "paid"
        self.events.append(OrderPaid(self.ref, self.customer, self.total))


# ── adapters: repository and UoW (in-memory fakes) ───────────────────
class FakeRepository:
    def __init__(self, orders):
        self._orders = {o.ref: o for o in orders}
        self.seen = set()

    def get(self, ref):
        order = self._orders[ref]
        self.seen.add(order)                  # remember it to collect its events later
        return order


class FakeUnitOfWork:
    def __init__(self, orders):
        self.orders = FakeRepository(orders)
        self.committed = False

    def __enter__(self):
        self.committed = False                # every with starts from zero
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type or not self.committed:
            self.rollback()

    def commit(self):
        self.committed = True

    def rollback(self):
        print("   ↩ rollback")

    def collect_events(self):
        for order in self.orders.seen:
            while order.events:
                yield order.events.pop(0)


# ── service layer: handlers ────────────────────────────────────────
def pay_order(cmd, uow):
    with uow:
        order = uow.orders.get(cmd.ref)
        order.pay()
        uow.commit()


def notify_customer(event, uow):
    print(f"   [telegram] {event.customer}, payment of {event.total} UAH received")


def add_to_revenue(event, uow):
    REVENUE[event.customer] = REVENUE.get(event.customer, 0) + event.total


REVENUE = {}                                  # CQRS: a simple read model

HANDLERS = {PayOrder: [pay_order],
            OrderPaid: [notify_customer, add_to_revenue]}


# ── message bus ─────────────────────────────────────────────────────
def handle(message, uow):
    queue = [message]
    while queue:
        message = queue.pop(0)
        for handler in HANDLERS[type(message)]:
            handler(message, uow)
            queue.extend(uow.collect_events())


# ── entrypoint: what a FastAPI route would do ─────────────────────
uow = FakeUnitOfWork([Order("A-1", "Olena", 155), Order("A-2", "Taras", 320)])
for ref in ("A-1", "A-2", "A-1"):
    print(f"POST /orders/{ref}/pay")
    try:
        handle(PayOrder(ref), uow)
    except ValueError as error:
        print("   409:", error)

print("query (a read without aggregates):", REVENUE)
```

```text
POST /orders/A-1/pay
   [telegram] Olena, payment of 155 UAH received
POST /orders/A-2/pay
   [telegram] Taras, payment of 320 UAH received
POST /orders/A-1/pay
   ↩ rollback
   409: A-1: already paid
query (a read without aggregates): {'Olena': 155, 'Taras': 320}
```

Which pattern each part comes from:

| Lines | Pattern |
|---|---|
| `OrderPaid`, `PayOrder`: `frozen` dataclasses | Domain Event, Command (Value Objects) |
| `Order.pay()` checks the status and records an event | Aggregate + Domain Event |
| `FakeRepository.get` | Repository |
| `with uow: … uow.commit()`; `__exit__` → `rollback` | Unit of Work (a context manager) |
| `pay_order`, `notify_customer` | Service Layer / Handlers |
| `HANDLERS` + `handle` | Message Bus (Observer + Command) |
| `REVENUE` is updated by an event and read directly | CQRS: a separate read model |

The second payment for `A-1` failed in the aggregate. The UoW did a `rollback`, and the event handlers were not called, because no event was created.

<!-- links -->

## Related pages and links

- **In this book:** [Repository pattern in Python: the database behind a port](repository.md) · [Unit of Work in Python: all or nothing](unit_of_work.md) · [Service Layer in Python: one use case for every entrance](service_layer.md) · [Domain events in Python: a message bus and an outbox](domain_events.md) · [CQRS in Python: writing apart from reading](cqrs_and_events.md) · [Composition Root and bootstrap.py in Python](composition_root.md)
- **Notes Chat App (Django):** [Services and Selectors](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/services_selectors/)
- **Python documentation:** [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Read more:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
