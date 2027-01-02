---
title: "Міграції бази даних без простою: приклад на Python"
description: "Як змінювати схему бази, коли застосунок працює: міграції як скрипти, розширити – перенести – прибрати, сумісність старого й нового коду. Приклади на SQLite."
---

# Міграції бази даних без простою: приклад на Python

Анна пропонує Соломії відтворити на копії бази давнє перейменування у «Смачно»: стовпець `phone` стане `phone_number`. Анна пише один рядок `ALTER TABLE`, оновлює код і викочує. Сайт уже працює на новій версії, а каса в залі ще хвилину на старій. За цю хвилину три замовлення падають із помилкою. «Я ж змінила і базу, і код», каже Анна. «Одночасно?» питає Максим. «База одна, а версій коду під час викочування завжди дві.»

Анна спробувала прокрутити ту хвилину у зворотному напрямку.

— Спершу код — нового поля ще немає. Спершу база — старого вже немає. Який крок узагалі можна зробити першим?

> Намалюй ту хвилину, коли живі обидві версії. Яке ім’я читає кожна?

— На цю хвилину потрібні обидва. Додам поле, узгоджу записи й перенесу дані. Старе приберу лише після перевірки останнього читача.

**Коротко.** Схема змінюється разом із застосунком, і кожну зміну записують як **міграцію**: маленький скрипт у репозиторії, який застосовують один раз і по порядку. Небезпечну зміну (перейменувати, розділити, видалити) розбивають на кроки, кожен з яких сумісний і зі старим, і з новим кодом: **розширити, перенести, прибрати**.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу. Вони працюють на SQLite; про особливості PostgreSQL є окремий підрозділ.

## Наївна спроба: перейменувати одним рядком

```python
import sqlite3


def fresh():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT) STRICT;
        INSERT INTO customers VALUES (1, 'Олена', '050-111'), (2, 'Тарас', '067-222');
    """)
    return db


def code_v1(db):                                # стара версія: знає лише phone
    db.execute("INSERT INTO customers (name, phone) VALUES ('гість', '000-1')")
    return db.execute("SELECT name, phone FROM customers").fetchall()


def code_v3(db):                                # нова версія: знає лише phone_number
    db.execute("INSERT INTO customers (name, phone_number) VALUES ('гість', '000-3')")
    return db.execute("SELECT name, phone_number FROM customers").fetchall()


def check(db, code):
    try:
        code(db)
        return "працює"
    except sqlite3.Error as error:
        return f"падає ({error})"


db = fresh()
db.execute("ALTER TABLE customers RENAME COLUMN phone TO phone_number")
print("нова версія:", check(db, code_v3))
print("стара версія:", check(db, code_v1))
```

```text
нова версія: працює
стара версія: падає (table customers has no column named phone)
```

Нова версія працює, стара падає. Якщо спершу викотити код, а потім змінити базу, впаде нова. Хоч у якому порядку це робити, є проміжок, коли одна з версій не сумісна зі схемою.

> 🤔 **Як думаєш:** чи існує стан схеми, з яким працюють обидві версії одразу? Як він має виглядати?

## Крок 1. Зміна як скрипт у репозиторії

Спершу про те, як зміни взагалі записують. Команду `ALTER TABLE`, набрану руками на сервері, не видно в історії, її не можна повторити на іншій машині, і ніхто не знає, чи її вже виконано. Міграція розв'язує всі три проблеми: це файл у репозиторії плюс таблиця в базі, яка пам'ятає, що вже застосовано.

```python
MIGRATIONS = [
    ("001_add_phone_number", "ALTER TABLE customers ADD COLUMN phone_number TEXT"),
    ("002_copy_phone", "UPDATE customers SET phone_number = phone WHERE phone_number IS NULL"),
    ("003_drop_phone", "ALTER TABLE customers DROP COLUMN phone"),
]


def migrate(db, upto="999"):
    db.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)")
    applied = {row[0] for row in db.execute("SELECT name FROM schema_migrations")}
    for name, sql in MIGRATIONS:
        if name in applied or name[:3] > upto:
            continue
        with db:                                # зміна й позначка про неї в одній транзакції
            db.execute(sql)
            db.execute("INSERT INTO schema_migrations VALUES (?)", (name,))
        print("застосовано", name)


db = fresh()
migrate(db, upto="001")
migrate(db, upto="001")                         # повторний запуск нічого не робить
print([row[1] for row in db.execute("PRAGMA table_info(customers)")])
```

```text
застосовано 001_add_phone_number
['id', 'name', 'phone', 'phone_number']
```

Саме так працюють [міграції Django](https://docs.djangoproject.com/en/6.1/topics/migrations/) та [Alembic](https://alembic.sqlalchemy.org/en/latest/) для SQLAlchemy: нумеровані файли й таблиця застосованих. Прамод Садаладж і Мартін Фаулер описали цей підхід як еволюційне проєктування баз даних; серед їхніх практик є «All database artifacts are version controlled with application code», а про розмір змін вони пишуть: «The concept of chaining together a sequence of very small changes is much the same for databases as it is for code» ([Evolutionary Database Design](https://martinfowler.com/articles/evodb.html)).

## Крок 2. Розширити, перенести, прибрати

Відповідь на питання вище: так, такий стан є. Це схема, де **обидва стовпці існують одночасно**. Перейменування розкладають на три міграції, а між ними викочують проміжну версію коду, яка пише в обидва стовпці.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    S0["лише phone"] -->|"001 розширити"| S1["phone + phone_number"]
    S1 -->|"002 перенести"| S2["обидва, дані скопійовано"]
    S2 -->|"003 прибрати"| S3["лише phone_number"]

    class S0 step
    class S1,S2 decision
    class S3 success
```

```python
def code_v2(db):                                # проміжна версія: пише в обидва, читає новий або старий
    db.execute("INSERT INTO customers (name, phone, phone_number) VALUES ('гість', '000-2', '000-2')")
    return db.execute("SELECT name, coalesce(phone_number, phone) FROM customers").fetchall()


STATES = [("до змін", "000"), ("після 001", "001"),
          ("після 002", "002"), ("після 003", "003")]
VERSIONS = [("v1", code_v1), ("v2", code_v2), ("v3", code_v3)]

import contextlib
import io

for title, upto in STATES:
    cells = []
    for label, code in VERSIONS:
        db = fresh()
        with contextlib.redirect_stdout(io.StringIO()):
            migrate(db, upto)
        ok = check(db, code) == "працює"
        cells.append(f"{label} {'✓' if ok else '✗'}")
    print(f"{title:<18}", "  ".join(cells))
```

```text
до змін            v1 ✓  v2 ✗  v3 ✗
після 001          v1 ✓  v2 ✓  v3 ✓
після 002          v1 ✓  v2 ✓  v3 ✓
після 003          v1 ✗  v2 ✗  v3 ✓
```

Після міграцій 001 і 002 зі схемою працюють усі три версії. Саме в цьому проміжку викочують спершу v2, потім v3, і жодне викочування не потрапляє в несумісний стан:

| Крок | Що робимо | Які версії коду живі |
|---|---|---|
| 1 | міграція 001: додати `phone_number` | v1 |
| 2 | викотити v2: пише в обидва стовпці | v1 і v2 |
| 3 | міграція 002: скопіювати старі дані | v2 |
| 4 | викотити v3: знає лише `phone_number` | v2 і v3 |
| 5 | міграція 003: видалити `phone` | v3 |

Цей прийом називають **parallel change** або «expand and contract»; Даніло Сато описує три його фази як «expand, migrate, and contract» ([ParallelChange](https://martinfowler.com/bliki/ParallelChange.html)). П'ять кроків замість одного здаються надмірними, але кожен з них безпечний сам по собі, і після кожного можна зупинитися.

## Крок 3. Те, що працює, ще не означає, що дані цілі

> 🤔 **Як думаєш:** у таблиці вище v3 «працює» одразу після міграції 001. Що побачить нова версія, якщо викотити її на цьому кроці, пропустивши копіювання?

```python
db = fresh()
with contextlib.redirect_stdout(io.StringIO()):
    migrate(db, upto="001")
print(code_v3(db))
```

```text
[('Олена', None), ('Тарас', None), ('гість', '000-3')]
```

Помилки немає, а телефони Олени й Тараса для нової версії зникли: вони лежать у старому стовпці. Це гірше за падіння, бо ніхто не помітить одразу. Тому останню міграцію варто захистити перевіркою: вона не видаляє стовпець, поки в ньому є щось не скопійоване.

```python
def drop_phone_safely(db):
    left = db.execute("""SELECT count(*) FROM customers
                         WHERE phone IS NOT NULL AND phone_number IS NOT phone""").fetchone()[0]
    if left:
        raise RuntimeError(f"не скопійовано рядків: {left}")
    db.execute("ALTER TABLE customers DROP COLUMN phone")


db = fresh()
with contextlib.redirect_stdout(io.StringIO()):
    migrate(db, upto="002")
code_v1(db)                                     # десь іще працює стара версія й пише лише в phone
try:
    drop_phone_safely(db)
except RuntimeError as error:
    print("RuntimeError:", error)

db.execute("UPDATE customers SET phone_number = phone WHERE phone_number IS NULL")
drop_phone_safely(db)
print(db.execute("SELECT name, phone_number FROM customers").fetchall())
```

```text
RuntimeError: не скопійовано рядків: 1
[('Олена', '050-111'), ('Тарас', '067-222'), ('гість', '000-1')]
```

Стара версія встигла записати клієнта вже після копіювання, і перевірка це спіймала. Звідси два правила: копіювання повторюють, поки старий код ще десь живий, і перед кожним видаленням перевіряють, що видаляти вже безпечно.

Ще одна пастка тут же. Якби старий стовпець був `NOT NULL`, версія v3, яка в нього не пише, падала б до самого видалення. Тоді перед v3 додають ще один крок розширення: роблять старий стовпець необов'язковим.

## Генератор міграцій бачить різницю, а не намір

Django й Alembic уміють писати міграції самі, порівнюючи класи зі схемою. Навіщо схема змінилася, їм ніхто не каже. Перейменований стовпець у різниці виглядає як «один зник, інший з'явився». Документація Alembic каже прямо: «Changes of column name. Like table name changes, these are detected as a column add/drop pair, which is not at all the same as a name change», і загалом: «It is always necessary to manually review and correct the candidate migrations that autogenerate produces» ([джерело](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)).

Пара «видалити й додати» означає втрачені дані. Тому згенеровану міграцію завжди читають перед тим, як застосувати, так само як зміну в коді. Це стосується й міграцій, які написав [AI-агент](agent_codebase.md).

## PostgreSQL: зміна може бути сумісною і все одно зупинити сайт

На великій таблиці з'являється друга небезпека, якої не видно в SQLite на двох рядках: **блокування**. Поки база змінює таблицю, інші запити до неї чекають. Цей підрозділ спирається на документацію PostgreSQL; на цій сторінці його не запущено.

| Зміна | Як зробити безпечно |
|---|---|
| додати стовпець зі сталим значенням за замовчуванням | швидко на будь-якій таблиці: «making the ALTER TABLE very fast even on large tables» ([ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)) |
| додати індекс | `CREATE INDEX CONCURRENTLY`; звичайний `CREATE INDEX` блокує запис: «Normally PostgreSQL locks the table to be indexed against writes» ([CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html)) |
| будь-який `ALTER TABLE` на навантаженій таблиці | спершу `SET lock_timeout`, щоб зміна відступила, а не тримала чергу ([параметри клієнта](https://www.postgresql.org/docs/current/runtime-config-client.html)) |
| скопіювати дані у великій таблиці | частинами по кілька тисяч рядків, а не одним `UPDATE` |

Перевіряти міграції на такі пастки вміють лінтери: [Squawk](https://squawkhq.com/) для SQL і [django-migration-linter](https://github.com/David-Wobrock/django-migration-linter) для Django. Докладний перелік правил великої команди є в [настанові GitLab](https://docs.gitlab.com/development/migration_style_guide/); це досвід однієї компанії, а не стандарт.

## Правила на щодень

Це практика, яка склалася в командах, а не вимоги документації.

- **Одна зміна на міграцію.** Малу міграцію легко прочитати й легко зупинити на півдорозі.
- **Застосовану міграцію не переписують.** На інших машинах вона вже виконана у старому вигляді; виправлення йде новою міграцією.
- **Зміну схеми й перенесення даних розділяють.** Перша швидка, друге може тривати довго і його доводиться повторювати.
- **Спершу розширюють, наприкінці прибирають.** Видалення завжди останнє й завжди з перевіркою.
- **Перевіряють на копії справжніх даних.** На двох рядках усе швидко й усе вдається.
- **У CI перевіряють, що класи й міграції не розійшлися:** `python manage.py makemigrations --check` у Django, `alembic check` в Alembic.

## Коли це зайве

- Застосунок можна зупинити на хвилину, і версія коду одна. Тоді перейменування одним рядком під час зупинки цілком доречне.
- Проєкт ще не має справжніх даних. Перестворити базу з нуля простіше, ніж берегти сумісність.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому зміну й запис у <code>schema_migrations</code> роблять в одній транзакції?</summary>

Інакше після збою можливі два погані стани: зміну застосовано, а позначки немає (наступний запуск упаде, пробуючи повторити), або позначка є, а зміни немає.

</details>

<details markdown="1">
<summary>Навіщо проміжна версія v2, якщо можна одразу викотити v3 після копіювання?</summary>

Поки v1 ще працює, вона пише лише у старий стовпець. Без v2 немає миті, коли *весь* живий код пише в новий стовпець, тож копіювання ніколи не закінчується.

</details>

<details markdown="1">
<summary>Міграцію 003 вже застосували на сервері, а потім помітили в ній помилку. Виправити файл?</summary>

Ні: на сервері вона позначена як застосована й удруге не запуститься, а на новій машині виконається вже інший текст. Бази розійдуться. Виправлення пишуть міграцією 004.

</details>

**Зміни одну вимогу.** Замість перейменування треба розділити `name` на `first_name` і `last_name`. Які міграції й версії коду потрібні і що робити з іменем «Олена» без прізвища?

**Далі.** Усі чотири розділи мовчки припускали, що база реляційна. Чи завжди це правильний вибір, перевіряє [наступна глава](choose_database.md), уже про технології.

<!-- links -->

## Далі за темою

- **У цій книзі:** [Проєктування бази даних](schema_design.md) · [Класи і таблиці](classes_and_tables.md) · [Події й outbox](domain_events.md) · [Архітектура для AI-агентів: правила в тестах](agent_codebase.md)
- **Інші книги:** [міграції в книзі про Django](https://nikoriak.dev/notes_chat_app/) · [Alembic у книзі про FastAPI](https://nikoriak.dev/news_hub/)
- **Документація:** [міграції Django](https://docs.djangoproject.com/en/6.1/topics/migrations/) · [Alembic](https://alembic.sqlalchemy.org/en/latest/) · [ALTER TABLE (PostgreSQL)](https://www.postgresql.org/docs/current/sql-altertable.html) · [ALTER TABLE (SQLite)](https://www.sqlite.org/lang_altertable.html)
- **Першоджерела:** [Evolutionary Database Design (Sadalage, Fowler)](https://martinfowler.com/articles/evodb.html) · [ParallelChange (Danilo Sato)](https://martinfowler.com/bliki/ParallelChange.html)
