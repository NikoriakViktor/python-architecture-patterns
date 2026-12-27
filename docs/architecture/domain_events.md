---
title: "Domain Events і Outbox на Python: події без втрат"
description: "Domain Events на Python: оплата не залежить від SMS, проста шина повідомлень, таблиця outbox проти втрачених подій і повторна доставка."
---

# Domain Events і Outbox на Python: події без втрат

**Коротко.** Подія предметної області – це факт, який уже стався, наприклад «замовлення оплачено». Головна дія оголошує факт, а наслідки обробляють окремо, тож збій SMS не зупиняє оплату. Щоб подія не зникла, її записують у таблицю `outbox` тією самою транзакцією, а обробник роблять стійким до повторів.

У п'ятницю ввечері SMS-сервіс не відповідав, і разом із ним перестала працювати оплата. «Чому гроші залежать від повідомлень?» питає Ірина. Анна дивиться в код: після оплати треба було ще написати клієнту, нарахувати бали й розбудити кухню, і все це стоїть в одній функції.

| Картка | |
|---|---|
| **Domain Event** | незмінний об'єкт, що фіксує **факт**, який уже стався: `OrderPaid`, `DriverAssigned` |
| **Команда** | прохання щось зробити: `PayOrder`. Команду можуть відхилити, подію вже ні |
| **Message Bus** | диспетчер: отримує подію і викликає зареєстровані **обробники** (handlers) |
| **Задача** | головна дія не має знати про всі наслідки й падати разом із ними |
| **Споріднений патерн** | [Observer](../behavioral/observer.md), піднятий до рівня застосунку |

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу.

## Наївна спроба: усе в одному сценарії

```python
points = {}
kitchen = []


def send_sms(customer, text):
    raise ConnectionError("SMS-сервіс не відповідає")


def pay_order(order):
    order["status"] = "paid"
    send_sms(order["customer"], f"Оплачено {order['total']} грн")
    points[order["customer"]] = points.get(order["customer"], 0) + order["total"] // 10
    kitchen.append(order["ref"])


order = {"ref": "A-1", "customer": "Олена", "total": 155, "status": "new"}
try:
    pay_order(order)
except ConnectionError as error:
    print("ConnectionError:", error)
print(order["status"], points, kitchen)
```

```text
ConnectionError: SMS-сервіс не відповідає
paid {} []
```

Гроші сплачено, а кухня про замовлення не знає. Наслідок, без якого можна жити, зупинив той, без якого не можна.

> 🤔 **Як думаєш:** що з цих чотирьох рядків має статися обов'язково разом, а що може трохи запізнитися?

## Рішення: замовлення повідомляє факт

`Order` записує подію у свій список і не знає, хто на неї відреагує. Сценарій зберігає оплату, і лише після `commit` шина роздає подію.

```mermaid
sequenceDiagram
    participant S as pay_order
    participant O as Order
    participant U as UnitOfWork
    participant B as MessageBus
    participant H as обробники
    S->>O: pay()
    O->>O: events.append(OrderPaid)
    S->>U: commit()
    S->>B: publish(OrderPaid)
    B->>H: notify_customer
    B->>H: add_points
    B->>H: tell_kitchen
```

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class OrderPaid:                                # факт: минулий час, без методів
    ref: str
    customer: str
    total: int


@dataclass
class Order:
    ref: str
    customer: str
    total: int
    status: str = "new"
    events: list = field(default_factory=list)

    def pay(self):
        if self.status != "new":
            raise ValueError(f"{self.ref}: {self.status}")
        self.status = "paid"
        self.events.append(OrderPaid(self.ref, self.customer, self.total))


def notify_customer(event):
    send_sms(event.customer, f"Оплачено {event.total} грн")


def add_points(event):
    points[event.customer] = points.get(event.customer, 0) + event.total // 10


def tell_kitchen(event):
    kitchen.append(event.ref)


HANDLERS = {OrderPaid: [notify_customer, add_points, tell_kitchen]}


def publish(event):                             # уся шина
    for handler in HANDLERS.get(type(event), []):
        try:
            handler(event)
        except Exception as error:              # один обробник не зупиняє решту
            print(f"   ! {handler.__name__}: {error}")


def pay_order(order, commit):
    order.pay()
    commit()
    while order.events:
        publish(order.events.pop(0))


points.clear(), kitchen.clear()
pay_order(Order("A-1", "Олена", 155), commit=lambda: print("   commit"))
print(points, kitchen)
```

```text
   commit
   ! notify_customer: SMS-сервіс не відповідає
{'Олена': 15} ['A-1']
```

SMS не пішла, але бали нараховано, і кухня готує. Новий наслідок, наприклад лист бухгалтерії, — це ще одна функція в `HANDLERS`, а `pay_order` не змінюється.

Ціна теж є: читаючи `pay_order`, ти вже не бачиш, що станеться далі. Список `HANDLERS` стає тим місцем, куди дивляться першим.

## Подія, яка загубилася

> 🤔 **Як думаєш:** сервер вимкнувся одразу після `commit`, до `publish`. Хто дізнається про оплату після перезапуску?

Ніхто: подія жила лише в пам'яті. Якщо публікувати до `commit`, буде навпаки: кухня почне готувати замовлення, якого в базі немає. Два записи в різні місця не можна зробити однією дією.

Тоді запиши обидва в **одне** місце. Подію кладуть у таблицю `outbox` тією самою транзакцією, що й оплату, а окремий процес потім її роздає. Цей прийом зветься **Transactional Outbox**.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Pay["pay_order"] -->|"одна транзакція"| DB[("orders + outbox")]
    DB --> Relay["relay: окремий процес"]
    Relay --> Handlers["обробники"]
    Relay -->|"після успіху"| Mark["done = 1"]

    class Pay warning
    class DB decision
    class Relay step
    class Handlers,Mark success
```

```python
import json
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, customer TEXT, total INTEGER, status TEXT)")
db.execute("CREATE TABLE outbox (id INTEGER PRIMARY KEY, body TEXT, done INTEGER DEFAULT 0)")
db.execute("INSERT INTO orders VALUES ('A-1', 'Олена', 155, 'new')")
db.commit()


def pay_with_outbox(ref):
    with db:                                    # commit або rollback для обох таблиць
        customer, total = db.execute("SELECT customer, total FROM orders WHERE ref = ?", (ref,)).fetchone()
        db.execute("UPDATE orders SET status = 'paid' WHERE ref = ?", (ref,))
        body = json.dumps({"ref": ref, "customer": customer, "total": total})
        db.execute("INSERT INTO outbox (body) VALUES (?)", (body,))


def relay(handler, crash=False):
    for id_, body in db.execute("SELECT id, body FROM outbox WHERE done = 0 ORDER BY id").fetchall():
        handler(OrderPaid(**json.loads(body)))
        if crash:
            raise SystemError("сервер вимкнувся")
        with db:
            db.execute("UPDATE outbox SET done = 1 WHERE id = ?", (id_,))


kitchen.clear()
pay_with_outbox("A-1")                          # і тут програма впала
print("кухня:", kitchen, "| чекає:", db.execute("SELECT count(*) FROM outbox WHERE done = 0").fetchone()[0])
relay(tell_kitchen)                             # після перезапуску
print("кухня:", kitchen, "| чекає:", db.execute("SELECT count(*) FROM outbox WHERE done = 0").fetchone()[0])
```

```text
кухня: [] | чекає: 1
кухня: ['A-1'] | чекає: 0
```

## Подія, яка прийшла двічі

А якщо сервер вимкнеться між викликом обробника й позначкою `done`?

```python
points.clear()
with db:
    db.execute("UPDATE outbox SET done = 0")
try:
    relay(add_points, crash=True)
except SystemError as error:
    print("SystemError:", error)
relay(add_points)
print(points)
```

```text
SystemError: сервер вимкнувся
{'Олена': 30}
```

Олена отримала бали двічі: 30 замість 15. Outbox обіцяє «**щонайменше** один раз», а не «рівно один». Тому обробник має бути **ідемпотентним**: повторний виклик нічого не змінює.

```python
rewarded = set()                                # у програмі це таблиця з UNIQUE (ref)


def add_points_once(event):
    if event.ref in rewarded:
        return
    rewarded.add(event.ref)
    add_points(event)


points.clear()
with db:
    db.execute("UPDATE outbox SET done = 0")
try:
    relay(add_points_once, crash=True)
except SystemError:
    pass
relay(add_points_once)
print(points)
```

```text
{'Олена': 15}
```

## Скільки надійності потрібно

| Наслідок | Якщо загубиться | Чого вистачить |
|---|---|---|
| запис у журнал, оновлення екрана | нічого страшного | виклик функції після `commit` |
| SMS, лист | прикро | черга завдань із повторами (Celery) |
| кухня, гроші, склад | клієнт без обіду | outbox + ідемпотентний обробник |

## У справжніх проєктах

- **Django.** `transaction.on_commit(...)` викликає функцію лише після вдалого збереження. У [Notes Chat App](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_tasks_full/) довгу роботу віддають Celery. Від падіння між `commit` і відправкою `on_commit` не захищає: для цього потрібен outbox.
- **Сигнали Django** схожі на шину, але спрацьовують усередині транзакції й не видні у сценарії. Для наслідків бізнес-дії явний список обробників читати легше.

## Коли події зайві

Наслідок один, він швидкий і мусить статися разом із головною дією. Тоді це звичайний рядок у сценарії в межах [Unit of Work](unit_of_work.md), і подія лише сховає його.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому подія зветься <code>OrderPaid</code>, а не <code>SendSms</code>?</summary>

Подія каже, що сталося, а не що робити. `SendSms` — це команда: замовлення знову знало б про повідомлення, і для кухні довелося б вигадувати ще одну.

</details>

<details markdown="1">
<summary>Чому в події є <code>total</code>, хоча обробник міг би прочитати його з бази за номером?</summary>

Обробник може спрацювати пізніше, коли замовлення вже змінили. Подія зберігає дані такими, якими вони були в момент оплати.

</details>

<details markdown="1">
<summary>Шина ловить будь-який виняток і друкує його. Чого тут бракує для справжньої програми?</summary>

Журналу, який хтось читає, і повтору. Спійманий і забутий виняток означає, що клієнт ніколи не отримає SMS, а ти про це не дізнаєшся.

</details>

**Зміни одну вимогу.** Замовлення можна скасувати, і бали треба забрати назад. Яку подію додаси і хто її обробить?

**Далі.** Побічні дії відокремлено від запису. А читання досі збирає цілий агрегат заради одного рядка на екрані: [CQRS](cqrs_and_events.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [CQRS: запис окремо від читання](cqrs_and_events.md) · [Спостерігач (Observer)](../behavioral/observer.md) · [Команда (Command)](../behavioral/command.md) · [Усе разом](all_together.md)
- **Notes Chat App (Django):** [Django Tasks і Celery](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_tasks_full/)
- **Документація Django:** [`transaction.on_commit`](https://docs.djangoproject.com/en/stable/topics/db/transactions/#performing-actions-after-commit)
- **Додатково:** [Architecture Patterns with Python: Events and the Message Bus](https://www.cosmicpython.com/book/chapter_08_events_and_message_bus.html) · [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html)
