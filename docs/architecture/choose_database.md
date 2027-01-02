---
title: "SQL чи NoSQL: яку базу даних обрати для застосунку"
description: "SQL чи NoSQL: як обрати базу даних для застосунку на Python. Реляційна, документна, графова чи векторна, кожну форму даних перевірено на SQLite."
---

# SQL чи NoSQL: яку базу даних обрати для застосунку

У старому листі Ірини Анна знаходить чотири побажання: зберігати замовлення з довільними добавками, бачити продажі за стравами, знати, хто з клієнтів кого запросив, і шукати страви словами «щось тепле й солодке». Анна малює схему з чотирма базами: документна, реляційна, графова, векторна. «Кожна найкраща у своєму», каже вона. «І кожну треба встановити, оновлювати, копіювати й тримати узгодженою з іншими», відповідає Максим. «Які з цих питань одна база не подужає? Ти перевіряла?»

Соломія показала на чотири копії одного прізвища. Анна відклала олівець.

— Чотири побажання, чотири бази. Якщо клієнт змінить ім’я, скільки відповідей доведеться виправити?

> Спробуй відповісти на три перші питання за однією картотекою. На якому запиті справді зупинишся?

— Спершу перевірю запити на одній базі. Для кожної додаткової вимагатиму приклад, де поточна відповідь надто повільна або неточна.

**Коротко.** Базу обирають за **питаннями до даних**, а не за модою і не за майбутнім масштабом. Почни з однієї реляційної бази: вона вміє документи, прості графи й пошук. Другу систему додавай тоді, коли назвав конкретне питання, з яким перша не впоралася, і згоден платити за узгодження двох копій.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу. Вони працюють на SQLite без сторонніх бібліотек; один блок показує запит до графової бази Neo4j.

## Наївна спроба: «схема гнучка, зберігаймо документами»

Документна база зберігає замовлення цілком, одним JSON-документом. Щоб нічого не встановлювати, візьмемо замість неї словник Python: для нашого питання різниці немає.

```python
import json

documents = {
    "A-17": {"customer": "Олена", "items": [{"dish": "лате", "qty": 1, "price": 75, "extras": {"сироп": "карамель"}},
                                      {"dish": "круасан", "qty": 1, "price": 80}]},
    "B-04": {"customer": "Тарас", "items": [{"dish": "лате", "qty": 2, "price": 75}]},
}

# 1. Показати замовлення: одне читання, усе разом
print(json.dumps(documents["A-17"]["items"][0], ensure_ascii=False))

# 2. Страву перейменували в меню; нові замовлення мають нову назву
documents["C-01"] = {"customer": "Марія", "items": [{"dish": "лате класичне", "qty": 3, "price": 75}]}

sold = {}
for order in documents.values():                # прочитати всі документи
    for item in order["items"]:
        sold[item["dish"]] = sold.get(item["dish"], 0) + item["qty"]
print(sold)
```

```text
{"dish": "лате", "qty": 1, "price": 75, "extras": {"сироп": "карамель"}}
{'лате': 3, 'круасан': 1, 'лате класичне': 3}
```

Перше питання документ вирішує ідеально: замовлення читають цілим, і добавки нікому не заважають. На другому він спіткнувся двічі. Щоб порахувати продажі, довелося прочитати *всі* замовлення, а одна страва перетворилася на дві, бо назву скопійовано в кожен документ.

Це не вада конкретного продукту, а властивість форми. Мартін Фаулер пов'язує документні бази з агрегатами: підхід «works really well when data access is aligned with the aggregates», а аналіз продажів «cuts across the aggregate structure» ([AggregateOrientedDatabase](https://martinfowler.com/bliki/AggregateOrientedDatabase.html)).

> 🤔 **Як думаєш:** добавки справді різні для кожної страви, і таблиця з колонкою на кожну добавку була б жахлива. Чи означає це, що від таблиць треба відмовитись?

## Крок 1. Документ усередині таблиці

Постійне кладемо в стовпці, а те, що справді різне, в один JSON-стовпець. SQLite вміє читати JSON у запитах ([JSON functions](https://www.sqlite.org/json1.html)), PostgreSQL має для цього тип [`jsonb`](https://www.postgresql.org/docs/current/datatype-json.html).

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
    CREATE TABLE menu_items (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE) STRICT;
    CREATE TABLE order_items (
        order_ref    TEXT NOT NULL,
        menu_item_id INTEGER NOT NULL REFERENCES menu_items (id),
        quantity     INTEGER NOT NULL CHECK (quantity > 0),
        unit_price   INTEGER NOT NULL,
        extras       TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(extras))
    ) STRICT;
    INSERT INTO menu_items VALUES (1, 'лате'), (2, 'круасан');
    INSERT INTO order_items VALUES
        ('A-17', 1, 1, 75, '{"сироп": "карамель"}'),
        ('A-17', 2, 1, 80, '{}'),
        ('B-04', 1, 2, 75, '{"молоко": "вівсяне"}');
    UPDATE menu_items SET name = 'лате класичне' WHERE id = 1;
    INSERT INTO order_items VALUES ('C-01', 1, 3, 75, '{"молоко": "вівсяне"}');
""")

print(db.execute("""SELECT name, sum(quantity) FROM order_items
                    JOIN menu_items ON menu_items.id = menu_item_id
                    GROUP BY name ORDER BY name""").fetchall())
print(db.execute("""SELECT order_ref, quantity FROM order_items
                    WHERE extras ->> 'молоко' = 'вівсяне'""").fetchall())
```

```text
[('круасан', 1), ('лате класичне', 6)]
[('B-04', 2), ('C-01', 3)]
```

Страва знову одна, шість порцій, і довільні добавки на місці: за ними навіть можна шукати. Два з чотирьох побажань Ірини закрито однією базою.

Межа тут теж є. Якщо за полем із JSON постійно шукають або воно обов'язкове, йому місце в стовпці. І великі документи незручні: документація PostgreSQL нагадує, що «any update acquires a row-level lock on the whole row».

### Коли документна база таки доречна

Коли дані справді живуть самодостатніми документами: їх пишуть і читають цілими, а запитів упоперек майже немає. Чернетки форм, картки товарів від сотні постачальників, події з пристроїв. Документація MongoDB формулює той самий принцип: «data that's accessed together should be stored together». І чесно називає ціну: «MongoDB does not currently enforce foreign key constraints. If you use references, your application must keep related data consistent» ([джерело](https://www.mongodb.com/docs/manual/data-modeling/)).

## Крок 2. «Хто кого запросив»: граф у SQL

Зв'язки між клієнтами — це граф: люди є вузлами, запрошення є ребрами. У таблиці ребро займає один рядок. Запит, який ходить по ребрах, називають рекурсивним: він бере знайдених людей і шукає їхніх знайомих, доки є кого шукати.

```python
db.executescript("""
    CREATE TABLE invited (who TEXT NOT NULL, whom TEXT NOT NULL, PRIMARY KEY (who, whom)) STRICT;
    INSERT INTO invited VALUES
        ('Олена', 'Тарас'), ('Олена', 'Марія'), ('Тарас', 'Дмитро'),
        ('Марія', 'Софія'), ('Софія', 'Дмитро'), ('Дмитро', 'Олена');
""")

REACHED = """
    WITH RECURSIVE reached (person, steps) AS (
        SELECT 'Олена', 0
        UNION
        SELECT whom, steps + 1 FROM reached JOIN invited ON who = person WHERE steps < 3
    )
    SELECT person, min(steps) FROM reached GROUP BY person ORDER BY 2, 1
"""
print(db.execute(REACHED).fetchall())
```

```text
[('Олена', 0), ('Марія', 1), ('Тарас', 1), ('Дмитро', 2), ('Софія', 2)]
```

Шість рядків SQL, і третє побажання теж закрито. Зверни увагу на `steps < 3`: Дмитро запросив Олену, у графі є цикл, і без межі запит ходив би по колу вічно.

> 🤔 **Як думаєш:** а якщо питання не «хто», а «**яким шляхом**»? У мережі з 40 людей кожен запросив чотирьох. Скільки різних шляхів довжиною до семи кроків починається від однієї людини?

```python
db.execute("CREATE TABLE knows (who INTEGER, whom INTEGER, PRIMARY KEY (who, whom))")
db.executemany("INSERT INTO knows VALUES (?, ?)",
               [(person, (person + step) % 40) for person in range(40) for step in (1, 3, 7, 12)])

PATHS = """
    WITH RECURSIVE walk (person, path, steps) AS (
        SELECT 0, '-0-', 0
        UNION ALL
        SELECT whom, path || whom || '-', steps + 1 FROM walk JOIN knows ON who = person
        WHERE steps < ? AND instr(path, '-' || whom || '-') = 0     -- не повертатися туди, де були
    )
    SELECT count(*), count(DISTINCT person) FROM walk
"""
for depth in (1, 3, 5, 7):
    paths, people = db.execute(PATHS, (depth,)).fetchone()
    print(f"глибина {depth}: людей {people:>2}, шляхів {paths}")
```

```text
глибина 1: людей  5, шляхів 5
глибина 3: людей 29, шляхів 85
глибина 5: людей 40, шляхів 1340
глибина 7: людей 40, шляхів 19006
```

Людей лише сорок, а шляхів уже тисячі, і кожен крок множить їх майже на чотири. Поки питання звучить «хто досяжний», SQL справляється. Коли відповіддю стає *сам шлях*, особливо найкоротший, запит перебирає все підряд.

### Та сама задача в графовій базі

Графова база має для цього окрему мову. Ось запит мовою Cypher до того самого маленького графа запрошень: найкоротший ланцюжок від Марії до Олени. Запущено на Neo4j Community 2026.11.0 у Docker.

```cypher
MATCH path = SHORTEST 1 (a:Person {name: "Марія"})-[:INVITED]->+(b:Person {name: "Олена"})
RETURN [person IN nodes(path) | person.name] AS chain;
```

```text
chain
["Марія", "Софія", "Дмитро", "Олена"]
```

Запит описує *малюнок* шляху, а не спосіб його шукати: стрілка з плюсом означає «один або більше кроків», `SHORTEST 1` просить найкоротший ([документація](https://neo4j.com/docs/cypher-manual/current/patterns/shortest-paths/)). Ось що дає графова база застосунку: коротший запис складних маршрутів і готові алгоритми.

Отже, графова база доречна, коли шляхи є **головним** питанням: логістика, шахрайські ланцюжки платежів, залежності між деталями. Для «хто кого запросив» у кафе досить таблиці.

!!! warning "Графові запити в PostgreSQL 19"
    У статтях 2026 року можна прочитати, що PostgreSQL 19 отримав графові запити SQL/PGQ (`GRAPH_TABLE`). Їх справді додали, але 7 вересня 2026 року відкликали до випуску: функція «will not ship in PostgreSQL 19» ([Neon](https://neon.com/postgresql/postgresql-19/sql-pgq-graph-queries), [примітки до випуску](https://www.postgresql.org/docs/19/release-19.html)). Рекурсивні запити працюють, як і раніше.

## Крок 3. «Щось тепле й солодке»: пошук за змістом

Четверте побажання. Звичайний пошук шукає слова, а Олена описує *зміст*.

```python
import math

MENU = {                                        # солодке, тепле, кава
    "какао з маршмелоу": (0.9, 0.9, 0.1),
    "лате": (0.3, 0.9, 0.9),
    "морозиво": (0.9, 0.0, 0.0),
    "гарбузовий суп": (0.1, 0.9, 0.0),
}
wanted = (0.9, 0.8, 0.0)                        # «щось тепле й солодке»


def similarity(a, b):                           # косинус кута: 1 означає той самий напрямок
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


print([dish for dish in MENU if "тепле" in dish])
for dish in sorted(MENU, key=lambda dish: -similarity(MENU[dish], wanted)):
    print(f"{similarity(MENU[dish], wanted):.2f}", dish)
```

```text
[]
1.00 какао з маршмелоу
0.75 морозиво
0.74 гарбузовий суп
0.63 лате
```

Пошук за словом нічого не знайшов, а порівняння векторів поставило какао першим. Тут три числа вписано руками, щоб було видно ідею. У житті вектор на сотні чисел дає модель ембедингів, а решта така сама: знайти найближчі.

Для меню з двохсот страв досить циклу, як тут. Коли векторів багато, потрібен спеціальний індекс. У PostgreSQL його додає розширення [pgvector](https://github.com/pgvector/pgvector), і вектор лежить у тій самій таблиці, що й страва. Окрема векторна база стає питанням тоді, коли pgvector на *твоїх* даних виявився замалим, а це треба виміряти.

## Скільки коштує друга база

> 🤔 **Як думаєш:** Анна все ж ставить окрему пошукову базу. Нову страву пишуть спершу в основну, потім у пошукову. Що побачить клієнт, якщо між двома записами сервер перезапустився?

```python
search_index = {name for (name,) in db.execute("SELECT name FROM menu_items")}     # друга «база»


def add_dish(name, crash=False):
    with db:
        db.execute("INSERT INTO menu_items (name) VALUES (?)", (name,))
    if crash:
        raise ConnectionError("сервер перезапущено")
    search_index.add(name)


try:
    add_dish("какао", crash=True)
except ConnectionError as error:
    print("ConnectionError:", error)

in_menu = {name for (name,) in db.execute("SELECT name FROM menu_items")}
print("є в меню, немає в пошуку:", in_menu - search_index)

search_index = set(in_menu)                     # перебудувати копію з джерела
print("після перебудови:", in_menu - search_index)
```

```text
ConnectionError: сервер перезапущено
є в меню, немає в пошуку: {'какао'}
після перебудови: set()
```

Страва є, але знайти її не можна. Спільної транзакції у двох баз немає, тож такі розбіжності не випадковість, а норма, до якої треба підготуватися. Правило, яке рятує: **одна база є джерелом правди, решта — її копії**, які можна будь-коли перебудувати. Надійно доставляти зміни в копії вміє [outbox](domain_events.md).

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    App["застосунок"] -->|"пише сюди"| Main[("реляційна база<br>джерело правди")]
    Main -->|"події з outbox"| Copies{"копії, які<br>можна перебудувати"}
    Copies --> Search["пошук"]
    Copies --> Graph["граф"]
    Copies --> Cache["кеш"]

    class App step
    class Main success
    class Copies decision
    class Search,Graph,Cache step
```

Фаулер назвав застосунок із кількома сховищами polyglot persistence і одразу попередив про ціну: «Each data storage mechanism introduces a new interface to be learned» ([стаття](https://martinfowler.com/bliki/PolyglotPersistence.html)). Додай до цього резервні копії, оновлення, права доступу й людину, яка знає, що робити о третій ночі.

## Як обрати

Спершу випиши питання до даних, потім шукай їх у таблиці. Вона зібрана з прикладів цієї сторінки й документації; це орієнтир, а не закон.

| Питання до даних | З чого почати | Коли додати окрему систему |
|---|---|---|
| різні зрізи: за стравою, клієнтом, місяцем | реляційна база | звіти почали заважати роботі застосунку |
| правила між кількома таблицями | реляційна база | — |
| довільні поля в частині даних | JSON-стовпець поруч зі звичайними | майже все є самодостатніми документами |
| хто з ким пов'язаний за кілька кроків | рекурсивний запит | відповіддю є сам шлях, графові алгоритми |
| схоже за змістом | цикл, далі pgvector | виміряна межа на власних даних |
| одне значення за ключем, дуже часто | та сама база з індексом | кеш на кшталт [Valkey](https://valkey.io/); дані в ньому можна втратити |

Щоб помилка у виборі не стала вироком, тримай доступ до даних за [репозиторієм](repository.md): сценарії не знатимуть, що стоїть за портом. Повністю сховати різницю він не може. Метод `sales_by_dish()` у реляційній базі є одним запитом, а в документній читанням усього.

### SQLite, PostgreSQL і керована база в хмарі

| | Коли доречно | Що лишається на тобі |
|---|---|---|
| **SQLite** | один сервер або застосунок на пристрої, навчання, тести | копія файлу бази |
| **PostgreSQL на своєму сервері** | кілька процесів пишуть одночасно; є кому доглядати | усе: копії, оновлення, відновлення |
| **Керований PostgreSQL у хмарі** | немає людини, яка доглядатиме базу | схема, індекси, права, рахунок і перевірка, що копія справді відновлюється |

Хмара забирає догляд за сервером, але не рішення цієї сторінки: погано обрана форма даних у хмарі така сама незручна, тільки за неї ще й платять щомісяця.

## Запиши рішення

Через рік ніхто не згадає, чому обрали саме це. Досить п'яти рядків у репозиторії; такий запис називають ADR (architecture decision record).

```markdown
# Рішення 4: одна база PostgreSQL
- **Питання:** продажі за стравами, добавки, запрошення, пошук за змістом
- **Рішення:** таблиці + jsonb для добавок + рекурсивний запит + pgvector
- **Відкинули:** документна, графова й векторна бази: жодне питання їх не вимагає
- **Переглянемо, якщо:** пошук за змістом стане довшим за 200 мс на справжньому меню
```

Останній рядок найцінніший: він каже, яка подія змінить рішення. Поки її немає, друга база не потрібна.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому в прикладі з документами «лате» розпалося на дві страви, а в таблицях ні?</summary>

У документі лежить копія назви, і стара копія не змінюється разом із меню. У таблиці лежить посилання `menu_item_id`, а назва записана один раз. Це правило «кожен факт один раз» із [розділу про схему](schema_design.md).

</details>

<details markdown="1">
<summary>Навіщо в рекурсивному запиті обмеження <code>steps &lt; 3</code>?</summary>

У графі є цикл: Олена → Тарас → Дмитро → Олена. Кількість кроків щоразу інша, тож `UNION` не вважає рядки повторами, і запит не зупинився б сам.

</details>

<details markdown="1">
<summary>Пошукова база впала й втратила всі дані. Наскільки це страшно?</summary>

Якщо вона копія, то неприємно: пошук не працює, доки її не перебудують із основної бази. Якщо в ній було щось, чого більше ніде немає, дані втрачено. Тому правило «джерело правди одне» варто перевірити до аварії.

</details>

**Зміни одну вимогу.** «Смачно» стає мережею з 300 кафе, і кожен заклад пише замовлення цілодобово. Які з питань цієї сторінки зміняться, а які ні? Який рядок ADR спрацює першим?

**Далі.** Один рядок таблиці ми лишили без відповіді: «звіти почали заважати роботі застосунку». З нього починається [розділ про дані для звітів](analytics_data.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Дані для звітів](analytics_data.md) · [Проєктування бази даних](schema_design.md) · [Класи і таблиці](classes_and_tables.md) · [Repository](repository.md) · [Події й outbox](domain_events.md) · [CQRS](cqrs_and_events.md)
- **Інші книги:** [аналіз даних і DuckDB](https://nikoriak.dev/data-science-visualization/) · [PostgreSQL у книзі про Django](https://nikoriak.dev/notes_chat_app/) · [бази даних у FastAPI](https://nikoriak.dev/news_hub/)
- **Документація:** [рекурсивні запити в SQLite](https://www.sqlite.org/lang_with.html) · [і в PostgreSQL](https://www.postgresql.org/docs/current/queries-with.html) · [JSON (PostgreSQL)](https://www.postgresql.org/docs/current/datatype-json.html) · [повнотекстовий пошук](https://www.postgresql.org/docs/current/textsearch.html) · [Cypher](https://neo4j.com/docs/cypher-manual/current/introduction/) · [pgvector](https://github.com/pgvector/pgvector)
- **Додатково:** [AggregateOrientedDatabase (Fowler)](https://martinfowler.com/bliki/AggregateOrientedDatabase.html) · [PolyglotPersistence (Fowler)](https://martinfowler.com/bliki/PolyglotPersistence.html) · [Data modeling (MongoDB)](https://www.mongodb.com/docs/manual/data-modeling/)
