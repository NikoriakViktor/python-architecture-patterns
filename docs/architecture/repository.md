---
title: "Repository, Unit of Work і Service Layer на Python"
description: "Патерни Repository, Unit of Work і Service Layer на Python: як сховати базу даних за портом і тримати сценарій в одному місці."
---

# Repository, Unit of Work і Service Layer на Python

| Картка | |
|---|---|
| **Намір** | Ілюзія колекції об'єктів у пам'яті: `add()` і `get()`, а *як* вони зберігаються — сховано |
| **Задача** | Сценарії не мають знати про SQL, ORM чи файли; у тестах — швидкий фейк замість бази |
| **Інтерфейс** | мінімальний: `add(order)`, `get(ref)`, іноді `list()` |
| **Шар** | порт — у сценаріях, реалізації — в адаптерах |
| **Пітонічно** | `Protocol` + словник як фейк; у Django роль репозиторію частково грає менеджер `Order.objects` |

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

## Одиниця роботи (Unit of Work)

| Картка | |
|---|---|
| **Намір** | Об'єднати всі зміни одного сценарію в **атомарну операцію**: або все збережено (`commit`), або нічого (`rollback`) |
| **Задача** | Оплата замовлення змінює і замовлення, і баланс водія. Якщо друге впало — перше не має залишитися наполовину збереженим |
| **Учасники** | UoW (дає доступ до репозиторіїв; `commit()`, `rollback()`); сценарій (працює в межах `with uow:`) |
| **Пітонічно** | **контекстний менеджер** ([Контекстні менеджери](https://nikoriak.dev/python-fundamentals/04_program/07_context_managers/)): `__exit__` робить `rollback`, якщо не було `commit` чи стався виняток |
| **Шар** | порт — у сценаріях, реалізація (сесія SQLAlchemy, `transaction.atomic` у Django) — в адаптерах |

## Сервісний шар (Service Layer)

**Сценарій використання** (use case) як функція або клас: отримати агрегат через UoW/репозиторій → перевірити → викликати метод моделі → `commit`. HTTP-маршрут лише перекладає запит у виклик сервісу і результат — у відповідь. Те саме, що коло 2 в розділі [«Чиста архітектура на Python: шари, порти, адаптери»](../foundations/clean_architecture.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [DDD на Python: сутність, об'єкт-значення, агрегат](ddd_building_blocks.md) · [Архітектурні патерни разом: повний приклад на Python](all_together.md)
- **Notes Chat App (Django):** [Services and Selectors](https://nikoriak.dev/notes_chat_app/06_application_architecture/services_selectors/)
- **News Hub (FastAPI):** [Патерн Repository](https://nikoriak.dev/news_hub/05_databases/repository_pattern/) · [Сесія на запит і COMMIT до відповіді](https://nikoriak.dev/news_hub/tutorials/03_sqlalchemy_alembic/session_per_request/)
- **Документація Python:** [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Додатково:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
