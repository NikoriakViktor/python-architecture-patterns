---
title: "Parquet і DuckDB на Python: де тримати дані для звітів"
description: "Де тримати дані для аналітики: події замість поточного стану, файли за днями, Parquet і DuckDB, табличний формат, озеро даних і хмара. Приклади на Python."
---

# Parquet і DuckDB на Python: де тримати дані для звітів

Анна показує Соломії, чому для звітів фонду потрібна окрема копія даних. Вона відтворює на тестовому сервері випадок зі «Смачно». Ірина просить звіт: виторг за тижнями й скільки оплачених замовлень скасували. Анна пише запит до робочої бази. Поки він рахує, каса не може прийняти замовлення. А на друге питання бази відповіді немає взагалі: у рядку стоїть «скасовано», і ніхто не знає, чи було перед цим «оплачено». «Треба озеро даних у хмарі», каже Анна. «Може, й треба», відповідає Максим. «А що ти туди покладеш, якщо історії в тебе немає?»

Анна перенесла обидва рядки на чистий аркуш.

— Зроблю копію, і каса запрацює. Але ж у копії теж написано тільки «скасовано». Звідки в ній візьметься вчорашня оплата?

> Порівняй два замовлення. Одне скасували до оплати, друге після. Який слід відрізнив би їх?

— Копія розв’яже проблему навантаження. Для другого питання треба зберігати події оплати й скасування. Історію, якої не записали, я з копії не відновлю.

**Коротко.** Застосунок питає «який стан зараз», звіт питає «що відбувалося». Для звіту потрібні **події**, які лише додають, і **копія** окремо від робочої бази. Копія росте сходинками: файли за днями, потім колонковий формат Parquet і DuckDB на одній машині, потім табличний формат поверх файлів, і лише тоді хмарна платформа. Кожна сходинка має причину, яку можна назвати.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу. Основні працюють на стандартній бібліотеці; два блоки з DuckDB потребують `pip install duckdb`.

## Наївна спроба: звіт прямо з робочої бази

```python
import pathlib
import sqlite3
import tempfile

home = pathlib.Path(tempfile.mkdtemp())
till = sqlite3.connect(home / "cafe.db", timeout=0)     # каса
till.executescript("""
    CREATE TABLE orders (ref TEXT PRIMARY KEY, total INTEGER NOT NULL, status TEXT NOT NULL) STRICT;
    INSERT INTO orders VALUES ('A-17', 155, 'cancelled'), ('B-04', 150, 'paid'), ('C-01', 225, 'cancelled');
""")

report = sqlite3.connect(home / "cafe.db")              # звіт: інше підключення
rows = report.execute("SELECT status, total FROM orders")
print(next(rows))                                       # звіт прочитав перший рядок і рахує далі

try:
    with till:
        till.execute("INSERT INTO orders VALUES ('D-09', 80, 'paid')")
except sqlite3.OperationalError as error:
    print("каса:", error)

rows.close()                                            # звіт закінчився
print(report.execute("SELECT count(*) FROM orders WHERE status = 'cancelled'").fetchone(), "скасовано; скільки з них були оплачені?")
```

```text
('cancelled', 155)
каса: database is locked
(2,) скасовано; скільки з них були оплачені?
```

Два різні збої.

- **Звіт заважає роботі.** SQLite у звичайному режимі не дає писати, поки хтось читає: «no other thread or process is allowed to write to the database file while one or more SHARED locks are active» ([документація](https://www.sqlite.org/lockingv3.html)). Режим [WAL](https://www.sqlite.org/wal.html) і PostgreSQL це обмеження знімають, але процесор, пам'ять і диск у звіту й каси все одно спільні.
- **Історії немає.** Швидша база тут не допоможе: `UPDATE` стер попередній статус.

> 🤔 **Як думаєш:** що треба було записувати від першого дня, щоб відповісти на друге питання сьогодні? Чи є в застосунку вже щось схоже?

## Крок 1. Події замість стану

Є: таблиця [outbox](domain_events.md). Кожна подія в ній записана один раз і назавжди, у тій самій транзакції, що й зміна.

```python
till.executescript("""
    CREATE TABLE outbox (id INTEGER PRIMARY KEY, day TEXT NOT NULL, ref TEXT NOT NULL,
                         type TEXT NOT NULL, amount INTEGER NOT NULL) STRICT;
    INSERT INTO outbox (day, ref, type, amount) VALUES
        ('2026-12-01', 'A-17', 'paid', 155), ('2026-12-01', 'B-04', 'paid', 150),
        ('2026-12-01', 'A-17', 'cancelled', 155),
        ('2026-12-02', 'C-01', 'placed', 225), ('2026-12-02', 'C-01', 'cancelled', 225),
        ('2026-12-02', 'D-09', 'paid', 80);
""")
print(till.execute("""
    SELECT ref FROM outbox WHERE type = 'cancelled'
    AND ref IN (SELECT ref FROM outbox WHERE type = 'paid')
""").fetchall())
```

```text
[('A-17',)]
```

Відповідь є: скасували два замовлення, оплаченим було одне. Історію не можна дописати заднім числом, тому записувати події варто раніше, ніж з'явиться перший звіт. Поле події, якого немає, теж не з'явиться само: клади в неї те, про що спитають (сума, страва, заклад), і не клади зайвого (телефон, адреса).

## Крок 2. Копія у файлах, по одному на день

Тепер прибираємо звіт із робочої бази: раз на добу вивантажуємо події у файл. Перша думка — дописувати нові рядки в кінець.

> 🤔 **Як думаєш:** нічне завдання впало посередині, і його запустили ще раз. Який виторг покаже звіт?

```python
import csv


def paid_of(day):
    return till.execute("SELECT ref, amount FROM outbox WHERE type = 'paid' AND day = ?", (day,)).fetchall()


def append_export(day):                         # дописати в один файл
    with open(home / "all.csv", "a", newline="") as file:
        csv.writer(file).writerows(paid_of(day))


def daily_export(day):                          # перезаписати файл свого дня
    folder = home / "paid" / f"day={day}"
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "part.csv", "w", newline="") as file:
        csv.writer(file).writerows(paid_of(day))


def revenue(files):
    total = 0
    for path in files:
        with open(path, newline="") as file:
            total += sum(int(amount) for ref, amount in csv.reader(file))
    return total


for export in (append_export, daily_export):
    for day in ("2026-12-01", "2026-12-02", "2026-12-02"):      # останній день запущено двічі
        export(day)

print("дописували:", revenue([home / "all.csv"]))
print("файл на день:", revenue(sorted((home / "paid").glob("*/part.csv"))))
```

```text
дописували: 465
файл на день: 385
```

Правильно 385: 155, 150 і 80. Дописування порахувало останній день двічі. Файл, який належить одному дню, можна перезаписати скільки завгодно разів, і результат той самий. Це та сама **ідемпотентність**, що й в обробника [подій](domain_events.md), а поділ на теки за днями називають **партиціюванням**. Якщо подія запізнилася, перезапускають лише її день.

## Крок 3. Рядки чи стовпці

Звіт за рік читає мільйони рядків, але зазвичай два-три стовпці. CSV зберігає рядок цілим, тож читати доводиться все.

> 🤔 **Як думаєш:** у рядку номер, страва, коментар і ціна. Потрібна лише сума цін. Яку частку байтів доведеться прочитати, якщо кожен стовпець лежатиме окремо?

```python
rows = [(f"N-{n}", "круасан", "подзвонити біля дверей", str(75 + n % 3)) for n in range(10_000)]

with open(home / "rows.csv", "w", newline="", encoding="utf-8") as file:
    csv.writer(file).writerows(rows)
for name, column in zip(("ref", "dish", "comment", "price"), zip(*rows)):      # по файлу на стовпець
    (home / f"{name}.col").write_text("\n".join(column), encoding="utf-8")

by_rows = (home / "rows.csv").stat().st_size
by_columns = (home / "price.col").stat().st_size
print(sum(int(price) for price in (home / "price.col").read_text().split()))
print(f"рядками: {by_rows} байтів, стовпцем: {by_columns} байтів, разів менше: {by_rows // by_columns}")
```

```text
759999
рядками: 688890 байтів, стовпцем: 29999 байтів, разів менше: 22
```

Це і є ідея [Apache Parquet](https://parquet.apache.org/docs/overview/): «an open source, column-oriented data file format designed for efficient data storage and retrieval». У ньому стовпці лежать окремо, стиснуті, з типами й підсумками для кожного шматка. Писати такий файл самому не треба.

### DuckDB: SQL прямо до файлів

DuckDB — це база для аналітики, яка, як і SQLite, живе всередині процесу Python: сервера немає. Вивід узято із запуску на DuckDB 2.0.1.

```py
import csv
import pathlib
import random
import re
import tempfile

import duckdb

random.seed(7)
lake = pathlib.Path(tempfile.mkdtemp())
with open(lake / "sold.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["order_ref", "day", "dish", "quantity", "unit_price", "comment"])
    for n in range(300_000):
        writer.writerow([f"N-{n}", f"2026-12-{n % 20 + 1:02}", random.choice(["latte", "croissant", "cocoa"]),
                         random.randint(1, 3), 75, f"call the door phone {random.randint(1, 9999)}"])

db = duckdb.connect()
db.execute(f"COPY (FROM '{lake}/sold.csv') TO '{lake}/sold' (FORMAT parquet, PARTITION_BY (day))")

csv_size = (lake / "sold.csv").stat().st_size
parquet_size = sum(path.stat().st_size for path in lake.glob("sold/*/*.parquet"))
print(f"CSV {csv_size / 1e6:.0f} MB, Parquet {parquet_size / 1e6:.0f} MB")

REPORT = f"""SELECT dish, sum(quantity * unit_price) FROM '{lake}/sold/*/*.parquet'
             WHERE day = '2026-12-05' GROUP BY dish ORDER BY dish"""
print(db.execute(REPORT).fetchall())

plan = db.execute("EXPLAIN ANALYZE " + REPORT).fetchall()[0][1]
print(re.search(r"Scanning Files: \d+/\d+", plan)[0])
```

```text
CSV 17 MB, Parquet 3 MB
[('cocoa', 753600), ('croissant', 742350), ('latte', 748575)]
Scanning Files: 1/20
```

Файли майже вшестеро менші, а для звіту за один день відкрито один файл із двадцяти: DuckDB зрозумів назви тек `day=…` ([документація](https://duckdb.org/docs/current/data/partitioning/hive_partitioning.html)). Триста тисяч рядків, жодного сервера, і каса нічого не помітила.

Для більшості невеликих компаній тут можна зупинитися. Йти далі варто, коли з'явиться наступний збій.

## Крок 4. Тека файлів ще не таблиця

Ціни за два дні перерахували, і треба замінити два файли. Між першою й другою заміною хтось відкрив звіт.

```python
import json
import os

table = home / "table"
table.mkdir()


def write(name, amount):
    (table / name).write_text(str(amount))


write("day1.csv", 100)
write("day2.csv", 100)
write("day1.csv", 200)                          # перший файл уже новий
print("звіт посередині:", sum(int(path.read_text()) for path in table.glob("*.csv")))
write("day2.csv", 200)                          # другий замінено запізно
```

```text
звіт посередині: 300
```

Було 200, стане 400, а звіт показав 300: числа, якого ніколи не існувало. У бази від цього є транзакція, у теки файлів її немає.

> 🤔 **Як думаєш:** замінити два файли однією дією не можна, а один можна. Як цим скористатися?

```python
def commit(version, files):
    """Нові дані пишемо в нові файли, а потім однією дією переставляємо вказівник."""
    for name, amount in files.items():
        write(name, amount)
    (table / f"v{version}.json").write_text(json.dumps(sorted(files)))
    (table / "tmp").write_text(f"v{version}.json")
    os.replace(table / "tmp", table / "current")        # єдина мить, коли таблиця змінюється


def read(snapshot=None):
    snapshot = snapshot or (table / "current").read_text()
    return sum(int((table / name).read_text()) for name in json.loads((table / snapshot).read_text()))


commit(1, {"day1-a.csv": 100, "day2-a.csv": 100})
write("day1-b.csv", 200)                                # нова версія пишеться…
print("звіт посередині:", read())
commit(2, {"day1-b.csv": 200, "day2-b.csv": 200})
print("після:", read(), "| стара версія:", read("v1.json"))
```

```text
звіт посередині: 200
після: 400 | стара версія: 200
```

Це вже спрощений **табличний формат**: список файлів, що складають таблицю, плюс вказівник, який переставляють однією дією. Так влаштовано [Apache Iceberg](https://iceberg.apache.org/spec/): «All changes to table state create a new metadata file and replace the old metadata with an atomic swap». А стара версія лишилася безкоштовно: це називають подорожжю в часі.

Справжні формати вміють більше: двох авторів одночасно, зміну стовпців, видалення рядків. Найвідоміші — Iceberg і [Delta Lake](https://delta.io/). [DuckLake](https://ducklake.select/) тримає список файлів у звичайній базі SQL, тож для спроби досить SQLite.

```py
import pathlib
import tempfile

import duckdb

home = pathlib.Path(tempfile.mkdtemp())
db = duckdb.connect()
db.execute("INSTALL ducklake; LOAD ducklake; INSTALL sqlite; LOAD sqlite")
db.execute(f"ATTACH 'ducklake:sqlite:{home}/catalog.db' AS lake (DATA_PATH '{home}/files/')")

db.execute("CREATE TABLE lake.sold (dish VARCHAR, revenue INTEGER)")
db.execute("INSERT INTO lake.sold VALUES ('latte', 450), ('croissant', 80)")
before = db.execute("SELECT max(snapshot_id) FROM lake.snapshots()").fetchall()[0][0]
db.execute("UPDATE lake.sold SET revenue = 375 WHERE dish = 'latte'")

print("now: ", db.execute("SELECT sum(revenue) FROM lake.sold").fetchall())
print("then:", db.execute(f"SELECT sum(revenue) FROM lake.sold AT (VERSION => {before})").fetchall())
```

```text
now:  [(455,)]
then: [(530,)]
```

!!! warning "Старі версії пам'ятають усе"
    Те, що ти змінив або видалив, лишається в старих знімках, доки їх не очистять. Тому особисті дані краще взагалі не класти в озеро: замість телефону Олени досить номера клієнта.

## Озеро, сховище, lakehouse: що означають слова

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    App[("робоча база")] -->|"події з outbox"| Raw["сирі файли за днями"]
    Raw -->|"очистити, перевірити"| Table["таблиці Parquet"]
    Table --> Mart["готові підсумки"]
    Mart --> Report["звіт Ірини"]

    class App step
    class Raw warning
    class Table decision
    class Mart,Report success
```

| Слово | Що це | Слабке місце |
|---|---|---|
| **Сховище даних** | окрема база для аналітики з перевіреними таблицями | дані треба підготувати до завантаження |
| **Озеро даних** | файли в дешевому сховищі; за Фаулером, «stores raw data, in whatever form the data source provides» ([DataLake](https://martinfowler.com/bliki/DataLake.html)) | без догляду стає болотом, «data swamp» |
| **Lakehouse** | озеро, де поверх файлів є табличний формат із транзакціями | більше частин, які треба розуміти |

Архітектуру lakehouse описано в [статті 2021 року](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf); серед її авторів люди з Databricks, тобто сторона, що продає таку платформу. Про озеро автори пишуть, що воно «punted the problem of data quality and governance downstream»: якість даних відклали на потім. Це головне, що варто запам'ятати: тека з файлами не стає корисною сама, хтось має знати, що в ній лежить і чи це правда.

## Скільки сходинок потрібно тобі

| Сходинка | Досить, коли | Час іти далі, коли |
|---|---|---|
| 1. запит або [таблиця для читання](cqrs_and_events.md) в робочій базі | звіт швидкий і нікому не заважає | звіти гальмують застосунок |
| 2. Parquet за днями й DuckDB | пише одне завдання, рахує одна машина | пишуть кілька завдань, дані виправляють заднім числом |
| 3. табличний формат у хмарному сховищі файлів | кілька команд читають ті самі таблиці | потрібні права за ролями, багато одночасних запитів |
| 4. керована аналітична платформа | є кому нею займатися і є бюджет | — |

Це практичне правило, а не вимірювання. Засновник MotherDuck Джордан Тігані в статті [«Big Data is Dead»](https://motherduck.com/blog/big-data-is-dead/) доводить, що більшості компаній вистачає однієї машини; пам'ятай, що його компанія продає саме такий підхід.

### Що міняє хмара

- **Місце для файлів.** Ті самі файли Parquet лежать не в теці, а в об'єктному сховищі. Код читання майже не змінюється.
- **Рахунок.** Деякі сервіси, наприклад [Amazon Athena](https://aws.amazon.com/athena/pricing/), беруть гроші за обсяг прочитаних даних. Тоді поділ за днями й стовпці зменшують не лише час, а й рахунок.
- **Вихід.** Відкритий формат файлів дозволяє змінити рушій, не переписуючи дані. Перед вибором спитай, скільки коштує забрати дані назад.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому щоденне завдання перезаписує файл дня, а не дописує рядки?</summary>

Завдання колись упаде, і його запустять ще раз. Перезапис дає той самий результат за будь-якої кількості запусків, а дописування подвоює виторг.

</details>

<details markdown="1">
<summary>Звіт читає копію за вчора. Ірина бачить, що сьогоднішніх замовлень немає. Це помилка?</summary>

Ні, це ціна копії: вона відстає. Для виторгу за тиждень це нормально, для екрана кухні ні. Прийнятне відставання варто назвати до того, як будувати копію, і показувати в звіті час оновлення.

</details>

<details markdown="1">
<summary>Навіщо вивантажувати події з outbox, якщо можна копіювати таблицю <code>orders</code> цілком?</summary>

У копії `orders` немає історії, і звіт прив'язується до внутрішньої схеми: перейменований стовпець ламає його. Подія є навмисним договором: її поля обрали для інших.

</details>

**Зміни одну вимогу.** Замовлення оформили 1 грудня о 23:58, а подія про нього дійшла 2 грудня. У файл якого дня її покласти, і яке завдання доведеться перезапустити?

**Далі.** Де лежать дані, вирішено; як розкласти їх на шари й хто з них джерело правди, показує [«Озеро даних: шари й джерело правди»](data_layers.md). Тепер про те, що стоїть між ними й людиною: спершу [фреймворк](choose_framework.md), потім [фронтенд](choose_frontend.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Яку базу даних обрати](choose_database.md) · [Події й outbox](domain_events.md) · [CQRS: таблиця для читання](cqrs_and_events.md) · [Міграції](schema_evolution.md)
- **Інші книги:** [Data Science і візуалізація: DuckDB, Parquet, дашборди](https://nikoriak.dev/data-science-visualization/)
- **Документація:** [DuckDB у Python](https://duckdb.org/docs/current/clients/python/overview.html) · [Parquet](https://parquet.apache.org/docs/) · [Iceberg](https://iceberg.apache.org/) · [Delta Lake](https://delta.io/) · [DuckLake](https://ducklake.select/docs/stable/) · [маршрутизатор outbox у Debezium](https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html)
- **Додатково:** [DataLake (Fowler)](https://martinfowler.com/bliki/DataLake.html) · [Lakehouse (Armbrust et al., CIDR 2021)](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf)
