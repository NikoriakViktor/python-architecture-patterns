---
title: "Приклад архітектури на Python: усі патерни в одній програмі"
description: "Агрегат, Repository, Unit of Work, сервіс, події з outbox, CQRS і bootstrap в одному прикладі на Python і SQLite, який можна запустити."
---

# Приклад архітектури на Python: усі патерни в одній програмі

Анна поєднала три випадки зі старого зошита в один тест. Уявімо, що в п’ятницю впало все одразу: клієнт двічі натиснув «Оплатити», Telegram не відповідав, а сервер перезапустився посеред вечора. Анна переписала оплату за розділами цієї частини. «Сьогодні знову п'ятниця», каже Максим. «Перш ніж запускати, скажи, що станеться в кожному з трьох випадків.»

Анна затулила останній рядок журналу.

— Відкотити все через Telegram? Клієнт уже заплатив. Лишити як є? Після перезапуску хто згадає про повідомлення?

> Намалюй дві колонки. Що знайдеш на диску після збою, а що було тільки в пам’яті?

— Збережу факт оплати й завдання на сповіщення разом. При повторі впізнаю оплату за її ключем. Окремо перевірю збій після відправлення, але до позначки про успіх.

**Коротко.** Це одна програма, у якій працюють агрегат, Repository, Unit of Work, сервісний шар, події з outbox, CQRS і Composition Root. Їй досить стандартної бібліотеки Python, тож приклад можна запустити як є. Дивись на нього як на карту: бери з неї лише те, чого справді бракує твоєму застосунку.

Нижче одна програма з чотирьох частин. Вона працює на SQLite з бібліотеки Python, тож її можна запустити як є. Кожна частина повторює розділ, де її пояснено докладно.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Boot["bootstrap()"] -.->|"збирає"| Route
    Route["post_pay<br>вхід"] --> Service["pay_order<br>сценарій"]
    Service --> Order["Order.pay()<br>правило + подія"]
    Service --> UoW["SqlUnitOfWork.commit()"]
    UoW -->|"одна транзакція"| DB[("orders + outbox")]
    DB --> Relay["relay"]
    Relay --> Notify["notify_customer"]
    Relay --> Revenue["add_to_revenue"]
    Revenue --> View[("revenue")]
    View --> Query["сторінка виручки"]

    class Route,Relay,Notify,Revenue,Query step
    class Service,Boot warning
    class Order,UoW decision
    class DB,View success
```

## 1. Предметна область: правило й факт

```python
import json
import sqlite3
from dataclasses import asdict, dataclass, field
from functools import partial


@dataclass(frozen=True)
class OrderPaid:                              # подія: факт у минулому часі
    ref: str
    customer: str
    total: int


@dataclass(frozen=True)
class PayOrder:                               # команда: намір у наказовому способі
    ref: str


class OrderError(Exception):
    pass


class OrderNotFound(OrderError):
    pass


class AlreadyPaid(OrderError):
    pass


@dataclass(eq=False)                          # сутність: тотожність за об'єктом, не за полями
class Order:
    ref: str
    customer: str
    total: int
    status: str = "new"
    events: list = field(default_factory=list)

    def pay(self):
        if self.status != "new":
            raise AlreadyPaid(f"{self.ref}: вже {self.status}")
        self.status = "paid"
        self.events.append(OrderPaid(self.ref, self.customer, self.total))
```

Тут немає ні SQL, ні HTTP. Докладно: [DDD](ddd_building_blocks.md) і [події](domain_events.md).

## 2. Адаптери: репозиторій і Unit of Work

```python
def open_db():
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.executescript("""
        CREATE TABLE orders (ref TEXT PRIMARY KEY, customer TEXT, total INTEGER, status TEXT);
        CREATE TABLE outbox (id INTEGER PRIMARY KEY, body TEXT, done INTEGER DEFAULT 0);
        CREATE TABLE handled (event_id INTEGER, handler TEXT, PRIMARY KEY (event_id, handler));
        CREATE TABLE revenue (customer TEXT PRIMARY KEY, total INTEGER);
    """)
    return db


class SqlOrders:
    def __init__(self, db):
        self.db = db
        self.seen = []

    def get(self, ref):
        row = self.db.execute("SELECT ref, customer, total, status FROM orders WHERE ref = ?", (ref,)).fetchone()
        if row is None:
            raise OrderNotFound(f"{ref}: немає такого замовлення")
        order = Order(*row)
        self.seen.append(order)               # запам'ятати, щоб зібрати події
        return order

    def save(self, order):
        self.db.execute("UPDATE orders SET status = ? WHERE ref = ?", (order.status, order.ref))


class SqlUnitOfWork:
    def __init__(self, db):
        self.db = db

    def __enter__(self):
        self.db.execute("BEGIN")
        self.orders = SqlOrders(self.db)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.db.in_transaction:
            self.db.execute("ROLLBACK")
            print("   ↩ rollback")

    def commit(self):
        for order in self.orders.seen:        # події йдуть у ту саму транзакцію
            while order.events:
                self.db.execute("INSERT INTO outbox (body) VALUES (?)", (json.dumps(asdict(order.events.pop(0))),))
        self.db.execute("COMMIT")
```

Оплата й запис про подію зберігаються разом або не зберігаються взагалі. Докладно: [Repository](repository.md), [Unit of Work](unit_of_work.md) і таблиця outbox у розділі про [події](domain_events.md).

## 3. Сценарій, обробники й доставка подій

```python
def pay_order(cmd, uow):                      # сервісний шар
    with uow:
        order = uow.orders.get(cmd.ref)
        order.pay()
        uow.orders.save(order)
        uow.commit()


def notify_customer(event, db, notifier):     # обробник: дія назовні
    notifier.send(event.customer, f"оплату {event.total} грн отримано")


def add_to_revenue(event, db):                # обробник: модель для читання (CQRS)
    db.execute("INSERT INTO revenue VALUES (?, ?) ON CONFLICT (customer) "
               "DO UPDATE SET total = total + excluded.total", (event.customer, event.total))


def relay(db, handlers):                      # доставка з outbox
    for event_id, body in db.execute("SELECT id, body FROM outbox WHERE done = 0 ORDER BY id").fetchall():
        event = OrderPaid(**json.loads(body))
        for name, handler in handlers.items():
            if db.execute("SELECT 1 FROM handled WHERE event_id = ? AND handler = ?", (event_id, name)).fetchone():
                continue                      # цей обробник уже впорався
            db.execute("BEGIN")
            try:
                handler(event, db)
                db.execute("INSERT INTO handled VALUES (?, ?)", (event_id, name))
                db.execute("COMMIT")
            except Exception as error:
                db.execute("ROLLBACK")
                print(f"   ! {name}: {error}")
        count = db.execute("SELECT count(*) FROM handled WHERE event_id = ?", (event_id,)).fetchone()[0]
        if count == len(handlers):
            db.execute("UPDATE outbox SET done = 1 WHERE id = ?", (event_id,))


def revenue_page(db):                         # запит: читає готову таблицю
    return db.execute("SELECT customer, total FROM revenue ORDER BY customer").fetchall()
```

`relay` записує, що обробник упорався, тією самою транзакцією, що й результат обробника. Тому повторний запуск не нарахує виручку двічі. Докладно: [Service Layer](service_layer.md), [події](domain_events.md), [CQRS](cqrs_and_events.md).

## 4. Збирання і вхід

```python
class Telegram:                               # адаптер, який уміє «лежати»
    down = False

    def send(self, customer, text):
        if self.down:
            raise ConnectionError("Telegram не відповідає")
        print(f"   [telegram] {customer}, {text}")


def bootstrap(db, notifier):                  # Composition Root
    handlers = {"notify_customer": partial(notify_customer, notifier=notifier),
                "add_to_revenue": add_to_revenue}
    return {"pay": lambda ref: pay_order(PayOrder(ref), SqlUnitOfWork(db)),
            "relay": partial(relay, db, handlers),
            "revenue": partial(revenue_page, db)}


def post_pay(app, ref):                       # те, що робив би маршрут FastAPI
    print(f"POST /orders/{ref}/pay")
    try:
        app["pay"](ref)
    except OrderNotFound as error:
        return print("   404:", error)
    except OrderError as error:
        return print("   409:", error)
    print("   200")
```

Докладно: [Composition Root](composition_root.md).

## П'ятниця

> 🤔 **Як думаєш:** перш ніж дивитися вивід, дай відповідь на три питання. Що побачить клієнт, який натиснув «Оплатити» двічі? Чи пройде оплата Тараса, коли Telegram лежить? Скільки виручки буде записано за Тарасом, якщо доставку подій запустити двічі: 320 чи 640?

```python
db = open_db()
db.execute("INSERT INTO orders VALUES ('A-1', 'Олена', 155, 'new'), ('A-2', 'Тарас', 320, 'new')")
telegram = Telegram()
app = bootstrap(db, telegram)

post_pay(app, "A-1")
app["relay"]()
post_pay(app, "A-1")                          # подвійне натискання

telegram.down = True                          # Telegram ліг
post_pay(app, "A-2")
app["relay"]()
print("   чекає в outbox:", db.execute("SELECT count(*) FROM outbox WHERE done = 0").fetchone()[0])

telegram.down = False                         # сервер перезапустили, Telegram ожив
app["relay"]()
app["relay"]()
post_pay(app, "A-9")
print("виручка:", app["revenue"]())
```

```text
POST /orders/A-1/pay
   200
   [telegram] Олена, оплату 155 грн отримано
POST /orders/A-1/pay
   ↩ rollback
   409: A-1: вже paid
POST /orders/A-2/pay
   200
   ! notify_customer: Telegram не відповідає
   чекає в outbox: 1
   [telegram] Тарас, оплату 320 грн отримано
POST /orders/A-9/pay
   ↩ rollback
   404: A-9: немає такого замовлення
виручка: [('Олена', 155), ('Тарас', 320)]
```

Три відповіді:

1. **Подвійне натискання** зупинив агрегат: `Order.pay()` відмовив, Unit of Work відкотив транзакцію, вхід переклав це в 409. Подія не народилася, тож і обробники не спрацювали.
2. **Оплата Тараса пройшла**, хоча Telegram лежав. Повідомлення не загубилося: воно чекало в outbox і пішло, коли сервіс ожив.
3. **Виручка 320**, а не 640. Обробник виручки спрацював із першої спроби, і `relay` це запам'ятав.

## Що тут від якого патерну

| Рядки | Патерн |
|---|---|
| `OrderPaid`, `PayOrder`: `frozen` dataclass | Domain Event, Command (Value Objects) |
| `Order.pay()` перевіряє статус і записує подію | Aggregate + Domain Event |
| `SqlOrders.get`, `save` | Repository |
| `with uow: … uow.commit()`; `__exit__` робить `rollback` | Unit of Work |
| `commit` пише події в `outbox` | Transactional Outbox |
| `pay_order` | Service Layer |
| `relay` + словник обробників | Message Bus (Observer) |
| таблиця `handled` | ідемпотентний обробник |
| `revenue` оновлює подія, читає `revenue_page` | CQRS: окрема модель читання |
| `bootstrap`, `partial` | Composition Root |
| `post_pay` | тонкий вхід |

## Чого тут свідомо немає

Приклад показує, як частини тримаються разом. Для справжнього навантаження йому бракує кількох речей, і про кожну треба подумати окремо:

| Чого немає | Що станеться | Чим закривають |
|---|---|---|
| два `relay` одночасно | обидва візьмуть ту саму подію, і клієнт отримає два повідомлення | `SELECT … FOR UPDATE SKIP LOCKED` у PostgreSQL |
| ліміт спроб | зламана подія повторюватиметься вічно | лічильник спроб і окрема таблиця для «мертвих» подій |
| два запити на оплату в ту саму мить | обидва прочитають статус `new` | блокування рядка або номер версії замовлення |
| повідомлення рівно один раз | якщо програма впаде між відправкою й записом у `handled`, повідомлення піде вдруге | ключ ідемпотентності на боці одержувача |

У справжньому проєкті змінюються лише адаптери й вхід: SQLite стає PostgreSQL, `relay` запускає Celery або окремий процес, `post_pay` стає маршрутом FastAPI чи view Django. Предметна область і сценарій лишаються ті самі.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому події пише в outbox метод <code>commit</code>, а не сценарій <code>pay_order</code>?</summary>

Щоб жоден сценарій не міг про це забути. Unit of Work і так знає, які агрегати сценарій брав, тож збирає їхні події сам.

</details>

<details markdown="1">
<summary>Telegram лежав, але <code>add_to_revenue</code> спрацював. Чому один обробник не зупинив іншого?</summary>

Кожен обробник має власну транзакцію й власний рядок у `handled`. Невдача одного відкочує лише його.

</details>

<details markdown="1">
<summary>Сторінка виручки показала дані Тараса лише після <code>relay</code>. Це помилка?</summary>

Ні, це ціна окремої моделі читання: узгодженість згодом. Якщо число потрібне миттєво, рахуй його запитом із таблиці замовлень.

</details>

**Зміни одну вимогу.** Після оплати кухня має отримати замовлення. Скільки з чотирьох частин програми ти зміниш і які рядки додаси?

**Далі.** Частини працюють, але хтось має їх створити й з'єднати, до того ж по-різному для сервера й для тестів: [Composition Root](composition_root.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Repository](repository.md) · [Unit of Work](unit_of_work.md) · [Service Layer](service_layer.md) · [Події предметної області](domain_events.md) · [CQRS](cqrs_and_events.md) · [Composition Root](composition_root.md)
- **Notes Chat App (Django):** [Services та Selectors](https://nikoriak.dev/notes_chat_app/06_application_architecture/services_selectors/)
- **Документація Python:** [`sqlite3`](https://docs.python.org/3/library/sqlite3.html) · [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Додатково:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
