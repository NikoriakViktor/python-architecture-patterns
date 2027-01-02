---
title: "Патерн Repository на Python: приклад із SQLite і тестами"
description: "Патерн Repository на Python із SQLite: сховати SQL за методами get і save, тестувати правила без бази і зловити фейк, що бреше."
---

# Патерн Repository на Python: приклад із SQLite і тестами

Анна бере з навчального проєкту одне правило й пише тест: «оплачене замовлення не можна оплатити вдруге». Тест займає тридцять рядків: створити базу, таблицю, рядок, викликати функцію, прочитати назад. «Ти перевіряєш правило чи SQLite?» питає Максим.

Анна виділила перші двадцять рядків тесту. Палець завмер над Delete.

— Приберу базу, і тест стане коротшим. Але звідки другий виклик дізнається, що перший уже був?

> Соломія зберегла оплачену картку в шухляді. Що треба написати на шухляді, щоб за хвилину знайти ту саму картку?

— Мені вистачить номера, пошуку й збереження. У тесті картки триматиме словник. Окремо перевірю, що справжня база виконує ту саму домовленість.

**Коротко.** Репозиторій ховає базу даних за кількома методами, наприклад `get` і `save`. Сценарій просить замовлення й не знає про SQL, а в тестах базу замінює словник. Потрібен він тоді, коли є правила, які хочеться перевіряти без бази; для простих форм досить ORM.

| Картка | |
|---|---|
| **Намір** | Ілюзія колекції об'єктів у пам'яті: взяти замовлення, повернути замовлення. *Як* вони зберігаються, сховано |
| **Задача** | Сценарії не мають знати про SQL, ORM чи файли; у тестах потрібен швидкий фейк замість бази |
| **Інтерфейс** | мінімальний: `get(ref)`, `save(order)` або `add(order)`, іноді `list()` |
| **Шар** | порт у сценаріях, реалізації в адаптерах |
| **Пітонічно** | `Protocol` + словник як фейк; у Django роль репозиторію частково грає менеджер `Order.objects` |

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу.

## Наївна спроба: правило всередині SQL

```python
import sqlite3


def open_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, customer TEXT, total INTEGER, status TEXT)")
    db.execute("INSERT INTO orders VALUES ('A-1', 'Олена', 155, 'new')")
    return db


def pay(db, ref):
    row = db.execute("SELECT status FROM orders WHERE ref = ?", (ref,)).fetchone()
    if row[0] != "new":
        raise ValueError(f"{ref}: вже {row[0]}")
    db.execute("UPDATE orders SET status = 'paid' WHERE ref = ?", (ref,))


db = open_db()
pay(db, "A-1")
print(db.execute("SELECT ref, status FROM orders").fetchall())
```

```text
[('A-1', 'paid')]
```

Код працює. Але саме правило — це один рядок з `if`, а навколо нього дві команди SQL. Функції «скасувати» й «передати кур'єру» повторять той самий `SELECT`. Перейменуєш стовпець `status`, і доведеться шукати його в кожній із них.

> 🤔 **Як думаєш:** які два методи потрібні сценарію «оплатити замовлення», якби бази не існувало взагалі?

## Рішення: порт і два адаптери

Дістати замовлення й покласти його назад. Це і є весь порт. Правило переїжджає в `Order`, а SQL в адаптер.

```mermaid
classDiagram
    direction LR
    class OrderRepository {
        <<interface>>
        +get(ref) Order
        +save(order)
    }
    class SqlOrderRepository {
        -db
        +get(ref) Order
        +save(order)
    }
    class FakeOrderRepository {
        -dict _orders
        +get(ref) Order
        +save(order)
    }
    OrderRepository <|.. SqlOrderRepository
    OrderRepository <|.. FakeOrderRepository
    pay_order --> OrderRepository
```

```python
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Order:                                    # предметна область: жодного SQL
    ref: str
    customer: str
    total: int
    status: str = "new"

    def pay(self):
        if self.status != "new":
            raise ValueError(f"{self.ref}: вже {self.status}")
        self.status = "paid"


class OrderRepository(Protocol):                # порт
    def get(self, ref: str) -> Order: ...
    def save(self, order: Order) -> None: ...


class SqlOrderRepository:                       # адаптер для програми
    def __init__(self, db):
        self.db = db

    def get(self, ref):
        row = self.db.execute("SELECT ref, customer, total, status FROM orders WHERE ref = ?", (ref,)).fetchone()
        if row is None:
            raise LookupError(f"немає замовлення {ref}")
        return Order(*row)

    def save(self, order):
        self.db.execute(
            "INSERT INTO orders VALUES (?, ?, ?, ?) ON CONFLICT (ref) DO UPDATE SET status = excluded.status",
            (order.ref, order.customer, order.total, order.status))


class FakeOrderRepository:                      # адаптер для тестів
    def __init__(self, *orders):
        self._orders = {order.ref: order for order in orders}

    def get(self, ref):
        if ref not in self._orders:
            raise LookupError(f"немає замовлення {ref}")
        return self._orders[ref]

    def save(self, order):
        self._orders[order.ref] = order


def pay_order(ref, orders: OrderRepository):    # сценарій знає лише порт
    order = orders.get(ref)
    order.pay()
    orders.save(order)


for orders in (SqlOrderRepository(open_db()), FakeOrderRepository(Order("A-1", "Олена", 155))):
    pay_order("A-1", orders)
    print(type(orders).__name__, orders.get("A-1").status)
```

```text
SqlOrderRepository paid
FakeOrderRepository paid
```

Той самий сценарій працює з базою і зі словником. А тест правила тепер не потребує навіть репозиторію: `Order("A-1", "Олена", 155).pay()`.

## Пастка: фейк, який бреше

Анна поспішає і забуває рядок `orders.save(order)`.

> 🤔 **Як думаєш:** чи помітить це тест із фейковим репозиторієм?

```python
def pay_and_forget(ref, orders):
    orders.get(ref).pay()                       # save забули


for orders in (FakeOrderRepository(Order("A-1", "Олена", 155)), SqlOrderRepository(open_db())):
    pay_and_forget("A-1", orders)
    print(type(orders).__name__, orders.get("A-1").status)
```

```text
FakeOrderRepository paid
SqlOrderRepository new
```

Не помітить. Фейк віддав *той самий* об'єкт, який зберігає, тож зміна «збереглася» сама. База віддала копію. Тест зелений, а гроші клієнта ніхто не записав.

Фейк мусить поводитися як справжній. Нехай він теж віддає копії:

```python
from dataclasses import replace


class HonestFakeRepository(FakeOrderRepository):
    def get(self, ref):
        return replace(super().get(ref))        # копія, як із бази

    def save(self, order):
        super().save(replace(order))


orders = HonestFakeRepository(Order("A-1", "Олена", 155))
pay_and_forget("A-1", orders)
print(orders.get("A-1").status)
```

```text
new
```

## Один тест на обидва адаптери

Щоб більше не гадати, чи схожий фейк на базу, перевір обох тим самим кодом. Це **контрактний тест**:

```python
def check_contract(orders):
    orders.save(Order("T-1", "тест", 10))
    loaded = orders.get("T-1")
    loaded.pay()
    if orders.get("T-1").status != "new":
        return "зміна збереглася без save"
    orders.save(loaded)
    if orders.get("T-1").status != "paid":
        return "save не зберіг зміну"
    try:
        orders.get("T-404")
    except LookupError:
        return "ok"
    return "немає помилки для невідомого номера"


for orders in (SqlOrderRepository(open_db()), HonestFakeRepository(), FakeOrderRepository()):
    print(f"{type(orders).__name__}: {check_contract(orders)}")
```

```text
SqlOrderRepository: ok
HonestFakeRepository: ok
FakeOrderRepository: зміна збереглася без save
```

## Що не належить репозиторію

| Спокуса | Чому ні | Куди |
|---|---|---|
| перевіряти, чи можна платити | правило сховається від тестів без бази | `Order` |
| робити `commit` у `save` | два збереження одного сценарію вже не скасувати разом | [Unit of Work](unit_of_work.md) |
| повертати `QuerySet` чи `Select` | запит витікає назовні, і сценарій знову залежить від ORM | готові об'єкти |
| рахувати звіти на десять таблиць | звіту не потрібні об'єкти з правилами | [CQRS](cqrs_and_events.md) |

## У справжніх проєктах

- **SQLAlchemy.** Сесія сама стежить за завантаженими об'єктами, тому методу `save` зазвичай немає: вистачає `add` для нових. Повний приклад із `BaseRepository` і `NewsRepository` є в [News Hub](https://nikoriak.dev/news_hub/tutorials/03_sqlalchemy_alembic/repository/).
- **Django.** Модель, менеджер і `save()` вже поєднані в ORM. Замість окремого репозиторію там зазвичай пишуть функції [selectors і services](https://nikoriak.dev/notes_chat_app/06_application_architecture/services_selectors/).

## Коли він зайвий

- Застосунок лише показує й редагує рядки таблиці, а правил майже немає.
- Програма на сто рядків, де один запит.
- «Щоб колись замінити базу». Базу міняють рідко. Причина взяти репозиторій — правила, які хочеться перевіряти окремо, вже сьогодні.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>get</code> кидає <code>LookupError</code>, а не повертає <code>None</code>?</summary>

Сценарій просить конкретне замовлення, і без нього продовжувати нічого. З `None` помилка з'явилася б пізніше й незрозуміло: `'NoneType' object has no attribute 'pay'`.

</details>

<details markdown="1">
<summary>Скільки репозиторіїв потрібно замовленню з позиціями, які лежать у двох таблицях?</summary>

Один. Репозиторій існує для агрегату, а не для таблиці: він дістає й зберігає замовлення разом із позиціями.

</details>

<details markdown="1">
<summary>Тести з фейком зелені. Чи потрібен ще хоч один тест зі справжньою базою?</summary>

Так, контрактний. Фейк не знає ні про помилку в SQL, ні про обмеження таблиці.

</details>

**Зміни одну вимогу.** Ірина хоче бачити всі неоплачені замовлення. Який метод додаси в порт і що доведеться дописати в контрактний тест?

**Далі.** Один репозиторій зберігає один агрегат. А якщо змінити треба два, і між ними програма впала: [Unit of Work](unit_of_work.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Unit of Work: усе або нічого](unit_of_work.md) · [DDD: сутність, об'єкт-значення, агрегат](ddd_building_blocks.md) · [Чиста архітектура](../foundations/clean_architecture.md)
- **News Hub (FastAPI):** [Патерн Repository](https://nikoriak.dev/news_hub/05_databases/repository_pattern/)
- **Notes Chat App (Django):** [Services та Selectors](https://nikoriak.dev/notes_chat_app/06_application_architecture/services_selectors/)
- **Документація Python:** [`sqlite3`](https://docs.python.org/3/library/sqlite3.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- **Додатково:** [Architecture Patterns with Python: Repository](https://www.cosmicpython.com/book/chapter_02_repository.html)
