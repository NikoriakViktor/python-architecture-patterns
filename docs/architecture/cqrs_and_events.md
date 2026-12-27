---
title: "CQRS на Python: що це, приклад і проблема N+1"
description: "CQRS на Python із SQLite: чому сторінка замовлень робить 101 запит, як прочитати її одним, і коли потрібна окрема таблиця для читання."
---

# CQRS на Python: що це, приклад і проблема N+1

**Коротко.** CQRS розділяє запис і читання. Зміни йдуть через модель із правилами, а сторінка читає дані окремою функцією, одним запитом. Для цього не потрібні ні друга база, ні черга. Окрему таблицю для читання додають лише тоді, коли вимір показав, що запит повільний.

Ірина відкриває сторінку «Замовлення за сьогодні» й чекає. Анна зробила все правильно: взяла замовлення з репозиторію, порахувала суми методом `total()`. «Скільки запитів робить ця сторінка?» питає Максим. Анна думає, що один.

**CQS** (Бертран Меєр): метод або **змінює** стан (команда), або **повертає** дані (запит), але не обидва. **CQRS** (Command-Query Responsibility Segregation, Грег Янг) переносить цю ідею на архітектуру. Шлях запису йде через агрегати, [Unit of Work](unit_of_work.md) і правила. Шлях читання прямий: запит повертає рівно те, що показує сторінка, без об'єктів моделі.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    UI["клієнт"] -- "команда<br>PayOrder" --> W["сервіс → агрегат<br>→ UoW.commit"]
    W --> DB[("сховище")]
    DB --> V["функція читання<br>orders_page()"]
    UI -- "запит<br>мої замовлення" --> V

    class UI step
    class W warning
    class DB decision
    class V success
```

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу.

## Наївна спроба: сторінка з агрегатів

Сто замовлень, у кожному дві позиції. SQLite вміє повідомляти про кожен запит, тож рахуватимемо, а не вгадуватимемо.

```python
import sqlite3
from dataclasses import dataclass

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, status TEXT);
    CREATE TABLE items (order_id INTEGER, dish TEXT, price INTEGER);
""")
for n in range(1, 101):
    db.execute("INSERT INTO orders VALUES (?, ?, 'new')", (n, f"клієнт {n}"))
    db.executemany("INSERT INTO items VALUES (?, ?, ?)", [(n, "борщ", 120), (n, "узвар", 35)])
db.commit()

queries = []
db.set_trace_callback(queries.append)


@dataclass
class Order:                                    # агрегат: потрібен, щоб змінювати замовлення
    id: int
    customer: str
    status: str
    prices: list

    def total(self):
        return sum(self.prices)


class OrderRepository:
    def get(self, id_):
        customer, status = db.execute("SELECT customer, status FROM orders WHERE id = ?", (id_,)).fetchone()
        return self._build(id_, customer, status)

    def list(self):
        return [self._build(*row) for row in db.execute("SELECT id, customer, status FROM orders").fetchall()]

    def _build(self, id_, customer, status):
        prices = [p for (p,) in db.execute("SELECT price FROM items WHERE order_id = ?", (id_,))]
        return Order(id_, customer, status, prices)


page = [(o.id, o.customer, o.total()) for o in OrderRepository().list()]
print(page[0], len(page))
print("запитів:", len(queries))
```

```text
(1, 'клієнт 1', 155) 100
запитів: 101
```

Один запит на список і ще по одному на кожне замовлення. Це відома проблема **N+1**. На сторінці три стовпці, а програма зібрала сто повних агрегатів із правилами, яких ніхто не питав.

> 🤔 **Як думаєш:** чи потрібен сторінці клас `Order`? Що вона робить із ним, окрім читання?

## Рішення: окрема функція для читання

```python
def orders_page(limit=100):                     # запит: нічого не змінює
    return db.execute("""
        SELECT o.id, o.customer, sum(i.price)
        FROM orders o JOIN items i ON i.order_id = o.id
        GROUP BY o.id ORDER BY o.id LIMIT ?""", (limit,)).fetchall()


queries.clear()
fast = orders_page()
print(fast[0], len(fast), "| запитів:", len(queries))
print("той самий результат:", fast == page)
```

```text
(1, 'клієнт 1', 155) 100 | запитів: 1
той самий результат: True
```

Той самий результат одним запитом. Правила лишилися в `Order` і працюють там, де замовлення змінюють:

| | Запис (команда) | Читання (запит) |
|---|---|---|
| Приклад | `pay_order(ref, uow)` | `orders_page()` |
| Працює з | одним агрегатом | рядками з багатьох таблиць |
| Правила | перевіряє | не потребує |
| Повертає | нічого або номер | рівно те, що на екрані |
| Можна кешувати | ні | так |

Це вже CQRS. Ні другої бази, ні черги для нього не потрібно.

## Наступний крок: таблиця для читання

Якщо сторінку відкривають тисячі разів, а суми рахуються довго, результат можна зберігати готовим. Таку таблицю звуть **проєкцією** (read model). Її оновлює обробник [події](domain_events.md).

```python
db.execute("CREATE TABLE revenue (customer TEXT PRIMARY KEY, total INTEGER)")
waiting = []                                    # події, які ще не оброблено


def pay_order(id_):                             # команда
    order = OrderRepository().get(id_)
    db.execute("UPDATE orders SET status = 'paid' WHERE id = ?", (id_,))
    waiting.append((order.customer, order.total()))


def update_revenue():                           # обробник подій
    while waiting:
        db.execute("INSERT INTO revenue VALUES (?, ?) ON CONFLICT (customer) "
                   "DO UPDATE SET total = total + excluded.total", waiting.pop(0))


def revenue_page():                             # запит
    return db.execute("SELECT * FROM revenue").fetchall()


pay_order(7)
print("одразу:", revenue_page())
update_revenue()
print("згодом: ", revenue_page())
```

```text
одразу: []
згодом:  [('клієнт 7', 155)]
```

Ось ціна: між командою й оновленням проєкції сторінка показує вчорашню правду. Це зветься **узгодженість згодом** (eventual consistency). Для звіту про виручку це дрібниця. Для напису «оплачено» одразу після оплати — ні: клієнт натисне кнопку вдруге.

## Три рівні, від простого

| Рівень | Що окремо | Коли |
|---|---|---|
| 1 | функції: сервіси пишуть, селектори читають | майже завжди |
| 2 | таблиця-проєкція в тій самій базі | запит виміряно повільний, індекс не допоміг |
| 3 | окрема база для читання | читання й запис треба масштабувати окремо |

Переходь на наступний рівень після вимірювання, а не наперед. Кожен із них додає місце, де дані можуть розійтися.

## У справжніх проєктах

- **Django.** Перший рівень — це пара services і selectors, як у [Notes Chat App](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_selectors_full/). N+1 там прибирають `select_related`, `prefetch_related` і `annotate`.
- **PostgreSQL.** Проєкцію може тримати сама база: `MATERIALIZED VIEW` з оновленням за розкладом.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>orders_page</code> обходить репозиторій, і це не порушення?</summary>

Репозиторій захищає правила під час змін. Читання нічого не змінює, тож правил, які можна порушити, тут немає.

</details>

<details markdown="1">
<summary>Чи можна рахувати знижку в SQL-запиті для сторінки?</summary>

Небезпечно: правило знижки житиме у двох місцях, і вони розійдуться. Краще зберегти ціну зі знижкою під час запису, а сторінка нехай її лише покаже.

</details>

<details markdown="1">
<summary>Обробник проєкції отримав ту саму подію двічі. Що станеться з виручкою?</summary>

Сума додасться двічі. Потрібен ідемпотентний обробник, як у розділі про [події](domain_events.md), або проєкція, яку можна перерахувати з нуля з таблиці замовлень.

</details>

**Зміни одну вимогу.** Ірина хоче бачити на сторінці ще й назву найдорожчої страви. Що змінюєш: агрегат, репозиторій чи функцію читання?

**Далі.** Кожен патерн ми бачили окремо. Чи вживаються вони в одній програмі: [усе разом](all_together.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Події предметної області](domain_events.md) · [Repository: база за портом](repository.md) · [Усе разом](all_together.md)
- **Notes Chat App (Django):** [Django Selectors](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_selectors_full/)
- **Документація Python:** [`sqlite3`](https://docs.python.org/3/library/sqlite3.html)
- **Додатково:** [Architecture Patterns with Python: CQRS](https://www.cosmicpython.com/book/chapter_12_cqrs.html)
