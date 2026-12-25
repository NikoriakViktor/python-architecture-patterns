---
title: "Архітектурні патерни разом: повний приклад на Python"
description: "Сервіс, Unit of Work, репозиторій, події та CQRS в одному прикладі на Python, який можна запустити."
---

# Архітектурні патерни разом: повний приклад на Python

Мінімальна, але повна версія — без бази даних, щоб її можна було запустити. У справжньому проєкті змінюються лише адаптери: `FakeRepository` → SQLAlchemy, `FakeUnitOfWork` → сесія з транзакцією, `print` → Telegram.

```python
from dataclasses import dataclass, field


# ── domain: агрегат і події ─────────────────────────────────────────
@dataclass(frozen=True)
class OrderPaid:                              # подія — факт у минулому часі
    ref: str
    customer: str
    total: int


@dataclass(frozen=True)
class PayOrder:                               # команда — намір у наказовому способі
    ref: str


@dataclass(eq=False)                          # сутність: тотожність за об'єктом, не за полями
class Order:
    ref: str
    customer: str
    total: int
    status: str = "new"
    events: list = field(default_factory=list)

    def pay(self):
        if self.status != "new":
            raise ValueError(f"{self.ref}: вже {self.status}")
        self.status = "paid"
        self.events.append(OrderPaid(self.ref, self.customer, self.total))


# ── adapters: репозиторій і UoW (фейки в пам'яті) ───────────────────
class FakeRepository:
    def __init__(self, orders):
        self._orders = {o.ref: o for o in orders}
        self.seen = set()

    def get(self, ref):
        order = self._orders[ref]
        self.seen.add(order)                  # запам'ятати, щоб зібрати події
        return order


class FakeUnitOfWork:
    def __init__(self, orders):
        self.orders = FakeRepository(orders)
        self.committed = False

    def __enter__(self):
        self.committed = False                # кожен with починає з нуля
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


# ── service layer: обробники ────────────────────────────────────────
def pay_order(cmd, uow):
    with uow:
        order = uow.orders.get(cmd.ref)
        order.pay()
        uow.commit()


def notify_customer(event, uow):
    print(f"   [telegram] {event.customer}, оплату {event.total} грн отримано")


def add_to_revenue(event, uow):
    REVENUE[event.customer] = REVENUE.get(event.customer, 0) + event.total


REVENUE = {}                                  # CQRS: проста модель для читання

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


# ── entrypoint: те, що робив би маршрут FastAPI ─────────────────────
uow = FakeUnitOfWork([Order("A-1", "Олена", 155), Order("A-2", "Тарас", 320)])
for ref in ("A-1", "A-2", "A-1"):
    print(f"POST /orders/{ref}/pay")
    try:
        handle(PayOrder(ref), uow)
    except ValueError as error:
        print("   409:", error)

print("запит (читання без агрегатів):", REVENUE)
```

```text
POST /orders/A-1/pay
   [telegram] Олена, оплату 155 грн отримано
POST /orders/A-2/pay
   [telegram] Тарас, оплату 320 грн отримано
POST /orders/A-1/pay
   ↩ rollback
   409: A-1: вже paid
запит (читання без агрегатів): {'Олена': 155, 'Тарас': 320}
```

Що тут від якого патерну:

| Рядки | Патерн |
|---|---|
| `OrderPaid`, `PayOrder` — `frozen` dataclass | Domain Event, Command (Value Objects) |
| `Order.pay()` перевіряє статус і записує подію | Aggregate + Domain Event |
| `FakeRepository.get` | Repository |
| `with uow: … uow.commit()`; `__exit__` → `rollback` | Unit of Work (контекстний менеджер) |
| `pay_order`, `notify_customer` | Service Layer / Handlers |
| `HANDLERS` + `handle` | Message Bus (Observer + Command) |
| `REVENUE` оновлюється подією, читається напряму | CQRS: окрема модель читання |

Повторна оплата `A-1` впала в агрегаті — UoW зробив `rollback`, а обробники подій не викликались, бо подія не народилась.

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Repository на Python: база даних за портом](repository.md) · [Unit of Work на Python: усе або нічого](unit_of_work.md) · [Service Layer на Python: один сценарій для всіх входів](service_layer.md) · [Події предметної області на Python: шина й outbox](domain_events.md) · [CQRS на Python: запис окремо від читання](cqrs_and_events.md) · [Composition Root і bootstrap.py на Python](composition_root.md)
- **Notes Chat App (Django):** [Services and Selectors](https://nikoriak.dev/notes_chat_app/06_application_architecture/services_selectors/)
- **Документація Python:** [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Додатково:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
