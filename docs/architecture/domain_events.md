---
title: "Domain Events і Outbox на Python: події без втрат"
description: "Domain Events на Python: оплата не залежить від SMS, проста шина повідомлень, таблиця outbox проти втрачених подій і повторна доставка."
---

# Domain Events і Outbox на Python: події без втрат

## Четвер. А що я мала сказати о чверть на десяту? { #correction }

О десятій у «Хлібному кошику» знову запрацював інтернет. У черзі на відправлення стояли два повідомлення для Тараса.

> 09:04 · Машина забере хліб об 11:00.
>
> 09:37 · Машина забере хліб о 12:00.

— Добре, що ми ще нічого не відправили, — сказала Анна. — Соломіє, ти вже йому дзвонила?

— Він мені. За п’ять хвилин дев’ята. Я сказала, що на десяту, як учора домовлялися. А потім ще раз, о чверть на десяту.

— І що ти йому сказала?

— Що на одинадцяту. Він заради нас помінявся змінами з одним із хлопців.

Анна набрала Тараса сама. Поки вона пояснювала, що машина буде аж опівдні, Соломія зняла з дошки аркуш із графіком.

— Оце і є робота для твого агента, — сказала Анна, поклавши слухавку. — Нехай відкине все, крім останнього виправлення. І в черзі порядок, і у звіті один час.

Вона попросила агента спробувати на копії. У журналі лишилося «12:00».

— Анно, а що я мала сказати Тарасові о чверть на десяту?

— Об одинадцятій, звичайно.

— Покажи мені, звідки я це знала.

Анна відкрила журнал. Потім закрила й відкрила знову.

— Марто Петрівно, ви ж чули, як дзвонив перевізник?

— Сьогодні чула. А як ми за місяць сядемо з ними рахувати, скільки разів довелося міняти зміни, я що, маю все пам’ятати?

Анна повернула перший рядок і запустила відправлення в тестову скриньку. Два повідомлення. Прибрала рядок. Одне.

— Мені треба, щоб об одинадцятій машина і приїхала, і не приїхала, — сказала вона нарешті. — Я вже сама не розумію, що хочу зберегти.

> Зупинись тут. Що саме сталося о 09:04, якщо машина тоді ще й не виїхала?

Соломія тримала старий графік над кошиком для паперу.

— Марто Петрівно, цей вам у теку чи назад на дошку?

— У теку. На дошку дай новий.

— Дай мені обидва, — попросила Анна.

На звороті старого аркуша вона написала «Машина приїхала об одинадцятій». Закреслила.

— О дев’ятій нуль чотири перевізник **переніс час на одинадцяту**. Оце й сталося. І за пів години він його ще раз переніс. Соломіє, ти сказала Тарасові все правильно.

— То який аркуш забирати?

— До теки обидва. На дошку останній. А перед тим, як писати Тарасові, ще раз звіримося з чинним графіком. І як ти поміняєш на дошці аркуш, то дзвонити йому вдруге не треба. Я вже додзвонилась.

Анна розгорнула чистий аркуш.

— Знаєте, що мене збило? Я написала «Повідом Тараса». А мала спершу записати, що змінилось. Для журналу це вже достатня причина зробити запис. Для дзвінка ще треба знати, чи він досі потрібен.

«Час забору змінили» — **подія предметної області**. «Повідом Тараса» — **команда**. Коли на одну подію незалежно реагують кілька **обробників**, маємо найпростіший приклад **подієвої архітектури**.

### Спершу вгадай, що залишиться

[У середу Дмитро з Максимом повторили доставку одного виправлення.](unit_of_work.md#olena) Анна ускладнила перевірку. Що буде, коли третя редакція надійде раніше за другу, а тоді надійде ще раз? Чи вистачить перевірки на повтор?

Запусти цей приклад окремо. Це повтор ранку на копії до дзвінка Анни. Один рейс, один отримувач, обидві зміни вже збережено. Уяви, що воркер читає їх із вихідної черги. `current` містить чинний графік. `inbox` імітує скриньку.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class PickupTimeChanged:
    trip: str
    revision: int
    changed_at: str
    time: str


first = PickupTimeChanged("K", 2, "09:04", "11:00")
second = PickupTimeChanged("K", 3, "09:37", "12:00")
current = {"K": second}  # committed schedule
history = {}
inbox = {}


def record(event):
    history[event.trip, event.revision] = (event.changed_at, event.time)


def notify(event):
    if current[event.trip] == event:
        inbox.setdefault((event.trip, event.revision), event.time)


def dispatch(event):
    for handler in (record, notify):
        handler(event)


for item in [second, first, second]:
    dispatch(item)

print(sorted(history.items()))
print(list(inbox.values()))
assert history == {("K", 2): ("09:04", "11:00"), ("K", 3): ("09:37", "12:00")}
assert inbox == {("K", 3): "12:00"}
```

```text
[(('K', 2), ('09:04', '11:00')), (('K', 3), ('09:37', '12:00'))]
['12:00']
```

— А якщо агент поставить перевірку на початку `dispatch`? — спитала Соломія.

— Тоді скринька пройде тест. А ти знову не доведеш, звідки взяла одинадцяту. Дай сюди, я хочу бачити, як упаде перша перевірка.

**Спробуй.** Перенеси умову з `notify` у `dispatch` перед циклом, пропускаючи застарілі редакції. Який запис зник? Поверни умову на місце. Тепер оброби другу редакцію, поки вона чинна, а вже потім зміни графік і оброби третю. Чому тепер у скриньці мають бути два повідомлення?

У вправі виклики послідовні. Для кожної пари «рейс і редакція» текст незмінний. У сервісі зміна графіка й подія потрапляють в одну транзакцію. Перевірка актуальності перед відправленням не усуває проміжку до фактичної доставки. Якщо час змінився в цей проміжок, може знадобитися ще одне повідомлення. Уже отримане відкликати відкатом бази неможливо.

Соломія приколола на дошку новий аркуш. На старому біля одинадцятої було дрібно дописано «Тарас, 9:15».

— Ти чого мовчала, що записала?

— А ти ж мене спитала, що я йому сказала.

Анна посунула їй свій стілець.

— Покажеш, як ти ведеш ці записи? Я завтра хочу спробувати сама.

## Зі старого зошита Анни. Оплата у «Смачно»

У зошиті Анна знайшла давнє запитання Ірини. «Чому гроші залежать від повідомлень?» Тоді в кафе перестав відповідати SMS-сервіс, і слідом зупинилася оплата. Спробуй знайти в цьому прикладі подію й тих, кому вона потрібна.

**Коротко.** Подія предметної області – це факт, який уже стався, наприклад «замовлення оплачено». Головна дія оголошує факт, а наслідки обробляють окремо, тож збій SMS не зупиняє оплату. Щоб подія не зникла, її записують у таблицю `outbox` тією самою транзакцією, а обробник роблять стійким до повторів.

| Картка | |
|---|---|
| **Domain Event** | незмінний об'єкт, що фіксує **факт**, який уже стався: `OrderPaid`, `DriverAssigned` |
| **Команда** | прохання щось зробити: `PayOrder`. Команду можуть відхилити, подію вже ні |
| **Message Bus** | диспетчер: отримує подію і викликає зареєстровані **обробники** (handlers) |
| **Задача** | головна дія не має знати про всі наслідки й падати разом із ними |
| **Споріднений патерн** | [Observer](../behavioral/observer.md), піднятий до рівня застосунку |

Приклади нижче продовжують один одного: запускай їх згори донизу.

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
