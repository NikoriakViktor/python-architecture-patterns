---
title: "Active Record чи Data Mapper: Django ORM і SQLAlchemy"
description: "Чи мають класи повторювати таблиці: де об'єкти й рядки розходяться, Data Mapper власноруч на SQLite, втрачене оновлення й номер версії, Django і SQLAlchemy."
---

# Active Record чи Data Mapper: Django ORM і SQLAlchemy

У Анни тепер є [схема бази](schema_design.md) з таблицями `payments` і `refunds` та [клас `Payment`](class_design.md), який сам стежить за правилом повернень. Лишилося зберегти одне в інше. Вона пише `INSERT` і отримує помилку: база не знає, що таке `Money`. «Зроблю поля як у таблиці, і все збережеться», каже Анна. «Збережеться», погоджується Максим. «А правило, яке ми вчора сховали в клас, куди подінеться?»

Анна стерла позначення валюти.

— Залишу тільки число, і запис пройде. Але чи зможу потім відрізнити гривні від євро?

> Запиши суму на папері й попроси Соломію відновити її завтра без усних пояснень.

— Потрібні і величина, і валюта. На межі зі сховищем розкладу їх по полях, а при читанні зберу значення назад. Перевірю подорож в обидва боки.

**Коротко.** Об'єкти й рядки описують те саме по-різному, і між ними потрібен переклад. Є два способи. **Active Record**: клас і є рядком таблиці, як модель Django. **Data Mapper**: клас нічого не знає про базу, а перекладає окремий шар, як у SQLAlchemy чи в [репозиторії](repository.md) з цієї книги. Перший простіший, другий лишає класу свободу. Вибір залежить від того, скільки в тебе правил.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу. Основні працюють на SQLite без сторонніх бібліотек; два блоки з Django і SQLAlchemy наприкінці потребують встановлення цих пакетів.

## Наївна спроба: зберегти об'єкт як є

Спершу клас із попереднього розділу, трохи скорочений.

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
            raise RefundRejected(f"можна повернути ще: {self.amount.amount - self.refunded.amount}")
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

База приймає числа й рядки, а `Money` для неї невідомий тип. І це лише перша з розбіжностей.

> 🤔 **Як думаєш:** порівняй клас `Payment` і дві таблиці. Що ще, крім `Money`, не можна зберегти «поле в стовпець»?

## Де об'єкти й таблиці розходяться

| У класі | У базі | Що робить переклад |
|---|---|---|
| значення `Money` | два стовпці: `amount`, `currency` | розкладає на стовпці й збирає назад |
| платіж тримає список повернень | повернення тримає `payment_id` | розвертає напрямок посилання |
| статус обчислюють | статус зберігають для запитів і звітів | записує обчислене значення |
| два об'єкти різні, навіть з однаковими полями | рядок один, його впізнають за ключем | стежить, щоб один рядок не став двома об'єктами, які не знають один про одного |
| `payment.order` було б зручно | `order_id` і окремий запит | або вантажить одразу, або лишає номер; непомітне довантаження дає [сто запитів замість одного](cqrs_and_events.md) |

У літературі це називають object-relational impedance mismatch. Назву можна не запам'ятовувати; досить знати, що розбіжностей кілька і кожну хтось має перекласти.

## Крок 1. Перекладач власноруч

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Service["сервіс"] --> Payment["Payment<br>правила, без SQL"]
    Service --> Mapper["PaymentMapper<br>переклад"]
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
        with self.db:                           # одна транзакція на весь агрегат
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

Усі три розбіжності перекладено в одному місці: `Money` став двома стовпцями, список став рядками з `payment_id`, обчислений статус записано для звітів. Клас `Payment` не змінився ні на рядок і досі тестується без бази. Мартін Фаулер описує цю роль так: Data Mapper — це «a layer of mappers that moves data between objects and a database while keeping them independent of each other and the mapper itself» ([каталог](https://martinfowler.com/eaaCatalog/dataMapper.html)). [Репозиторій](repository.md) з цієї книги — той самий перекладач, якому дали інтерфейс колекції.

## Крок 2. Один рядок, два об'єкти

У попередньому розділі лишилося питання: двоє операторів одночасно повертають гроші з одного платежу. Правило в класі є. Перевірмо.

> 🤔 **Як думаєш:** з платежу на 155 вже повернуто 80. Ірина й бот одночасно завантажують його і кожен повертає ще по 50. Скільки буде повернуто?

```python
iryna, bot = mapper.load(1), mapper.load(1)
print(iryna is bot, iryna.refunded == bot.refunded)

iryna.refund(Money(50))                         # у копії Ірини: 80 + 50 = 130, можна
bot.refund(Money(50))                           # у копії бота: теж 130, можна
mapper.save(iryna)
mapper.save(bot)

print(db.execute("SELECT sum(amount) FROM refunds WHERE payment_id = 1").fetchone(), "із 155")
```

```text
False True
(180,) із 155
```

Повернено 180 із 155, хоча кожен об'єкт чесно виконав правило. Правило було правдою в кожній *копії*, а копій стало дві. Це називають **втраченим оновленням**. База не зупинила, бо правило про кілька рядків у `CHECK` не записати.

Ліки відомі давно: **номер версії** рядка. Зберігаючи, перекладач каже базі «онови, якщо версія досі та, яку я читав».

```python
class StaleObject(Exception):
    pass


class VersionedMapper(PaymentMapper):
    def save(self, payment):
        with self.db:
            changed = self.db.execute(
                "UPDATE payments SET status = ?, version = version + 1 WHERE id = ? AND version = ?",
                (payment.status, payment.id, payment._version)).rowcount
            if not changed:                     # хтось зберіг раніше за нас
                raise StaleObject(f"платіж {payment.id} змінили, прочитай знову")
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

retry = mapper.load(1)                          # бот читає знову і пробує ще раз
try:
    retry.refund(Money(50))
except RefundRejected as error:
    print("RefundRejected:", error)
print(db.execute("SELECT sum(amount) FROM refunds").fetchone(), db.execute("SELECT version FROM payments").fetchone())
```

```text
StaleObject: платіж 1 змінили, прочитай знову
RefundRejected: можна повернути ще: 25
(130,) (3,)
```

Другий запис відхилено. Бот прочитав платіж знову, і тепер правило в класі побачило справжній стан: лишилося 25, а не 75. Клас і база зробили кожен свою частину: клас знає правило, номер версії гарантує, що правило перевірено на свіжих даних.

## Active Record: клас і є рядком

Перекладач коштував сорок рядків на один клас. Інший шлях: не розділяти. Фаулер визначає Active Record як «an object that wraps a row in a database table or view, encapsulates the database access, and adds domain logic on that data» ([каталог](https://martinfowler.com/eaaCatalog/activeRecord.html)). Так влаштовано моделі Django: поля класу є стовпцями, а `save()` є методом самого об'єкта.

Для цього блоку потрібен `pip install django`. Розширена перевірка прикладів (`--extended`) звіряє вивід на Django 6.1.4.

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
            raise ValueError(f"можна повернути ще: {self.amount - self.refunded}")
        saved = Payment.objects.filter(pk=self.pk, version=self.version).update(
            refunded=self.refunded + amount, version=self.version + 1)
        if not saved:
            raise RuntimeError("платіж змінили, прочитай знову")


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
    Payment.objects.filter(pk=1).update(refunded=500)    # в обхід методу refund
except Exception as error:
    print(type(error).__name__ + ":", error)
print(Payment.objects.values_list("refunded", "version").get(pk=1))
```

```text
False True
RuntimeError: платіж змінили, прочитай знову
IntegrityError: CHECK constraint failed: refunded_lte_amount
(100, 2)
```

Що тут видно:

- **Коду втричі менше**, і окремого перекладача немає.
- **Схему довелося змінити під клас.** Щоб правило стало правилом про один рядок, суму повернень тримаємо стовпцем `refunded`. Тоді його можна записати як `CheckConstraint`, і база зупиняє навіть `update()`, який метод `refund` оминає.
- **Два читання дають два об'єкти** (`is` дає `False`), а вбудованого номера версії в Django немає, тож перевірку версії написано вручну через `filter(...).update(...)`.
- **Тест методу `refund` потребує бази**, бо клас і є рядком.

Документація Django прямо радить тримати логіку в моделі: «This is a valuable technique for keeping business logic in one place – the model» ([джерело](https://docs.djangoproject.com/en/6.1/topics/db/models/)).

## SQLAlchemy: перекладач із коробки

SQLAlchemy — це Data Mapper, який не треба писати самому. Сесія пам'ятає завантажені об'єкти, а номер версії вмикається одним рядком. Блок потребує `pip install sqlalchemy`; вивід узято із запуску на SQLAlchemy 2.1.10.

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
            raise ValueError(f"можна повернути ще: {self.amount - self.refunded}")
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

У межах однієї сесії той самий рядок завжди є тим самим об'єктом (перше `True`): це патерн [Identity Map](https://martinfowler.com/eaaCatalog/identityMap.html). Між сесіями об'єкти різні, і тут спрацьовує [`version_id_col`](https://docs.sqlalchemy.org/en/21/orm/versioning.html). У цьому прикладі клас описано разом із таблицею, як у Django. SQLAlchemy вміє й інакше: лишити клас звичайним, як наш `Payment`, а відображення описати окремо ([стилі відображення](https://docs.sqlalchemy.org/en/21/orm/mapping_styles.html)); значення на кшталт `Money` розкладає на стовпці [`composite()`](https://docs.sqlalchemy.org/en/21/orm/composites.html).

## Як обрати

Правило вибору дав сам Фаулер: «If the domain logic is simple and you have a close correspondence between classes and tables, Active Record (160) is the simple way to go. If you have something more complicated, Data Mapper (165) is what you need» ([Patterns of Enterprise Application Architecture, розділ 3](https://ptgmedia.pearsoncmg.com/images/0321127420/samplechapter/fowlerch03.pdf)).

| Ознака | Клас як таблиця (Active Record) | Окремий клас і перекладач (Data Mapper) |
|---|---|---|
| Правила | про один рядок; їх можна записати обмеженням бази | про кілька об'єктів одразу; переходи станів |
| Класи й таблиці | майже збігаються | розходяться: значення, агрегати з кількох таблиць |
| Тести правил | з базою | без бази, швидкі |
| Ціна | мала; логіка з часом розтікається по моделях і поданнях | шар перекладу, який треба підтримувати |
| Приклад | меню, клієнти, довідники, більшість CRUD | платежі з поверненнями, замовлення з правилами |

В одному застосунку вживаються обидва. Меню й клієнти можуть бути моделями Django чи таблично описаними класами SQLAlchemy, а платіж — окремим класом із перекладачем. Починати з простішого нормально: переходь до окремого класу тоді, коли правило перестало вміщатися в один рядок.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Навіщо в таблиці <code>payments</code> стовпець <code>status</code>, якщо клас його обчислює?</summary>

Для запитів, які не завантажують об'єкти: «покажи всі повернені платежі за місяць». Перекладач записує обчислене значення під час кожного збереження, тож воно не розходиться з поверненнями.

</details>

<details markdown="1">
<summary>Чому перевірка версії й вставка повернень стоять в одній транзакції?</summary>

Інакше між ними міг би вклинитися інший запис: версію перевірено, повернення вставлено вже на застарілих даних. Транзакція робить «перевірив і записав» однією дією.

</details>

<details markdown="1">
<summary>У прикладі з Django правило стоїть і в методі <code>refund</code>, і в <code>CheckConstraint</code>. Що з них зупинить <code>QuerySet.update()</code>?</summary>

Лише обмеження бази. `update()` пише одразу в таблицю й не викликає жодного методу моделі. Тому правило, яке можна записати обмеженням, варто записати обмеженням.

</details>

**Зміни одну вимогу.** Повернення тепер має причину: «холодна страва», «довго чекали». Що зміниться в класі `Payment`, що в таблиці `refunds` і скільки місць доведеться змінити в `PaymentMapper`?

**Далі.** Причину повернення треба десь зберегти, а застосунок уже працює, і в таблиці є дані. Як додати стовпець і нікого не зупинити, показує розділ про [міграції](schema_evolution.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Проєктування класів](class_design.md) · [Проєктування бази даних](schema_design.md) · [Repository](repository.md) · [Unit of Work](unit_of_work.md) · [Як змінювати схему бази](schema_evolution.md)
- **Інші книги:** [моделі Django в книзі про Django](https://nikoriak.dev/notes_chat_app/) · [SQLAlchemy в книзі про FastAPI](https://nikoriak.dev/news_hub/)
- **Документація:** [обмеження в моделях Django](https://docs.djangoproject.com/en/6.1/ref/models/constraints/) · [номер версії в SQLAlchemy](https://docs.sqlalchemy.org/en/21/orm/versioning.html) · [`sqlite3`](https://docs.python.org/3/library/sqlite3.html)
- **Першоджерела:** [Active Record](https://martinfowler.com/eaaCatalog/activeRecord.html) · [Data Mapper](https://martinfowler.com/eaaCatalog/dataMapper.html) · [Identity Map](https://martinfowler.com/eaaCatalog/identityMap.html) · [Repository pattern (Percival, Gregory)](https://www.cosmicpython.com/book/chapter_02_repository.html)
