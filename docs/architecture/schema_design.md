---
title: "Проєктування бази даних: етапи, нормалізація, приклад"
description: "Як спроєктувати схему бази даних: кожен факт один раз, нормалізація через три збої, ключі, обмеження, гроші цілими числами, індекс. Приклади на SQLite."
---

# Проєктування бази даних: етапи, нормалізація, приклад

Анна дає Соломії копію давньої таблиці з вигаданими іменами. Ірина роками вела замовлення «Смачно» в таблиці: рядок на замовлення, у рядку клієнт, телефон, перелік страв і сума. Анна переносить її в базу як є. Через тиждень Олена змінює номер телефону, і в базі в неї стає два телефони. «Який правильний?» питає Ірина. «Обидва записані однаково впевнено», каже Максим. «База не знає, що це один факт: ми їй цього не сказали.»

Анна знайшла обидва замовлення Олени.

— Перепишу старий номер, і зникне той, за яким учора додзвонилися. Лишу обидва — куди дзвонити сьогодні?

> Постав біля кожного номера питання. Воно про людину зараз чи про конкретну доставку тоді?

— Це два різні факти. Поточний контакт належить клієнтці. Якщо треба знати історію, збережу номер на момент доставки окремо.

**Коротко.** Схему проєктують зі списку фактів про предметну область. Два питання до кожної таблиці: чи кожен факт записано **один раз** і чи кожне правило, обов'язкове для всіх, записано як **обмеження в базі**. Код можна обійти: є другий сервіс, скрипт, ручне виправлення. Обмеження бази обійти не можна.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу. Вони працюють на SQLite з модуля [`sqlite3`](https://docs.python.org/3/library/sqlite3.html); відмінності PostgreSQL зібрано в таблиці наприкінці.

## Наївна спроба: таблиця як у зошиті

```python
import sqlite3

flat = sqlite3.connect(":memory:")
flat.executescript("""
    CREATE TABLE orders_flat (order_id INTEGER, customer TEXT, phone TEXT, items TEXT, total INTEGER);
    INSERT INTO orders_flat VALUES
        (1, 'Олена', '050-111', 'лате, круасан', 155),
        (2, 'Олена', '050-111', 'еспресо, еспресо', 100),
        (3, 'Тарас', '067-222', 'лате', 75);
""")

# 1. Олена змінила телефон; виправили в останньому замовленні
flat.execute("UPDATE orders_flat SET phone = '050-999' WHERE order_id = 2")
print(flat.execute("SELECT DISTINCT customer, phone FROM orders_flat WHERE customer = 'Олена'").fetchall())

# 2. Скільки продано еспресо?
print(flat.execute("SELECT count(*) FROM orders_flat WHERE items LIKE '%еспресо%'").fetchone())

# 3. Замовлення Тараса скасували й видалили
flat.execute("DELETE FROM orders_flat WHERE order_id = 3")
print(flat.execute("SELECT count(*) FROM orders_flat WHERE customer = 'Тарас'").fetchone())
```

```text
[('Олена', '050-111'), ('Олена', '050-999')]
(1,)
(0,)
```

Три запити, три збої:

1. В Олени два телефони. Телефон записано в кожному її замовленні, і виправити «всюди» легко забути.
2. Еспресо продано два, а база каже «один»: вона бачить один рядок тексту, а не дві страви.
3. Разом із замовленням зник Тарас. Його телефон жив лише в цьому рядку.

> 🤔 **Як думаєш:** скільки різних фактів записано в одному рядку цієї таблиці? Спробуй перелічити їх реченнями: «клієнт має…», «замовлення містить…».

## Крок 1. Спершу факти, потім таблиці

Запишімо, що ми знаємо про кафе, простими реченнями. Кожне речення — один вид фактів.

| Факт | Де він живе |
|---|---|
| Клієнт має ім'я і телефон. | `customers` |
| Страва має назву і ціну зараз. | `menu_items` |
| Клієнт зробив замовлення; воно має статус. | `orders` |
| Замовлення містить страву в певній кількості за ціною на той момент. | `order_items` |
| За замовлення надійшов платіж. | `payments` |

Четвертий рядок легко пропустити: слова «позиція замовлення» в розмові ніхто не вживає. Але в цього зв'язку є власні дані (кількість, ціна), тож він стає таблицею.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Customers["customers<br>ім'я, телефон"]
    Orders["orders<br>статус"]
    Items["order_items<br>кількість, ціна тоді"]
    Menu["menu_items<br>назва, ціна зараз"]
    Payments["payments<br>сума, статус"]

    Orders -->|customer_id| Customers
    Items -->|order_id| Orders
    Items -->|menu_item_id| Menu
    Payments -->|order_id| Orders

    class Customers,Menu step
    class Orders warning
    class Items,Payments decision
```

Стрілка йде від таблиці, що зберігає посилання, до таблиці, на яку посилаються. Посилання завжди лежить на боці «багато»: у клієнта багато замовлень, тож `customer_id` стоїть у `orders`.

```python
def connect():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")      # у SQLite зовнішні ключі треба ввімкнути
    return db


SCHEMA = """
    CREATE TABLE customers (
        id    INTEGER PRIMARY KEY,
        name  TEXT NOT NULL,
        phone TEXT NOT NULL UNIQUE
    ) STRICT;
    CREATE TABLE menu_items (
        id    INTEGER PRIMARY KEY,
        name  TEXT NOT NULL UNIQUE,
        price INTEGER NOT NULL CHECK (price > 0)
    ) STRICT;
    CREATE TABLE orders (
        id          INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers (id) ON DELETE RESTRICT,
        status      TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'paid', 'refunded'))
    ) STRICT;
    CREATE TABLE order_items (
        id           INTEGER PRIMARY KEY,
        order_id     INTEGER NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
        menu_item_id INTEGER NOT NULL REFERENCES menu_items (id),
        quantity     INTEGER NOT NULL CHECK (quantity > 0),
        unit_price   INTEGER NOT NULL CHECK (unit_price > 0),
        UNIQUE (order_id, menu_item_id)
    ) STRICT;
    CREATE TABLE payments (
        id       INTEGER PRIMARY KEY,
        order_id INTEGER NOT NULL REFERENCES orders (id),
        amount   INTEGER NOT NULL CHECK (amount > 0),
        status   TEXT NOT NULL CHECK (status IN ('failed', 'succeeded'))
    ) STRICT;
    CREATE UNIQUE INDEX one_successful_payment ON payments (order_id) WHERE status = 'succeeded';
"""
DATA = """
    INSERT INTO customers VALUES (1, 'Олена', '050-111'), (2, 'Тарас', '067-222');
    INSERT INTO menu_items VALUES (1, 'лате', 75), (2, 'круасан', 80), (3, 'еспресо', 50);
    INSERT INTO orders (id, customer_id) VALUES (1, 1), (2, 1), (3, 2);
    INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES
        (1, 1, 1, 75), (1, 2, 1, 80), (2, 3, 2, 50), (3, 1, 1, 75);
"""
db = connect()
db.executescript(SCHEMA + DATA)

db.execute("UPDATE customers SET phone = '050-999' WHERE id = 1")
print(db.execute("SELECT name, phone FROM customers WHERE id = 1").fetchall())

print(db.execute("""SELECT sum(quantity) FROM order_items
                    JOIN menu_items ON menu_items.id = menu_item_id
                    WHERE name = 'еспресо'""").fetchone())

db.execute("DELETE FROM orders WHERE id = 3")
print(db.execute("SELECT name, phone FROM customers WHERE id = 2").fetchall())
print(db.execute("SELECT count(*) FROM order_items WHERE order_id = 3").fetchone())
```

```text
[('Олена', '050-999')]
(2,)
[('Тарас', '067-222')]
(0,)
```

Ті самі три дії, і жодного збою: телефон один, еспресо два, Тарас лишився. Позиції видаленого замовлення зникли разом із ним, бо так сказано в схемі: `ON DELETE CASCADE`. Позиція без замовлення не має сенсу, а клієнт без замовлень має, тому там стоїть `RESTRICT`.

### Як це називається

Те, що ми зробили, називають **нормалізацією**, а три збої на початку — порушеннями трьох **нормальних форм**. Вільям Кент у 1983 році описав їх одним реченням кожну ([стаття](https://www.bkent.net/Doc/simple5.htm)):

| Форма | За Кентом | У кафе |
|---|---|---|
| перша | «First normal form excludes variable repeating fields and groups» | `'еспресо, еспресо'` в одному полі |
| друга | «Second normal form is violated when a non-key field is a fact about a subset of a key» | назва страви, записана в кожній позиції замовлення |
| третя | «Third normal form is violated when a non-key field is a fact about another non-key field» | телефон у замовленні: це факт про клієнта, а не про замовлення |

Назви форм можна забути. Питання за ними одне: **про що цей стовпець?** Якщо не про те, що визначає ключ таблиці, йому місце в іншій таблиці.

## Крок 2. Однакове значення ще не той самий факт

> 🤔 **Як думаєш:** ціна лате є в `menu_items.price` і в `order_items.unit_price`. Це дублювання, яке треба прибрати?

```python
TOTAL = "SELECT sum(quantity * unit_price) FROM order_items WHERE order_id = 1"
print("до зміни ціни:", db.execute(TOTAL).fetchone())

db.execute("UPDATE menu_items SET price = 85 WHERE name = 'лате'")
print("після:", db.execute(TOTAL).fetchone())
print(db.execute("SELECT price FROM menu_items WHERE name = 'лате'").fetchone())
```

```text
до зміни ціни: (155,)
після: (155,)
(85,)
```

Ні, це два різні факти: «лате коштує 85 зараз» і «Олена заплатила за лате 75 тоді». Якби суму замовлення рахували з меню, кожна зміна ціни переписувала б минуле. Правило «кожен факт один раз» стосується фактів, а не чисел, які випадково збіглися.

## Крок 3. Правила, які перевіряє база

Кожне `NOT NULL`, `UNIQUE`, `CHECK` і `REFERENCES` у схемі — це правило предметної області. Спробуймо порушити їх усі.

```python
db.execute("INSERT INTO payments (order_id, amount, status) VALUES (1, 155, 'failed'), (1, 155, 'succeeded')")

attempts = [
    ("замовлення неіснуючого клієнта", "INSERT INTO orders (customer_id) VALUES (999)"),
    ("нуль страв у позиції", "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (2, 1, 0, 85)"),
    ("кількість не вказано", "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (2, 1, NULL, 85)"),
    ("та сама страва вдруге", "INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price) VALUES (2, 3, 1, 50)"),
    ("чужий телефон", "INSERT INTO customers (name, phone) VALUES ('Дмитро', '067-222')"),
    ("вигаданий статус", "UPDATE orders SET status = 'done' WHERE id = 1"),
    ("друга успішна оплата", "INSERT INTO payments (order_id, amount, status) VALUES (1, 155, 'succeeded')"),
    ("ціна словом", "UPDATE menu_items SET price = 'дорого' WHERE id = 1"),
    ("видалити клієнта із замовленнями", "DELETE FROM customers WHERE id = 1"),
]
for title, sql in attempts:
    try:
        db.execute(sql)
        print(f"{title}: прийнято")
    except sqlite3.Error as error:
        print(f"{title}:\n    {error}")
```

```text
замовлення неіснуючого клієнта:
    FOREIGN KEY constraint failed
нуль страв у позиції:
    CHECK constraint failed: quantity > 0
кількість не вказано:
    NOT NULL constraint failed: order_items.quantity
та сама страва вдруге:
    UNIQUE constraint failed: order_items.order_id, order_items.menu_item_id
чужий телефон:
    UNIQUE constraint failed: customers.phone
вигаданий статус:
    CHECK constraint failed: status IN ('new', 'paid', 'refunded')
друга успішна оплата:
    UNIQUE constraint failed: payments.order_id
ціна словом:
    cannot store TEXT value in INTEGER column menu_items.price
видалити клієнта із замовленнями:
    FOREIGN KEY constraint failed
```

Дев'ять спроб, дев'ять відмов, і жодного рядка Python для перевірок. Кілька речей варто помітити:

- **Невдала й успішна оплата пройшли, друга успішна ні.** Це зробив *частковий унікальний індекс*: унікальність діє лише для рядків, де `status = 'succeeded'`. Правило «замовлення оплачують один раз» новачки зазвичай пишуть кодом; база вміє його сама.
- **Ціну словом зупинило `STRICT`.** Без нього SQLite зберіг би текст у числовому стовпці ([STRICT tables](https://www.sqlite.org/stricttables.html)).
- **`NULL` зупинило `NOT NULL`, а не `CHECK`.** Умова `quantity > 0` для `NULL` не є хибною, тож `CHECK` його пропускає. Якщо значення обов'язкове, пиши `NOT NULL`.

### Пастка SQLite: зовнішні ключі вимкнено

```python
forgetful = sqlite3.connect(":memory:")         # без PRAGMA foreign_keys = ON
forgetful.executescript(SCHEMA)
forgetful.execute("INSERT INTO orders (customer_id) VALUES (999)")
print(forgetful.execute("SELECT id, customer_id FROM orders").fetchall())
```

```text
[(1, 999)]
```

Та сама схема прийняла замовлення клієнта, якого не існує. Документація SQLite каже про це прямо: «Foreign key constraints are disabled by default (for backwards compatibility), so must be enabled separately for each database connection» ([джерело](https://www.sqlite.org/foreignkeys.html)). Тому в прикладах цієї книги з'єднання створює одна функція `connect()`. У PostgreSQL зовнішні ключі діють завжди.

### Чого обмеження не вміє

`CHECK` бачить лише один рядок. Правило «сума повернень не перевищує суму платежу» стосується кількох рядків, і записати його в `CHECK` не можна; документація PostgreSQL каже, що база «does not support CHECK constraints that reference table data other than the new or updated row being checked» ([джерело](https://www.postgresql.org/docs/current/ddl-constraints.html)). Такі правила перевіряє код у межах однієї транзакції. Це робота агрегату з [розділу про DDD](ddd_building_blocks.md) і тема [наступного розділу](class_design.md).

| Правило | Чим записати |
|---|---|
| значення обов'язкове | `NOT NULL` |
| правило про один рядок | `CHECK` |
| немає двох однакових | `UNIQUE` або частковий унікальний індекс |
| посилання на наявний рядок | `REFERENCES` + `ON DELETE` |
| правило про кілька рядків | код в одній транзакції (агрегат) |
| правило про зовнішній світ | код застосунку |

## Ключі: `id` і природний ключ разом

**Природний ключ** — це те, за чим річ упізнають у житті: телефон клієнта, назва страви. **Сурогатний ключ** — номер, який не означає нічого, наш `id`. У схемі вище є обидва, і в кожного своя робота:

- на `id` посилаються інші таблиці: він ніколи не змінюється, навіть коли Олена змінює телефон;
- `UNIQUE` на природному ключі не дає завести ту саму річ двічі.

Типова помилка: поставити `id` і вважати, що унікальність забезпечено. Без `UNIQUE (phone)` у базі з'являться дві Олени з різними `id`. Те саме в `order_items`: `id` для посилань плюс `UNIQUE (order_id, menu_item_id)`, щоб та сама страва не стояла в замовленні двома рядками.

## Гроші: цілі числа, а не float

```python
print(db.execute("SELECT 0.1 + 0.2 = 0.3, 10 + 20 = 30").fetchone())
print(db.execute("SELECT 0.1 + 0.2").fetchone())
```

```text
(0, 1)
(0.30000000000000004,)
```

Для бази 0.1 + 0.2 не дорівнює 0.3. Це властивість двійкових дробів, а не помилка SQLite; її документація попереджає: «If you need an exact answer, you should not use binary-64 floating-point values, in SQLite or in any other product» ([джерело](https://www.sqlite.org/floatingpoint.html)). Тому гроші зберігають цілим числом у найменших одиницях, у копійках. У прикладах цієї книги ціни теж цілі, але в гривнях: так числа легше читати. У PostgreSQL є ще точний тип `numeric`, і документація радить саме його: «If you require exact storage and calculations (such as for monetary amounts), use the numeric type instead» ([джерело](https://www.postgresql.org/docs/current/datatype-numeric.html)).

## Індекс: копія під відомий запит

> 🤔 **Як думаєш:** сторінка «Мої замовлення» шукає замовлення за `customer_id`. На цьому стовпці стоїть зовнішній ключ. Чи є на ньому індекс?

```python
PLAN = "EXPLAIN QUERY PLAN SELECT id, status FROM orders WHERE customer_id = 1"
print(db.execute(PLAN).fetchone()[-1])

db.execute("CREATE INDEX orders_by_customer ON orders (customer_id)")
print(db.execute(PLAN).fetchone()[-1])
```

```text
SCAN orders
SEARCH orders USING INDEX orders_by_customer (customer_id=?)
```

`SCAN` означає, що база читає всю таблицю; `SEARCH ... USING INDEX` — що вона йде одразу до потрібних рядків. Зовнішній ключ індексу не створює: його додають окремо, і це стосується й PostgreSQL.

Індекс не безплатний. Маркус Вінанд називає його так: «an index is pure redundancy» ([Use The Index, Luke](https://use-the-index-luke.com/sql/anatomy)): це впорядкована копія частини таблиці, яку база оновлює при кожному записі. Тому індекси не ставлять «про всяк випадок». Початковий набір простий: стовпці зовнішніх ключів, за якими шукаєш, і те, що вже має `UNIQUE`. Решту додають, коли план показав `SCAN` на великій таблиці.

## Картка таблиці

Перед кодом класу заповнюють картку класу, до неї дійдемо в [наступному розділі](class_design.md). Таблиці мають свою картку, і її варто заповнити до `CREATE TABLE`:

| Питання | `order_items` |
|---|---|
| Який факт зберігає рядок? | замовлення містить страву в певній кількості за ціною на той момент |
| За чим рядок упізнати в житті? | замовлення + страва → `UNIQUE (order_id, menu_item_id)` |
| На що посилається? | `orders` (зникає разом із замовленням), `menu_items` |
| Що завжди правда? | кількість і ціна більші за нуль, обидві обов'язкові |
| Якими запитами читають? | усі позиції замовлення → індекс уже є завдяки `UNIQUE` |

## SQLite і PostgreSQL

| | SQLite | PostgreSQL |
|---|---|---|
| Зовнішні ключі | вмикати в кожному з'єднанні | діють завжди |
| Типи стовпців | суворі лише в таблицях `STRICT` | суворі завжди |
| Сурогатний ключ | `INTEGER PRIMARY KEY` | [`GENERATED ALWAYS AS IDENTITY`](https://www.postgresql.org/docs/current/ddl-identity-columns.html) |
| Гроші | ціле число | ціле число або `numeric` |
| Момент часу | текст у форматі ISO 8601 | [`timestamptz`](https://www.postgresql.org/docs/current/datatype-datetime.html) |
| Частковий унікальний індекс | [є](https://www.sqlite.org/partialindex.html) | [є](https://www.postgresql.org/docs/current/indexes-partial.html) |

Про те, чого в PostgreSQL робити не варто (`serial`, `timestamp` без часового поясу, тип `money`), є сторінка спільноти [«Don't Do This»](https://wiki.postgresql.org/wiki/Don%27t_Do_This).

## Коли це зайве

- Дані на один раз: розібрати файл, порахувати, викинути. Пласка таблиця тут доречна.
- Звіти й аналітика. Там дані навмисно зберігають широкими таблицями з повторами, бо їх лише читають. Кент визнавав цю ціну нормалізації: нормальні форми, за його словами, «tend to penalize retrieval».

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>customer_id</code> стоїть в <code>orders</code>, а не список замовлень у <code>customers</code>?</summary>

Список в одному полі — це той самий `'еспресо, еспресо'`: база не може його ні порахувати, ні перевірити. Посилання ставлять на боці «багато», по одному на рядок.

</details>

<details markdown="1">
<summary>Навіщо <code>UNIQUE (phone)</code>, якщо в таблиці вже є <code>id</code>?</summary>

`id` відрізняє рядки, але не людей. Без `UNIQUE` та сама клієнтка з'явиться двічі з різними `id`, і її замовлення розійдуться по двох записах.

</details>

<details markdown="1">
<summary>Перевірка «кількість більша за нуль» є і в класі, і в базі. Це дублювання?</summary>

Це два рубежі з різною роботою. Клас дає зрозумілу помилку рано й тому, хто пише код. База зупиняє всіх інших: скрипт, другий сервіс, ручне виправлення. Якщо обирати один, лишай той, що в базі.

</details>

<details markdown="1">
<summary>Чому суму замовлення не зберегли стовпцем <code>total</code> в <code>orders</code>?</summary>

Її можна порахувати з позицій, тож окремий стовпець був би другим записом того самого факту, і вони могли б розійтися. Якщо рахувати стає повільно, копію додають свідомо й оновлюють у тій самій транзакції.

</details>

**Зміни одну вимогу.** Ірина хоче знижки для постійних клієнтів: у кожного свій відсоток. Який це факт, у якій таблиці він живе і яке обмеження йому потрібне?

**Далі.** Таблиці готові, і перша думка тепер: зробити по класу на кожну. [Наступний розділ](class_design.md) показує, чому правило від цього лишається без господаря.

<!-- links -->

## Далі за темою

- **У цій книзі:** [Проєктування класів: від сценарію до відповідальностей](class_design.md) · [Repository: база за портом](repository.md) · [DDD: сутність, об'єкт-значення, агрегат](ddd_building_blocks.md)
- **Інші книги:** [SQL і pandas у книзі з аналізу даних](https://nikoriak.dev/data-science-visualization/) · [моделі Django](https://nikoriak.dev/notes_chat_app/) · [бази даних у FastAPI](https://nikoriak.dev/news_hub/)
- **Документація:** [обмеження в PostgreSQL](https://www.postgresql.org/docs/current/ddl-constraints.html) · [зовнішні ключі в SQLite](https://www.sqlite.org/foreignkeys.html) · [EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html) · [`sqlite3`](https://docs.python.org/3/library/sqlite3.html)
- **Додатково:** [A Simple Guide to Five Normal Forms (William Kent, 1983)](https://www.bkent.net/Doc/simple5.htm) · [Use The Index, Luke (Markus Winand)](https://use-the-index-luke.com/) · [Don't Do This (PostgreSQL wiki)](https://wiki.postgresql.org/wiki/Don%27t_Do_This)
