---
title: "Чиста архітектура на Python: шари, порти, адаптери"
description: "Чиста архітектура на прикладі сервісу доставки: чотири кола, правило залежностей, порти й адаптери, той самий код на Python до і після."
---

# Чиста архітектура на Python: шари, порти, адаптери

## Понеділок. Що станеться, якщо я тільки подивлюся? { #preview }

[У суботу Дмитро запропонував Максимові першу роботу після повернення з фронту.](https://nikoriak.dev/news_hub/tutorials/15_cloud/checkpoint/#offer) Три години на перевірку однієї зміни в News Hub. О дев’ятій Максим сів за кухонний стіл. На стіні в рамці усміхався хлопець на сходах «Смачно».

На десяту вони з Анною домовилися зідзвонитися на п’ятнадцять хвилин. У неї якраз закінчувалася ранкова нарада у фонді.

— Я вже, здається, закінчив, — сказав Максим замість привітання. — У тебе як?

— А я вже, здається, спізнилася на твою першу роботу. Покажи хоч, що там було.

Дмитро хотів бачити в адмінці, що станеться із завданням у черзі, **якщо забрати його зараз**. Для прикладу взяли уявну Оленину поїздку. Підписку № 41 вона скасувала, потім оформила нову, № 42. Завдання від старої залишилося в черзі.

— Агент узяв ту саму функцію, яку викликає воркер. Мені подобається. Не розійдуться два правила. Я відкрив старе завдання, побачив «попередня підписка». Перевірив вихідні повідомлення. Порожньо.

— А хто вибрав сорок першу для тесту?

— Агент. Я ж його й попросив написати тести.

— Дай йому ще одне завдання. Хай знайде приклад, де його зміна порушить обіцянку Дмитрові. Код поки заборони змінювати.

За хвилину агент запропонував відкрити чинне завдання. Максим уже потягнувся до мишки.

— Тільки на копії, — додала Анна.

### Два кліки

У цьому скороченому прикладі `decide` підмінено готовою відповіддю, а замість розсилки маємо список. Спробуй передбачити, що в ньому залишиться після перегляду № 42.

```python
def process(job, decide, send):
    result = decide(job)
    if result == "send":
        send(job)
    return result


def preview(job, decide, send):
    return process(job, decide, send)


outbox = []
assert preview("41", lambda job: "old_subscription", outbox.append) == "old_subscription"
assert outbox == []
print(preview("42", lambda job: "send", outbox.append))
print(outbox)
```

```text
send
['42']
```

— Оце я зараз мамі Дмитра автобус прислав? — спитав Максим.

— На щастя, у тебе мама Дмитра сьогодні список.

Він перечитав перший тест.

— Коли надсилати нічого, я перевірив, що нічого й не надіслали. А коли є що, навіть не глянув.

— Можемо скопіювати умови в окрему функцію для сторінки, — запропонувала Анна. — Викинемо відправлення.

— А в середу ти для водія так само хотіла скопіювати тридцять гривень.

Анна відкинулася на спинку стільця.

— Добре. Викличу воркера — ризикую щось надіслати. Скопіюю умови — за місяць адмінка скаже одне, а воркер зробить інше. Де ж мені взяти його відповідь, якщо я не хочу, щоб він узагалі брався до роботи?

На екрані Максим зник. Було чути, як він відсуває стілець.

> Зупинись тут. Які дані треба покласти перед Анною, щоб вона могла назвати причину відмови, навіть коли в неї немає доступу до News Hub?

Максим повернувся з паперовим пакетом.

— У тебе ще є план вокзалу? — засміялася Анна.

— Є. Дивися, я тобі тут під годинником написав номер підписки із завдання. Сорок один. А праворуч, де ти намалювала перон, чинна підписка. Сорок два. Скажи, що робитимеш.

— Пропущу. Це завдання від попередньої підписки.

— А як називається таблиця в Дмитровій базі, з якої я взяв сорок два?

— Звідки я знаю, я тієї бази…

Вона підсунулася ближче до екрана.

— А я вже відповіла. Мені байдуже, де ти взяв ці числа. Дай мені ще номер редакції із завдання й останню редакцію перевізника. Решту я вирішу сама.

Анна намалювала на аркуші дві стрілки. Одну від сторінки перегляду, іншу від воркера. Обидві вели до `decide`.

— І нехай сам воркер надсилає, коли отримає відповідь. Сторінці навіть номера телефону давати не треба.

— Напиши мені, що тобі потрібно від бази.

— Я ж сказала, що не знаю ваших таблиць.

— От і добре.

Вона написала: «Даю читача й рейс. Поверни номер чинної підписки або повідом, що її немає, і дай поточну редакцію рейсу».

### Чия це вимога?

Цю вимогу сформулювала Анна всередині задачі. Це **порт**. Максим може дістати дані з бази чи зі словника, якщо виконає цю домовленість. Така реалізація — **адаптер**. У чистій архітектурі код правила нічого не імпортує з FastAPI, Telegram чи шару бази даних.

Запусти приклад окремо на Python 3.10 або новішому. Для відомого рейсу `read` повертає пару значень. Перевірки виконуються по черзі, тому для старої підписки з давньою редакцією першою причиною буде саме підписка.

```python
from typing import Protocol


class Snapshot(Protocol):
    def read(self, reader: str, trip: int) -> tuple[int | None, int]: ...


def decide(job, active_id, current_revision):
    reader, trip, subscription_id, revision = job
    if active_id is None:
        return "cancelled"
    if active_id != subscription_id:
        return "old_subscription"
    if revision != current_revision:
        return "old_revision"
    return "send"


def preview(job, source: Snapshot):
    reader, trip, _, _ = job
    active_id, revision = source.read(reader, trip)
    return decide(job, active_id, revision)


class Memory:
    def __init__(self):
        self.rows = {("Olena", 17): (42, 3)}

    def read(self, reader, trip):
        return self.rows[reader, trip]


source = Memory()
old = ("Olena", 17, 41, 2)
current = ("Olena", 17, 42, 3)
assert preview(old, source) == "old_subscription"
assert preview(("Olena", 17, 42, 2), source) == "old_revision"
print(preview(current, source))

source.rows["Olena", 17] = (None, 3)
print(preview(current, source))
assert preview(current, source) == "cancelled"
```

```text
send
cancelled
```

— Тут у тебе спочатку «надіслати», потім «скасовано», — сказала Анна. — Що з цього покажеш Дмитрові?

— Обидва. Я спершу хотів написати на кнопці «Буде надіслано». Тепер напишу «Якби перевірили зараз». І поставлю час перевірки.

Перегляд читає стан і повертає рішення. Він не резервує завдання і не дає дозволу на майбутнє. Перед реальною доставкою воркер має знову отримати актуальні дані й викликати те саме правило. У прикладі адаптер лише читає словник. Сам напис `Protocol` не забороняє іншому адаптеру змінювати дані. Цю властивість треба перевіряти окремо.

**Тепер твоя черга.** Після першого перегляду залиш підписку № 42 чинною, але заміни редакцію 3 на 4. Яку причину має побачити Дмитро для завдання з редакцією 3? Як перевірити, що десять переглядів не змінили ані черги, ані списку вихідних повідомлень? Який саме тест неможливо провести на одному словнику?

— Анно, ти ж мала п’ятнадцять хвилин.

— І ще дві маю. Чому ти вчора не сказав, що хвилюєшся?

Максим перевернув пакет.

— Я вчора до другої ночі придумував, як скажу Дімі, що не встигаю. А о десятій сьогодні мало не віддав йому це з помилкою.

— Можна я тепер теж дещо скажу? Якби ти не нагадав про ті тридцять гривень, я б уже мала дві копії правила.

Він узяв ручку.

— Ти що, записуєш?

— Де ти помилилася? Звісно. На звороті в мене ще пів вокзалу вільно.

Об одинадцятій п’ятдесят дві Дмитро отримав приклад, два результати перевірки й коротке пояснення, чому Максим радить відхилити зміну агента. Сторінку в адмінці ще треба було зробити.

*А завтра ти як?* — написав Дмитро.

Максим глянув на календар. На вівторок там нічого не стояло.

*Завтра хочу виспатися. У середу можу з дев’ятої. Спершу покажеш мені, як у вас воркер забирає завдання?*

Він поклав телефон на підвіконня. Зняв із плити каструлю й сів обідати, поки було гаряче.

[Середа в News Hub. Чому Олена побачила те саме виправлення двічі?](https://nikoriak.dev/news_hub/tutorials/15_cloud/checkpoint/#two-workers)

### Старий зошит Анни

Після розмови з Максимом Анна повернулася до звіту фонду. «Чи можу я перевірити суму за договором без диспетчерської системи Ігоря?» Вона згадала, як колись у кафе вперше спробувала відділити правило від програми. Нижче — та давня вправа зі «Смачно».

Ірина просить дрібницю: «Підніми мінімальне замовлення до 150 грн». Анна міняє одне число й хоче його перевірити. Для цього їй потрібні база даних і телефон, на який прийде SMS. Щось тут не так: правило про гроші не має нічого спільного з телефоном.

**Коротко.** Чиста архітектура відділяє правила бізнесу від бази даних, фреймворку й чужих сервісів. Головне правило одне: залежності в коді спрямовані лише всередину. Внутрішній код оголошує інтерфейс (порт), а зовнішній його реалізує (адаптер). Тому правила можна перевірити без бази.

## Проблема: усе в одній функції

Ось як часто виглядає перша версія оформлення замовлення в «Смачно + Таксі»:

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (customer TEXT, total INT, status TEXT)")


def handle_post_order(request_json):           # «контролер» робить усе
    items = request_json["items"]
    total = sum(item["price"] * item["qty"] for item in items)
    if total < 100:                            # бізнес-правило
        return {"status": 400, "error": "мінімальне замовлення 100 грн"}
    if request_json.get("night"):
        total = round(total * 1.2)             # ще одне бізнес-правило
    db.execute("INSERT INTO orders VALUES (?, ?, 'new')",
               (request_json["customer"], total))          # база
    print(f"SMS {request_json['customer']}: прийнято, {total} грн")  # сповіщення
    return {"status": 201, "total": total}


print(handle_post_order({"customer": "Олена", "items": [{"price": 120, "qty": 1}]}))
```

```text
SMS Олена: прийнято, 120 грн
{'status': 201, 'total': 120}
```

Працює. Тепер спробуй на цьому коді три звичайні прохання.

> 🤔 **Як думаєш:** що доведеться запустити, щоб перевірити лише правило «мінімум 100 грн»? Що станеться з цим правилом, коли замовлення почне приймати ще й Telegram-бот?

- щоб перевірити правило «мінімум 100 грн», тест мусить створювати базу й ловити SMS;
- Telegram-бот, який теж оформлює замовлення, скопіює ці правила — і за місяць вони розійдуться;
- перехід з SQLite на PostgreSQL зачепить функцію, в якій живуть правила про гроші.

Причина одна: **бізнес-правила змішані з деталями** — веб, база, SMS.

> 🤔 **Як думаєш:** подивися ще раз на рядки функції. Хто просить змінити кожен із них: Ірина чи той, хто міняє базу? Які рядки мали б сенс, навіть якби програми не було, а замовлення писали в зошит?

<details markdown="1">
<summary>Перевір себе</summary>

Мінімальна сума й нічна надбавка діяли б і в зошиті. SQL, JSON і SMS без програми зникають. Отже, у функції два різні види коду, і міняються вони з різних причин.

</details>

## Чотири кола

Патерни GoF відповідають на питання «як влаштувати кілька класів». Але спершу треба відповісти на більше питання: **де в програмі живе кожен клас і від кого йому дозволено залежати**. Без цієї відповіді навіть ідеальна Strategy опиниться в обробнику HTTP-запиту поруч із SQL — і її не вдасться ні протестувати, ні перенести.

Роберт Мартін («дядько Боб») у книзі *Clean Architecture* (2017) звів разом ідеї гексагональної архітектури (Алістер Кокберн, «порти й адаптери»), «цибулевої» архітектури (Джеффрі Палермо) та DDD в одну схему — **чисту архітектуру**.

Чиста архітектура розкладає код на концентричні шари. Чим ближче до центру — тим стабільніший і цінніший код, тим менше він знає про зовнішній світ.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph FW ["4 · Фреймворки й драйвери: FastAPI, Django, SQLite, Telegram API"]
        subgraph IA ["3 · Адаптери інтерфейсів: контролери, репозиторії, презентери"]
            subgraph UC ["2 · Сценарії використання: PlaceOrder, CancelOrder"]
                EN["1 · Сутності<br>Order, Money, правила"]
            end
        end
    end

    class EN success
```

| Коло | Що там живе | У «Смачно + Таксі» | Змінюється, коли… |
|---|---|---|---|
| **1. Сутності** (Entities) | бізнес-об'єкти й правила, що діяли б і без програми | `Order`, `Money`, правило «мінімум 100 грн», «нічна надбавка 20%» | змінюється сам бізнес |
| **2. Сценарії використання** (Use Cases) | що *робить* застосунок: послідовність кроків однієї дії користувача | `PlaceOrder`: перевірити → зберегти → сповістити | з'являється нова функція продукту |
| **3. Адаптери інтерфейсів** (Interface Adapters) | перекладачі між форматом сценаріїв і форматом зовнішнього світу | HTTP-контролер, `SqliteOrderRepository`, `SmsNotifier`, презентер JSON | змінюється API, схема бази, формат відповіді |
| **4. Фреймворки й драйвери** (Frameworks & Drivers) | чужий код, який ми лише налаштовуємо | FastAPI, Django ORM, `sqlite3`, бібліотека Telegram | оновлюється бібліотека чи міняємо постачальника |

## Правило залежностей

> 🤔 **Як думаєш:** кола намальовано. Кому з них дозволити знати про інших: чи може `Order` викликати базу? А база знати про `Order`?

Усе тримається на одному правилі:

> **Залежності в коді спрямовані лише всередину.** Внутрішнє коло нічого не знає про зовнішнє: не імпортує його модулі, не згадує його класи, функції чи формати даних.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    F["Фреймворки<br>FastAPI, sqlite3"] --> A["Адаптери<br>контролер, репозиторій"]
    A --> U["Сценарії<br>PlaceOrder"]
    U --> E["Сутності<br>Order"]
    E -. "❌ заборонено" .-> A

    class F step
    class A decision
    class U warning
    class E success
```

`domain/order.py` не робить `import sqlite3` і не робить `from fastapi import ...`. Перевірити це можна буквально — пошуком імпортів (у великих проєктах це автоматизують інструментом `import-linter`).

## Як сценарій кличе базу, якщо не може її імпортувати

Сценарій `PlaceOrder` мусить зберегти замовлення. База — у зовнішньому колі. Як викликати зовнішнє, не залежачи від нього?

> 🤔 **Як думаєш:** імпортувати репозиторій не можна, а зберегти замовлення треба. Хто тоді має описати, **що** вміє репозиторій: той, хто зберігає, чи той, кому потрібне збереження?

**Інверсія залежностей** (буква D в SOLID): внутрішнє коло **саме оголошує інтерфейс**, який йому потрібен, — **порт**. Зовнішнє коло його **реалізує** — **адаптер**. Стрілка виклику йде назовні, а стрілка залежності в коді — всередину.

```mermaid
classDiagram
    direction LR
    class PlaceOrder {
        -OrderRepository repo
        -Notifier notifier
        +execute(customer, items, night) int
    }
    class OrderRepository {
        <<interface>>
        +add(order)
    }
    class Notifier {
        <<interface>>
        +send(customer, text)
    }
    class SqliteOrderRepository {
        +add(order)
    }
    class SmsNotifier {
        +send(customer, text)
    }
    PlaceOrder --> OrderRepository : порт
    PlaceOrder --> Notifier : порт
    OrderRepository <|.. SqliteOrderRepository : адаптер
    Notifier <|.. SmsNotifier : адаптер
```

`PlaceOrder` і обидва інтерфейси лежать у внутрішньому колі. `SqliteOrderRepository` і `SmsNotifier` — у зовнішньому, і вони дивляться (стрілкою реалізації) **всередину**.

Під час роботи запит перетинає межі так:

```mermaid
sequenceDiagram
    actor К as Клієнт
    participant C as Контролер<br>адаптер
    participant U as PlaceOrder<br>сценарій
    participant O as Order<br>сутність
    participant R as SqliteOrderRepository<br>адаптер
    participant N as SmsNotifier<br>адаптер
    К->>C: POST /orders JSON
    C->>U: execute("Олена", items, night=True)
    U->>O: Order(...)
    O-->>U: замовлення, правила перевірені
    U->>R: add(order) через порт
    U->>N: send("Олена", ...) через порт
    U-->>C: 432
    C-->>К: 201 {"total": 432}
```

## Той самий код — по шарах

Нижче той самий сценарій, розкладений по колах. У проєкті це були б окремі пакети (їх покажемо [нижче](#packages)); тут — один файл, щоб його можна було запустити.

```python
# ───────── 1. Сутності: domain/ ─────────────────────────────────────
from dataclasses import dataclass
from typing import Protocol


class DomainError(Exception):
    pass


@dataclass(frozen=True)
class Item:
    dish: str
    price: int
    qty: int = 1


@dataclass
class Order:
    customer: str
    items: tuple
    night: bool = False
    status: str = "new"

    MIN_TOTAL = 100

    def __post_init__(self):
        if self.subtotal() < self.MIN_TOTAL:
            raise DomainError(f"мінімальне замовлення {self.MIN_TOTAL} грн")

    def subtotal(self):
        return sum(item.price * item.qty for item in self.items)

    def total(self):
        return round(self.subtotal() * 1.2) if self.night else self.subtotal()


# ───────── 2. Сценарії: application/ (+ порти, які їм потрібні) ─────
class OrderRepository(Protocol):
    def add(self, order: Order) -> None: ...


class Notifier(Protocol):
    def send(self, customer: str, text: str) -> None: ...


class PlaceOrder:
    def __init__(self, repo: OrderRepository, notifier: Notifier):
        self.repo, self.notifier = repo, notifier

    def execute(self, customer, items, night=False):
        order = Order(customer, tuple(Item(**i) for i in items), night)
        self.repo.add(order)
        self.notifier.send(customer, f"прийнято, {order.total()} грн")
        return order.total()


# ───────── 3. Адаптери: adapters/ ───────────────────────────────────
import sqlite3


class SqliteOrderRepository:
    def __init__(self, connection):
        self.db = connection
        self.db.execute("CREATE TABLE IF NOT EXISTS orders (customer, total, status)")

    def add(self, order):
        self.db.execute("INSERT INTO orders VALUES (?, ?, ?)",
                        (order.customer, order.total(), order.status))


class SmsNotifier:
    def send(self, customer, text):
        print(f"SMS {customer}: {text}")


def post_order_controller(request_json, use_case):   # HTTP → сценарій → HTTP
    try:
        total = use_case.execute(request_json["customer"], request_json["items"],
                                 request_json.get("night", False))
        return {"status": 201, "total": total}
    except DomainError as error:
        return {"status": 400, "error": str(error)}


# ───────── 4. Збирання (composition root): main.py ──────────────────
use_case = PlaceOrder(SqliteOrderRepository(sqlite3.connect(":memory:")), SmsNotifier())
print(post_order_controller({"customer": "Олена", "night": True,
                             "items": [{"dish": "борщ", "price": 120, "qty": 3}]}, use_case))
print(post_order_controller({"customer": "Тарас",
                             "items": [{"dish": "узвар", "price": 35}]}, use_case))
```

```text
SMS Олена: прийнято, 432 грн
{'status': 201, 'total': 432}
{'status': 400, 'error': 'мінімальне замовлення 100 грн'}
```

> 🤔 **Як думаєш:** у першій версії перевірка правила вимагала бази й SMS. Що тепер треба підставити замість них, щоб протестувати нічну надбавку?

Тепер бізнес-правила перевіряються **без бази, без HTTP і без SMS** — підставляємо в порти прості фейки ([Тестування з pytest](https://nikoriak.dev/python-fundamentals/04_program/09_pytest/)):

```python
from dataclasses import dataclass


class DomainError(Exception):
    pass


@dataclass
class Order:
    customer: str
    subtotal: int
    night: bool = False

    def __post_init__(self):
        if self.subtotal < 100:
            raise DomainError("мінімальне замовлення 100 грн")

    def total(self):
        return round(self.subtotal * 1.2) if self.night else self.subtotal


class PlaceOrder:
    def __init__(self, repo, notifier):
        self.repo, self.notifier = repo, notifier

    def execute(self, customer, subtotal, night=False):
        order = Order(customer, subtotal, night)
        self.repo.add(order)
        self.notifier.send(customer, f"прийнято, {order.total()} грн")
        return order.total()


class FakeRepo:                         # адаптер для тестів: список у пам'яті
    def __init__(self):
        self.saved = []

    def add(self, order):
        self.saved.append(order)


class FakeNotifier:
    def __init__(self):
        self.sent = []

    def send(self, customer, text):
        self.sent.append((customer, text))


def test_night_surcharge():
    repo, notifier = FakeRepo(), FakeNotifier()
    assert PlaceOrder(repo, notifier).execute("Олена", 360, night=True) == 432
    assert len(repo.saved) == 1
    assert notifier.sent == [("Олена", "прийнято, 432 грн")]


def test_minimum_rejected_and_nothing_saved():
    repo = FakeRepo()
    try:
        PlaceOrder(repo, FakeNotifier()).execute("Тарас", 35)
    except DomainError:
        pass
    assert repo.saved == []


test_night_surcharge()
test_minimum_rejected_and_nothing_saved()
print("тести сценарію пройшли — без бази й без мережі")
```

```text
тести сценарію пройшли — без бази й без мережі
```

## Шари як пакети (діаграма пакетів UML) { #packages }

У реальному проєкті кола — це пакети. Стрілки на діаграмі пакетів — дозволені `import`:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    M["main.py<br>збирає все разом"]
    API["adapters/api.py<br>FastAPI-маршрути"]
    DB["adapters/sqlite_repo.py"]
    SMS["adapters/sms.py"]
    APP["application/<br>place_order.py, ports.py"]
    DOM["domain/<br>order.py, money.py"]
    M --> API
    M --> DB
    M --> SMS
    API --> APP
    DB --> APP
    SMS --> APP
    DB --> DOM
    APP --> DOM

    class M step
    class API,DB,SMS decision
    class APP warning
    class DOM success
```

```text
smachno_taxi/
├── domain/              # 1 · сутності: чистий Python, жодних import фреймворків
│   ├── order.py
│   └── money.py
├── application/         # 2 · сценарії + порти (Protocol / ABC)
│   ├── ports.py
│   └── place_order.py
├── adapters/            # 3 · реалізації портів і вхідні адаптери
│   ├── api.py           #     FastAPI-маршрути → виклик сценарію
│   ├── sqlite_repo.py
│   └── sms.py
└── main.py              # 4 · composition root: створює адаптери й передає в сценарії
```

Єдине місце, яке знає **все**, — `main.py` (**composition root**). Саме там конкретні адаптери підставляються в порти. У FastAPI цю роль часто грає `Depends(...)`, у Django — `settings.py` і `apps.py`.

## Межа між шарами: що через неї передають

Через межу йдуть **прості дані**, а не об'єкти фреймворку. Сценарій отримує `customer: str` і список словників, а не `fastapi.Request`; повертає число чи `dataclass`, а не `JSONResponse`. Інакше внутрішнє коло почне залежати від зовнішнього через «чужі» типи — правило залежностей порушене, хоч `import` і нема.

| Через межу передаємо | Не передаємо |
|---|---|
| `str`, `int`, `dataclass`, DTO, словник | `Request`, `HttpResponse`, ORM-модель Django, курсор бази |
| доменну помилку `DomainError` | `HTTPException(status_code=400)` |
| інтерфейс-порт | конкретний клас адаптера |

## Де живуть патерни GoF у шарах

Чиста архітектура — каркас; патерни — деталі всередині кожного кола. Тому далі в розділі біля кожного патерну згадуватимемо, в якому шарі він зазвичай з'являється.

| Шар | Типові патерни | Навіщо там |
|---|---|---|
| **Сутності** | State, Strategy, Composite, Value Object, Specification | поведінка й правила бізнесу без I/O |
| **Сценарії** | Command, Template Method, Observer (доменні події), Unit of Work, порти | оркестрація кроків однієї дії |
| **Адаптери** | Adapter, Repository, Facade, Proxy (кеш), Decorator (повтори, логування), Presenter | переклад у світ і зі світу |
| **Збирання** | Factory, Abstract Factory, Builder, Singleton (одна конфігурація) | створення й з'єднання об'єктів |

## Коли чиста архітектура — зайва

Чотири кола — це ціна: більше файлів, інтерфейсів і «перекладу» даних між шарами. Для скрипта на 200 рядків, прототипу на вихідні чи простого CRUD-адмінки в Django вони не окупаються. Мартін і сам радить починати просто й **проводити межі тоді, коли з'являється зміна, від якої треба захиститись**: друга база, другий канал (бот + сайт), складні правила, які треба тестувати окремо.

Мінімальна версія, яка окупається майже завжди: **винести бізнес-правила з обробників у звичайні функції чи класи без імпортів фреймворку**. Це вже половина чистої архітектури.

> **Детальніше:** шари Layers → Service Layer → Repository → Unit of Work розібрано в розділі [«Архітектурні патерни на Python: Repository, DDD, CQRS та інші»](../architecture/index.md).

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Порт <code>OrderRepository</code> лежить поруч зі сценарієм, а не з SQLite. Чому?</summary>

Його визначає той, кому потрібне збереження. Якби порт лежав поруч з адаптером, сценарій імпортував би зовнішнє коло, і правило залежностей було б порушено.

</details>

<details markdown="1">
<summary>Сценарій не імпортує FastAPI, але приймає <code>request</code> і читає <code>request.json()</code>. Чи дотримано правила?</summary>

Ні. Імпорту немає, але сценарій знає форму чужого об'єкта. Telegram-бот не має `request`, тож викликати цей сценарій не зможе.

</details>

<details markdown="1">
<summary>Куди в «Смачно» поставити правило «не більше п'яти замовлень на водія»?</summary>

У сутності: воно діяло б і з зошитом. А звідки взяти кількість замовлень водія, вирішує сценарій через порт.

</details>

**Зміни одну вимогу.** Замовлення тепер приймає ще й Telegram-бот. Які файли з'являться, а які не зміняться зовсім?

**Далі.** Стрілки на цих схемах мають точний зміст. Навчімося їх читати: [UML для програміста](uml.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [SOLID принципи на Python простими словами, з прикладами](solid.md) · [Архітектурні патерни на Python: Repository, DDD, CQRS та інші](../architecture/index.md) · [Dependency Injection на Python: Composition Root, приклад](../architecture/composition_root.md)
- **Python Fundamentals:** [Патерн: впровадження залежності і тестовий двійник — SmsGateway](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_dependency_injection/)
- **Notes Chat App (Django):** [Services and Selectors](https://nikoriak.dev/notes_chat_app/06_application_architecture/services_selectors/)
- **News Hub (FastAPI):** [Патерн Repository](https://nikoriak.dev/news_hub/05_databases/repository_pattern/)
- **Документація Python:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol) · [`abc`](https://docs.python.org/3/library/abc.html)
- **Додатково:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
