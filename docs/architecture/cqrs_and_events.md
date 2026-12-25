---
title: "CQRS, події предметної області і Message Bus"
description: "CQRS і події предметної області на Python: команди окремо від запитів, обробники подій і шина повідомлень."
---

# CQRS, події предметної області і Message Bus

**CQS** (Бертран Меєр): метод або **змінює** стан (команда), або **повертає** дані (запит) — але не обидва. **CQRS** (Command-Query Responsibility Segregation, Грег Янг) переносить цю ідею на архітектуру: шлях запису йде через агрегати, UoW і правила; шлях читання — прямий і швидкий (сирий SQL, готова проєкція, кеш), без завантаження важких об'єктів моделі.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    UI["клієнт"] -- "команда<br>PlaceOrder" --> W["сервіс → агрегат<br>→ UoW.commit"]
    W --> DB[("сховище")]
    DB --> V["проєкція для читання<br>orders_view"]
    UI -- "запит<br>мої замовлення" --> V

    class UI step
    class W warning
    class DB decision
    class V success
```

## Події предметної області і шина повідомлень

**Domain Event** — незмінний об'єкт, що фіксує **факт**, який уже стався: `OrderPaid`, `DriverAssigned`. Агрегат лише **записує** подію у свій список; він не знає, хто на неї реагуватиме.

**Message Bus** — диспетчер: отримує команду чи подію і викликає зареєстровані **обробники** (handlers) — функції, що працюють через UoW. Це Observer (розділ [«Спостерігач (Observer) на Python: події й підписки»](../behavioral/observer.md)), піднятий до рівня архітектури: процеси «оплата» і «сповіщення» не знають один про одного.

```mermaid
sequenceDiagram
    participant API as FastAPI-маршрут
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
    B->>U: зібрати нові події
    B->>H2: notify_customer(OrderPaid, uow)
```

<!-- links -->

## Далі за темою

- **У цій книзі:** [Спостерігач (Observer) на Python: події й підписки](../behavioral/observer.md) · [Команда (Command) на Python: undo і журнал дій](../behavioral/command.md) · [Архітектурні патерни разом: повний приклад на Python](all_together.md)
- **Notes Chat App (Django):** [Django Selectors — Шар читання даних](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_selectors_full/) · [Django Tasks — Celery та Асинхронні Задачі](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_tasks_full/)
- **Додатково:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
