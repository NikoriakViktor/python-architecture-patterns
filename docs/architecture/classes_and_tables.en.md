---
title: "Active Record vs Data Mapper: Django ORM and SQLAlchemy"
description: "Should classes mirror tables: where objects and rows diverge, a hand-written Data Mapper on SQLite, the lost update and a version number, Django and SQLAlchemy."
---

# Active Record vs Data Mapper: Django ORM and SQLAlchemy

Anna now has a [database schema](schema_design.md) with the tables `payments` and `refunds`, and a [class `Payment`](class_design.md) that guards the refund rule itself. What is left is to save one into the other. She writes an `INSERT` and gets an error: the database does not know what `Money` is. "I will make the fields like in the table, and everything will be saved," says Anna. "It will," Maksym agrees. "And where will the rule go that we hid in the class yesterday?"

Anna erased the currency code.

“A bare number will save. How will I tell hryvnias from euros later?”

> Write the amount on paper. Could Solomiia reconstruct it tomorrow without asking you anything?

“She needs the amount and currency. I’ll split them into fields at the storage boundary and reconstruct the value on read. I’ll test the round trip.”

**In short.** Objects and rows describe the same thing differently, and a translation is needed between them. There are two ways. **Active Record**: the class is a table row, like a Django model. **Data Mapper**: the class knows nothing about the database, and a separate layer translates, as in SQLAlchemy or in the [repository](repository.md) of this book. The first is simpler, the second leaves the class free. The choice depends on how many rules you have.

The examples on this page continue one another: run them from top to bottom. The main ones run on SQLite without third-party libraries; the two blocks with Django and SQLAlchemy at the end need those packages installed.

## The naive attempt: save the object as it is

First the class from the previous chapter, slightly shortened.

```python
import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Money:
    amount: int
    currency: str = "UAH"

    def __add__(self, other):
        return Money(self.amount + other.amount, self.currency)


class RefundRejected(Exception):
    pass


class Payment:
    def __init__(self, id, amount: Money):
        self.id, self.amount = id, amount
        self._refunds: list[Money] = []

    @property
    def refunded(self):
        return sum(self._refunds, Money(0))

    @property
    def status(self):
        if not self._refunds:
            return "succeeded"
        return "refunded" if self.refunded == self.amount else "partly_refunded"

    def refund(self, amount: Money):
        if self.refunded + amount > self.amount:
            raise RefundRejected(f"still refundable: {self.amount.amount - self.refunded.amount}")
        self._refunds.append(amount)


def connect():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
        CREATE TABLE payments (
            id       INTEGER PRIMARY KEY,
            amount   INTEGER NOT NULL CHECK (amount > 0),
            currency TEXT NOT NULL,
            status   TEXT NOT NULL,
            version  INTEGER NOT NULL DEFAULT 1
        ) STRICT;
        CREATE TABLE refunds (
            id         INTEGER PRIMARY KEY,
            payment_id INTEGER NOT NULL REFERENCES payments (id) ON DELETE CASCADE,
            amount     INTEGER NOT NULL CHECK (amount > 0)
        ) STRICT;
    """)
    return db


db = connect()
payment = Payment(1, Money(155))
try:
    db.execute("INSERT INTO payments (id, amount, currency, status) VALUES (?, ?, ?, ?)",
               (payment.id, payment.amount, "UAH", payment.status))
except sqlite3.Error as error:
    print(type(error).__name__ + ":", error)
```

```text
ProgrammingError: Error binding parameter 2: type 'Money' is not supported
```

The database accepts numbers and strings, and `Money` is an unknown type for it. And this is only the first of the mismatches.

> 🤔 **Predict first:** compare the class `Payment` and the two tables. What else, besides `Money`, cannot be saved "field to column"?

## Where objects and tables diverge

| In the class | In the database | What the translation does |
|---|---|---|
| the value `Money` | two columns: `amount`, `currency` | splits into columns and puts back together |
| the payment holds a list of refunds | a refund holds `payment_id` | reverses the direction of the reference |
| the status is computed | the status is stored for queries and reports | writes the computed value |
| two objects are different even with equal fields | there is one row, identified by its key | makes sure one row does not become two objects unaware of each other |
| `payment.order` would be handy | `order_id` and a separate query | either loads at once or leaves the number; silent loading gives [a hundred queries instead of one](cqrs_and_events.md) |

The literature calls it the object-relational impedance mismatch. You need not remember the name; it is enough to know that there are several mismatches and someone has to translate each.

## Step 1. A translator by hand

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Service["the service"] --> Payment["Payment<br>rules, no SQL"]
    Service --> Mapper["PaymentMapper<br>translation"]
    Mapper -->|"load / save"| Payment
    Mapper --> T1[("payments")]
    Mapper --> T2[("refunds")]

    class Service step
    class Payment warning
    class Mapper decision
    class T1,T2 success
```

```python
class PaymentMapper:
    def __init__(self, db):
        self.db = db

    def add(self, payment):
        with self.db:
            self.db.execute("INSERT INTO payments (id, amount, currency, status) VALUES (?, ?, ?, ?)",
                            (payment.id, payment.amount.amount, payment.amount.currency, payment.status))
        payment._version, payment._saved = 1, 0

    def load(self, payment_id):
        amount, currency, version = self.db.execute(
            "SELECT amount, currency, version FROM payments WHERE id = ?", (payment_id,)).fetchone()
        payment = Payment(payment_id, Money(amount, currency))
        rows = self.db.execute("SELECT amount FROM refunds WHERE payment_id = ? ORDER BY id", (payment_id,))
        payment._refunds = [Money(row[0], currency) for row in rows]
        payment._version, payment._saved = version, len(payment._refunds)
        return payment

    def save(self, payment):
        with self.db:                           # one transaction for the whole aggregate
            self.db.execute("UPDATE payments SET status = ? WHERE id = ?", (payment.status, payment.id))
            for refund in payment._refunds[payment._saved:]:
                self.db.execute("INSERT INTO refunds (payment_id, amount) VALUES (?, ?)",
                                (payment.id, refund.amount))
        payment._saved = len(payment._refunds)


mapper = PaymentMapper(db)
mapper.add(payment)

loaded = mapper.load(1)
loaded.refund(Money(80))
mapper.save(loaded)

print(db.execute("SELECT id, amount, currency, status FROM payments").fetchall())
print(db.execute("SELECT payment_id, amount FROM refunds").fetchall())
print(mapper.load(1).refunded, mapper.load(1).status)
```

```text
[(1, 155, 'UAH', 'partly_refunded')]
[(1, 80)]
Money(amount=80, currency='UAH') partly_refunded
```

All three mismatches are translated in one place: `Money` became two columns, the list became rows with `payment_id`, and the computed status is written for reports. The class `Payment` did not change by a line and is still tested without a database. Martin Fowler describes this role as follows: a Data Mapper is "a layer of mappers that moves data between objects and a database while keeping them independent of each other and the mapper itself" ([catalogue](https://martinfowler.com/eaaCatalog/dataMapper.html)). The [repository](repository.md) of this book is the same translator, given the interface of a collection.

## Step 2. One row, two objects

A question was left in the previous chapter: two operators refund money from one payment at the same time. The rule is in the class. Let us check.

> 🤔 **Predict first:** 80 has already been refunded from the payment of 155. Iryna and the bot load it at the same time, and each refunds 50 more. How much will be refunded?

```python
iryna, bot = mapper.load(1), mapper.load(1)
print(iryna is bot, iryna.refunded == bot.refunded)

iryna.refund(Money(50))                         # in Iryna's copy: 80 + 50 = 130, allowed
bot.refund(Money(50))                           # in the bot's copy: 130 too, allowed
mapper.save(iryna)
mapper.save(bot)

print(db.execute("SELECT sum(amount) FROM refunds WHERE payment_id = 1").fetchone(), "of 155")
```

```text
False True
(180,) of 155
```

180 refunded out of 155, although each object honestly followed the rule. The rule was true in each *copy*, and there were two copies. This is called a **lost update**. The database did not stop it, because a rule about several rows cannot be written as a `CHECK`.

The remedy has long been known: a **version number** of the row. When saving, the translator tells the database "update if the version is still the one I read".

```python
class StaleObject(Exception):
    pass


class VersionedMapper(PaymentMapper):
    def save(self, payment):
        with self.db:
            changed = self.db.execute(
                "UPDATE payments SET status = ?, version = version + 1 WHERE id = ? AND version = ?",
                (payment.status, payment.id, payment._version)).rowcount
            if not changed:                     # someone saved before us
                raise StaleObject(f"payment {payment.id} was changed, read it again")
            for refund in payment._refunds[payment._saved:]:
                self.db.execute("INSERT INTO refunds (payment_id, amount) VALUES (?, ?)",
                                (payment.id, refund.amount))
        payment._version += 1
        payment._saved = len(payment._refunds)


db = connect()
mapper = VersionedMapper(db)
mapper.add(Payment(1, Money(155)))
first = mapper.load(1)
first.refund(Money(80))
mapper.save(first)

iryna, bot = mapper.load(1), mapper.load(1)
iryna.refund(Money(50))
bot.refund(Money(50))
mapper.save(iryna)
try:
    mapper.save(bot)
except StaleObject as error:
    print("StaleObject:", error)

retry = mapper.load(1)                          # the bot reads again and retries
try:
    retry.refund(Money(50))
except RefundRejected as error:
    print("RefundRejected:", error)
print(db.execute("SELECT sum(amount) FROM refunds").fetchone(), db.execute("SELECT version FROM payments").fetchone())
```

```text
StaleObject: payment 1 was changed, read it again
RefundRejected: still refundable: 25
(130,) (3,)
```

The second write was rejected. The bot read the payment again, and now the rule in the class saw the real state: 25 was left, not 75. The class and the database each did their part: the class knows the rule, and the version number guarantees that the rule was checked on fresh data.

## Active Record: the class is the row

The translator cost forty lines for one class. The other way: do not separate. Fowler defines Active Record as "an object that wraps a row in a database table or view, encapsulates the database access, and adds domain logic on that data" ([catalogue](https://martinfowler.com/eaaCatalog/activeRecord.html)). Django models work this way: the fields of the class are the columns, and `save()` is a method of the object itself.

This block requires `pip install django`. The extended example check (`--extended`) verifies the output on Django 6.1.4.

```py
import django
from django.conf import settings

settings.configure(DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
                   INSTALLED_APPS=[])
django.setup()

from django.db import connection, models


class Payment(models.Model):
    amount = models.IntegerField()
    refunded = models.IntegerField(default=0)
    version = models.IntegerField(default=1)

    class Meta:
        app_label = "cafe"
        constraints = [models.CheckConstraint(condition=models.Q(refunded__lte=models.F("amount")),
                                              name="refunded_lte_amount")]

    def refund(self, amount):
        if self.refunded + amount > self.amount:
            raise ValueError(f"still refundable: {self.amount - self.refunded}")
        saved = Payment.objects.filter(pk=self.pk, version=self.version).update(
            refunded=self.refunded + amount, version=self.version + 1)
        if not saved:
            raise RuntimeError("the payment was changed, read it again")


with connection.schema_editor() as editor:
    editor.create_model(Payment)

Payment.objects.create(id=1, amount=155)
iryna, bot = Payment.objects.get(pk=1), Payment.objects.get(pk=1)
print(iryna is bot, iryna == bot)

iryna.refund(100)
try:
    bot.refund(100)
except RuntimeError as error:
    print("RuntimeError:", error)

try:
    Payment.objects.filter(pk=1).update(refunded=500)    # bypassing the method refund
except Exception as error:
    print(type(error).__name__ + ":", error)
print(Payment.objects.values_list("refunded", "version").get(pk=1))
```

```text
False True
RuntimeError: the payment was changed, read it again
IntegrityError: CHECK constraint failed: refunded_lte_amount
(100, 2)
```

What you can see here:

- **There is three times less code**, and no separate translator.
- **The schema had to change to fit the class.** To make the rule a rule about one row, we keep the sum of refunds as a column `refunded`. Then it can be written as a `CheckConstraint`, and the database stops even an `update()` that bypasses the method `refund`.
- **Two reads give two objects** (`is` gives `False`), and Django has no built-in version number, so the version check is written by hand through `filter(...).update(...)`.
- **A test of the method `refund` needs a database**, because the class is the row.

The Django documentation directly advises keeping the logic in the model: "This is a valuable technique for keeping business logic in one place – the model" ([source](https://docs.djangoproject.com/en/6.1/topics/db/models/)).

## SQLAlchemy: a translator out of the box

SQLAlchemy is a Data Mapper you do not have to write yourself. The session remembers the loaded objects, and a version number is switched on with one line. The block needs `pip install sqlalchemy`; the output comes from a run on SQLAlchemy 2.1.10.

```py
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.orm.exc import StaleDataError


class Base(DeclarativeBase):
    pass


class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[int]
    refunded: Mapped[int] = mapped_column(default=0)
    version: Mapped[int] = mapped_column()
    __mapper_args__ = {"version_id_col": version}

    def refund(self, amount):
        if self.refunded + amount > self.amount:
            raise ValueError(f"still refundable: {self.amount - self.refunded}")
        self.refunded += amount


engine = create_engine("sqlite://")
Base.metadata.create_all(engine)
with Session(engine) as session:
    session.add(Payment(id=1, amount=155))
    session.commit()

first, second = Session(engine), Session(engine)
iryna, bot = first.get(Payment, 1), second.get(Payment, 1)
print(first.get(Payment, 1) is iryna, iryna is bot)

iryna.refund(100)
bot.refund(100)
first.commit()
try:
    second.commit()
except StaleDataError as error:
    print("StaleDataError:", error)
```

```text
True False
StaleDataError: UPDATE statement on table 'payments' expected to update 1 row(s); 0 were matched.
```

Within one session the same row is always the same object (the first `True`): it is the [Identity Map](https://martinfowler.com/eaaCatalog/identityMap.html) pattern. Between sessions the objects are different, and here [`version_id_col`](https://docs.sqlalchemy.org/en/21/orm/versioning.html) does its work. In this example the class is described together with the table, as in Django. SQLAlchemy can do it another way too: leave the class plain, like our `Payment`, and describe the mapping separately ([mapping styles](https://docs.sqlalchemy.org/en/21/orm/mapping_styles.html)); [`composite()`](https://docs.sqlalchemy.org/en/21/orm/composites.html) splits values like `Money` into columns.

## How to choose

Fowler himself gave the rule of choice: "If the domain logic is simple and you have a close correspondence between classes and tables, Active Record (160) is the simple way to go. If you have something more complicated, Data Mapper (165) is what you need" ([Patterns of Enterprise Application Architecture, chapter 3](https://ptgmedia.pearsoncmg.com/images/0321127420/samplechapter/fowlerch03.pdf)).

| Sign | Class as a table (Active Record) | Separate class and translator (Data Mapper) |
|---|---|---|
| Rules | about one row; a database constraint can express them | about several objects at once; state transitions |
| Classes and tables | almost coincide | diverge: values, aggregates over several tables |
| Tests of the rules | with a database | without a database, fast |
| Cost | small; with time the logic spreads across models and views | a translation layer that has to be maintained |
| Example | the menu, customers, reference data, most CRUD | payments with refunds, orders with rules |

Both live in one application. The menu and the customers can be Django models or table-shaped SQLAlchemy classes, and the payment a separate class with a translator. Starting with the simpler one is fine: move to a separate class when a rule no longer fits into one row.

## Check your understanding

<details markdown="1">
<summary>Why does the table <code>payments</code> have a column <code>status</code> if the class computes it?</summary>

For queries that do not load objects: "show all refunded payments of the month". The translator writes the computed value on every save, so it does not diverge from the refunds.

</details>

<details markdown="1">
<summary>Why are the version check and the insert of refunds in one transaction?</summary>

Otherwise another write could slip in between them: the version is checked, and the refunds are inserted on stale data. The transaction makes "checked and wrote" one action.

</details>

<details markdown="1">
<summary>In the Django example the rule is both in the method <code>refund</code> and in a <code>CheckConstraint</code>. Which of them stops <code>QuerySet.update()</code>?</summary>

Only the database constraint. `update()` writes straight to the table and calls no model method. So a rule that a constraint can express is worth expressing as a constraint.

</details>

**Change one requirement.** A refund now has a reason: "cold dish", "long wait". What changes in the class `Payment`, what in the table `refunds`, and how many places have to change in `PaymentMapper`?

**What comes next.** The reason for a refund has to be stored somewhere, but the application is already running and the table has data. The chapter on [migrations](schema_evolution.md) shows how to add a column without stopping anyone.

<!-- links -->

## Related pages and links

- **In this book:** [Class design](class_design.md) · [Database design](schema_design.md) · [Repository](repository.md) · [Unit of Work](unit_of_work.md) · [How to change a database schema](schema_evolution.md)
- **Other books:** [Django models in the Django book](https://nikoriak.dev/notes_chat_app/) · [SQLAlchemy in the FastAPI book](https://nikoriak.dev/news_hub/)
- **Documentation:** [constraints in Django models](https://docs.djangoproject.com/en/6.1/ref/models/constraints/) · [a version counter in SQLAlchemy](https://docs.sqlalchemy.org/en/21/orm/versioning.html) · [`sqlite3`](https://docs.python.org/3/library/sqlite3.html)
- **Primary sources:** [Active Record](https://martinfowler.com/eaaCatalog/activeRecord.html) · [Data Mapper](https://martinfowler.com/eaaCatalog/dataMapper.html) · [Identity Map](https://martinfowler.com/eaaCatalog/identityMap.html) · [Repository pattern (Percival, Gregory)](https://www.cosmicpython.com/book/chapter_02_repository.html)
