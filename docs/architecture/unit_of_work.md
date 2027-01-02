---
title: "Патерн Unit of Work на Python: commit, rollback, приклад"
description: "Патерн Unit of Work на Python із SQLite: контекстний менеджер, commit і rollback, фейк для тестів і чому SMS не можна слати до commit."
---

# Патерн Unit of Work на Python: commit, rollback, приклад

У тестових даних «Смачно» кур’єр із умовним ім’ям Тарас привіз замовлення й узяв готівку. У програмі замовлення «доставлено», а в касі кур'єра цих грошей немає. «Програма впала рівно посередині», каже Анна. «А що таке середина?» питає Максим. «Хто їй дозволив зберегти половину?»

Анна поміняла місцями дві картки.

— Кожен запис окремо правильний. Якщо поміняю їх місцями, гроші з’являться до доставки. Котрий із двох безпечно зберегти першим?

> Зупини програму між записами в обох варіантах. Що дозволено побачити наступному касирові?

— Ані половини. Записувати можна по черзі, але підтвердження в обох змін має бути спільне.

**Коротко.** Unit of Work об'єднує всі зміни одного сценарію: або зберігається все, або нічого. У Python це контекстний менеджер: `commit()` викликають явно, а вихід без нього повертає базу до початкового стану. SMS і платежі він не скасує, тому їх роблять після `commit`.

| Картка | |
|---|---|
| **Намір** | Об'єднати всі зміни одного сценарію в **атомарну операцію**: або все збережено (`commit`), або нічого (`rollback`) |
| **Задача** | Доставка змінює і замовлення, і готівку кур'єра. Якщо друге впало, перше не має залишитися збереженим |
| **Учасники** | UoW (дає доступ до репозиторіїв; `commit()`, `rollback()`); сценарій (працює в межах `with uow:`) |
| **Пітонічно** | **контекстний менеджер** ([розділ](https://nikoriak.dev/python-fundamentals/04_program/07_context_managers/)): `__exit__` робить `rollback`, якщо не було `commit` чи стався виняток |
| **Шар** | порт у сценаріях, реалізація (сесія SQLAlchemy, `transaction.atomic` у Django) в адаптерах |

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу.

## Наївна спроба: кожен запит сам за себе

Кур'єр може мати при собі не більше 1000 грн. Зараз у Тараса 900, а замовлення коштує 155.

```python
import sqlite3


def open_db():
    db = sqlite3.connect(":memory:", isolation_level=None)      # кожен запит зберігається одразу
    db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, total INTEGER, status TEXT)")
    db.execute("CREATE TABLE couriers (name TEXT PRIMARY KEY, cash INTEGER CHECK (cash <= 1000))")
    db.execute("INSERT INTO orders VALUES ('A-1', 155, 'on the way'), ('A-2', 60, 'on the way')")
    db.execute("INSERT INTO couriers VALUES ('Тарас', 900)")
    return db


def show(db):
    print(db.execute("SELECT ref, status FROM orders").fetchall(), db.execute("SELECT * FROM couriers").fetchall())


def deliver(db, ref, courier):
    total = db.execute("SELECT total FROM orders WHERE ref = ?", (ref,)).fetchone()[0]
    db.execute("UPDATE orders SET status = 'delivered' WHERE ref = ?", (ref,))
    db.execute("UPDATE couriers SET cash = cash + ? WHERE name = ?", (total, courier))


db = open_db()
try:
    deliver(db, "A-1", "Тарас")
except sqlite3.IntegrityError as error:
    print("IntegrityError:", error)
show(db)
```

```text
IntegrityError: CHECK constraint failed: cash <= 1000
[('A-1', 'delivered'), ('A-2', 'on the way')] [('Тарас', 900)]
```

База відмовила в другому кроці, але перший уже збережено. 155 грн зникли між двома рядками коду, і жоден запит окремо не був помилковим.

> 🤔 **Як думаєш:** чи допоможе просто переставити кроки: спершу готівка, потім статус?

<details markdown="1">
<summary>Перевір себе</summary>

Лише для цієї помилки. Якщо впаде вже зміна статусу, у кур'єра будуть гроші за «недоставлене» замовлення. Порядок не рятує, потрібна межа «усе разом».

</details>

## Рішення: межа навколо сценарію

```mermaid
sequenceDiagram
    participant S as deliver_order
    participant U as UnitOfWork
    participant D as база
    S->>U: with uow
    U->>D: BEGIN
    S->>D: замовлення: доставлено
    S->>D: кур'єр: +155
    alt усе гаразд
        S->>U: commit()
        U->>D: COMMIT
    else виняток або забули commit
        U->>D: ROLLBACK
    end
```

```python
from dataclasses import dataclass


@dataclass
class Order:
    ref: str
    total: int
    status: str

    def deliver(self):
        if self.status != "on the way":
            raise ValueError(f"{self.ref}: {self.status}")
        self.status = "delivered"


@dataclass
class Courier:
    name: str
    cash: int

    LIMIT = 1000

    def take(self, amount):
        if self.cash + amount > self.LIMIT:
            raise ValueError(f"{self.name}: спершу здай готівку, на руках {self.cash}")
        self.cash += amount


class SqlOrders:
    def __init__(self, db):
        self.db = db

    def get(self, ref):
        return Order(*self.db.execute("SELECT * FROM orders WHERE ref = ?", (ref,)).fetchone())

    def save(self, order):
        self.db.execute("UPDATE orders SET status = ? WHERE ref = ?", (order.status, order.ref))


class SqlCouriers:
    def __init__(self, db):
        self.db = db

    def get(self, name):
        return Courier(*self.db.execute("SELECT * FROM couriers WHERE name = ?", (name,)).fetchone())

    def save(self, courier):
        self.db.execute("UPDATE couriers SET cash = ? WHERE name = ?", (courier.cash, courier.name))


class SqlUnitOfWork:
    def __init__(self, db):
        self.db = db
        self.orders, self.couriers = SqlOrders(db), SqlCouriers(db)

    def __enter__(self):
        self.db.execute("BEGIN")
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.db.in_transaction:              # commit не дійшов: виняток або забули
            self.rollback()

    def commit(self):
        self.db.execute("COMMIT")

    def rollback(self):
        self.db.execute("ROLLBACK")


def deliver_order(ref, courier_name, uow):
    with uow:
        order = uow.orders.get(ref)
        order.deliver()
        uow.orders.save(order)
        courier = uow.couriers.get(courier_name)
        courier.take(order.total)
        uow.couriers.save(courier)
        uow.commit()


db = open_db()
for ref in ("A-1", "A-2"):
    try:
        deliver_order(ref, "Тарас", SqlUnitOfWork(db))
    except ValueError as error:
        print("ValueError:", error)
    show(db)
```

```text
ValueError: Тарас: спершу здай готівку, на руках 900
[('A-1', 'on the way'), ('A-2', 'on the way')] [('Тарас', 900)]
[('A-1', 'on the way'), ('A-2', 'delivered')] [('Тарас', 960)]
```

Перша доставка впала, і замовлення A-1 досі «в дорозі»: половини не лишилося. Друга, на 60 грн, пройшла повністю. `__exit__` повертає `None`, тож виняток іде далі, і той, хто викликав сценарій, про нього дізнається.

## Забутий commit

> 🤔 **Як думаєш:** у сценарії немає помилок, але рядок `uow.commit()` забули. Що буде в базі?

```python
db = open_db()
with SqlUnitOfWork(db) as uow:
    order = uow.orders.get("A-2")
    order.deliver()
    uow.orders.save(order)
show(db)
```

```text
[('A-1', 'on the way'), ('A-2', 'on the way')] [('Тарас', 900)]
```

Нічого не змінилося. Це свідомий вибір: якщо програма не сказала «зберегти», вона не зберігає. Бувають і інші правила:

| Хто вирішує | Приклад | Забув рядок |
|---|---|---|
| сценарій, явно | `uow.commit()` | дані не збереглися, це видно одразу |
| вихід із `with` без винятку | `with sqlite3_connection:`, `transaction.atomic()` | забути нічого, але зберігається й те, чого не планували |

## Тест без бази

```python
from dataclasses import replace


class FakeRepo:
    def __init__(self, items):
        self.items = items

    def get(self, key):
        return replace(self.items[key])         # копія, як із бази

    def save(self, item):
        self.items[getattr(item, "ref", None) or item.name] = replace(item)


class FakeUnitOfWork:
    def __init__(self, orders, couriers):
        self.orders, self.couriers = FakeRepo(orders), FakeRepo(couriers)
        self.committed = False

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass

    def commit(self):
        self.committed = True


for cash in (100, 900):
    uow = FakeUnitOfWork({"A-1": Order("A-1", 155, "on the way")}, {"Марія": Courier("Марія", cash)})
    try:
        deliver_order("A-1", "Марія", uow)
    except ValueError:
        pass
    print(cash, "→", "committed" if uow.committed else "не збережено")
```

```text
100 → committed
900 → не збережено
```

Тест перевіряє рішення сценарію: чи дійшов він до `commit`. Сам відкат фейк не робить, його перевіряють зі справжньою базою, як вище.

## Чого rollback не вміє

Транзакція скасовує запис у базі. SMS, лист і списання з картки вона не поверне.

```python
sent = []


def deliver_and_text(ref, courier_name, uow):
    with uow:
        order = uow.orders.get(ref)
        order.deliver()
        uow.orders.save(order)
        sent.append(f"{ref}: доставлено, смачного!")     # до commit
        uow.couriers.get(courier_name).take(order.total)
        uow.commit()


db = open_db()
try:
    deliver_and_text("A-1", "Тарас", SqlUnitOfWork(db))
except ValueError:
    pass
print(sent)
show(db)
```

```text
['A-1: доставлено, смачного!']
[('A-1', 'on the way'), ('A-2', 'on the way')] [('Тарас', 900)]
```

Клієнт отримав повідомлення про доставку, якої в базі немає. Дії назовні роби **після** `commit`. Як не загубити їх, якщо програма впаде одразу після нього, розповідає розділ про [події предметної області](domain_events.md).

Друга межа: не ходи в мережу всередині `with uow`. Поки чекаєш на відповідь банку, транзакція тримає рядки таблиці, і решта клієнтів стоїть у черзі.

## Середа. Що зберегти разом? { #olena }

[У News Hub Дмитро й Максим двічі відправили одне виправлення в тестову скриньку.](https://nikoriak.dev/news_hub/tutorials/15_cloud/checkpoint/#two-workers) Тепер вони навчилися забирати завдання по одному. Лишилося пережити збій.

— Якщо ти зараз висмикнеш шнур, я хочу, щоб наступний воркер знайшов або вільне завдання, або готове повідомлення, — сказав Дмитро.

— А що з цього ти можеш зберегти в одній базі?

Дмитро написав два рядки. У першому змінив стан завдання на «у черзі». У другому поклав текст у таблицю вихідних повідомлень `outbox`. Обвів обидва одним овалом.

— Ось де закінчується моя робота. А я ще пів години тому хотів, щоб сюди й мамин телефон умістився.

Це межа **Unit of Work**. У прикладі її реалізує контекстний менеджер з’єднання SQLite. За стандартних налаштувань перший `UPDATE` починає транзакцію. Успішний вихід із `with db` фіксує зміни, виняток спричиняє відкат. Повідомлення чекає в тій самій базі. Цей прийом називають **Transactional Outbox**.

Запусти окремо. Два з’єднання працюють з одним тимчасовим файлом. Ми задаємо точний порядок спроб, щоб відтворити збій між записами. A падає, B перевіряє наслідки й забирає завдання, A пробує ще раз.

```python
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def prepare(db, fail=False):
    with db:
        changed = db.execute(
            "UPDATE jobs SET state='queued' WHERE id=1 AND state='ready'"
        ).rowcount
        if changed == 0:
            return False
        if fail:
            raise RuntimeError("interrupted")
        db.execute("INSERT INTO outbox VALUES (1, '17: 08:00')")
    return True


with TemporaryDirectory() as tmp:
    path = Path(tmp) / "queue.db"
    with closing(sqlite3.connect(path)) as a, closing(sqlite3.connect(path)) as b:
        a.executescript("""
            CREATE TABLE jobs(id INTEGER PRIMARY KEY, state TEXT);
            CREATE TABLE outbox(job_id INTEGER PRIMARY KEY, body TEXT);
            INSERT INTO jobs VALUES (1, 'ready');
        """)
        try:
            prepare(a, fail=True)
        except RuntimeError:
            pass
        assert b.execute("SELECT state FROM jobs").fetchone() == ("ready",)
        assert b.execute("SELECT COUNT(*) FROM outbox").fetchone() == (0,)
        print(prepare(b), prepare(a))
        rows = a.execute("SELECT * FROM outbox").fetchall()
        assert rows == [(1, "17: 08:00")]
        print(rows)
```

```text
True False
[(1, '17: 08:00')]
```

— Один рядок, — Дмитро повернув екран до Максима. — Тепер мама отримає одне повідомлення.

Максим узяв телефон і набрав Дмитра. Той підняв слухавку.

— Виїзд о восьмій, — сказав Максим і скинув виклик.

— Чув?

— Чув.

— А якби я був у себе вдома й не бачив, що ти кивнув?

Дмитро подивився на єдиний рядок у таблиці.

— Я міг доставити повідомлення й загубити підтвердження. І тоді повторно відправлю той самий рядок.

### Що означає «те саме»?

Для цієї вправи домовимося, що одне сповіщення визначають читач, номер підписки, рейс на конкретну дату й редакція. Для повторної спроби ключ залишається той самий. Для справжнього виправлення редакція змінюється.

Нижче уявний отримувач запам’ятовує ключі. Відповідь на перший виклик навмисне ігноруємо.

```python
def receive(key, body):
    if key in accepted:
        return "already accepted"
    accepted[key] = body
    return "accepted"


accepted = {}
key = ("Olena", 42, 17, 3)
receive(key, "08:00")
print(receive(key, "08:00"))
assert len(accepted) == 1
assert receive(("Olena", 42, 17, 4), "08:15") == "accepted"
print(len(accepted))
```

```text
already accepted
2
```

Це **ідемпотентність** на боці отримувача. Друга спроба з тим самим ключем не створює другого повідомлення. Редакція 4 проходить. У справжньому сервісі ключ і результат потрібно надійно зберігати разом, зокрема при одночасних запитах. Словник показує лише послідовні виклики в одному процесі. Без підтримки такого механізму отримувачем сам запис у `outbox` не гарантує одноразової доставки.

**Твоя черга.** Нове виправлення прийшло, поки попередній рядок чекав у `outbox`. Що [перевіриш перед відправленням](../foundations/clean_architecture.md#preview)? Прибери редакцію з обох ключів у прикладі. Яке повідомлення тепер не дійде? Що зламається, якщо замість редакції записувати номер спроби?

На телефоні Максима засвітився будильник. За п’ять хвилин дванадцята.

— Далі я сам, — сказав Дмитро й заходився складати речі.

— Дімо, лишися.

Той завмер зі шнуром у руці.

— Ти ж до дванадцятої.

— Працюю до дванадцятої. А в мене борщу на чотирьох.

Дмитро знову сів.

— То чого ж ти мовчав, коли я обидві булочки купував?

— Ти мені ще з першого курсу винен булочку з маком.

[Четвер у «Хлібному кошику». Яке виправлення має отримати Тарас?](domain_events.md#correction)

## У справжніх проєктах

- **Django.** Роль UoW грає `with transaction.atomic():`, а дії після збереження реєструють через `transaction.on_commit(...)`. Так зроблено в сервісах [Notes Chat App](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_services_full/).
- **SQLAlchemy.** `Session` — це готовий Unit of Work. У FastAPI його зазвичай відкривають на один запит: див. [«Сесія на запит і COMMIT до відповіді»](https://nikoriak.dev/news_hub/tutorials/03_sqlalchemy_alembic/session_per_request/) у News Hub.

## Коли він зайвий

Сценарій робить одну зміну одним запитом: база й так виконає його цілком. Власний клас UoW не потрібен і тоді, коли `transaction.atomic()` чи `Session` уже дають усе, що треба, а тести швидкі.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>__exit__</code> перевіряє <code>in_transaction</code>, а не сам виняток?</summary>

Так один рядок покриває обидва випадки: сценарій упав або не дійшов до `commit`. Після `commit` транзакції вже немає, і відкочувати нічого.

</details>

<details markdown="1">
<summary>Чому <code>commit</code> викликає сценарій, а не репозиторій у <code>save</code>?</summary>

Репозиторій бачить одну зміну. Лише сценарій знає, що замовлення й готівка мають зберегтися разом.

</details>

<details markdown="1">
<summary>Обмеження «не більше 1000» є і в <code>Courier</code>, і в таблиці. Це дублювання?</summary>

У них різні задачі. Клас дає зрозуміле повідомлення й перевіряється без бази. `CHECK` захищає дані від коду, який обійшов клас.

</details>

**Зміни одну вимогу.** За кожну доставку кур'єр отримує ще й бал. Де додаси рядок, щоб бал не з'явився без доставки?

**Далі.** Зміни зберігаються разом. Але хто відкриває цю одиницю роботи, коли замовляють і з сайту, і з бота: [сервісний шар](service_layer.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Repository: база за портом](repository.md) · [Service Layer: один сценарій для всіх входів](service_layer.md) · [Події предметної області](domain_events.md)
- **Notes Chat App (Django):** [Django Services](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_services_full/)
- **News Hub (FastAPI):** [Сесія на запит і COMMIT до відповіді](https://nikoriak.dev/news_hub/tutorials/03_sqlalchemy_alembic/session_per_request/)
- **Документація Python:** [транзакції в `sqlite3`](https://docs.python.org/3/library/sqlite3.html#transaction-control) · [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Додатково:** [Architecture Patterns with Python: Unit of Work](https://www.cosmicpython.com/book/chapter_06_uow.html)
