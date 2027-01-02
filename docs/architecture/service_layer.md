---
title: "Service Layer на Python: сервісний шар із прикладом"
description: "Сервісний шар на Python: один сценарій для сайту, бота й тестів. Що лишити в маршруті, що в сервісі, а що в моделі."
---

# Service Layer на Python: сервісний шар із прикладом

Анна відтворює для Соломії давній збій «Смачно». Замовлення вже на плиті, а клієнт скасував його в Telegram і отримав гроші назад. На сайті так зробити не можна: Анна додала перевірку ще влітку. «Перевірка є», каже вона. «Є в одних дверях», відповідає Максим. «А скільки їх у нас?»

Анна відкрила обидві версії поруч.

— Скопіюю правило в бот. А як довести, що завтра його знову виправлять у двох місцях?

> Викресли з двох прохань назву каналу. Що лишається після номера замовлення?

— Те саме прохання скасувати. Обидва входи передадуть його в один сценарій. А вирішувати, чи ще можна, буде саме замовлення.

**Коротко.** Сервісний шар збирає кроки одного сценарію в одну функцію, наприклад `cancel_order`. Сайт, бот і тести викликають її, тому поводяться однаково. Функція не знає про HTTP і не тримає правил: їх перевіряє модель, а код відповіді вибирає вхід.

| Картка | |
|---|---|
| **Намір** | Зібрати кроки одного **сценарію використання** (use case) в одному місці, незалежно від того, хто його запускає |
| **Задача** | Сайт, бот, фонове завдання й тест повторюють ті самі кроки, і копії розходяться |
| **Кроки сценарію** | дістати агрегат через UoW чи репозиторій → викликати метод моделі → `commit` → повернути результат |
| **Шар** | коло 2 в розділі [«Чиста архітектура»](../foundations/clean_architecture.md) |
| **Пітонічно** | звичайна функція; клас потрібен, коли кілька сценаріїв ділять ті самі залежності |

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу.

## Наївна спроба: сценарій усередині входу

Щоб не ставити вебфреймворк, маршрут тут — функція, яка отримує словник і повертає код відповіді.

```python
orders = {"A-1": {"total": 155, "status": "cooking"}}
refunds = []


def web_cancel(request):
    order = orders[request["ref"]]
    if order["status"] != "new":
        return 409, "уже готується"
    order["status"] = "cancelled"
    refunds.append(order["total"])
    return 200, "скасовано"


def bot_cancel(text):
    order = orders[text.split()[1]]             # копія, зроблена навесні
    order["status"] = "cancelled"
    refunds.append(order["total"])
    return "Скасовано, гроші повернемо"


print(web_cancel({"ref": "A-1"}))
print(bot_cancel("/cancel A-1"))
print(orders["A-1"]["status"], refunds)
```

```text
(409, 'уже готується')
Скасовано, гроші повернемо
cancelled [155]
```

> 🤔 **Як думаєш:** які рядки двох функцій справді різні, а які мали б бути спільними?

Різні лише перший і останній: як прочитати номер і як відповісти. Усе між ними — це сценарій «скасувати замовлення», і він один.

## Рішення: тонкі входи й один сценарій

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Web["маршрут сайту"] --> Service["cancel_order(ref, uow)"]
    Bot["команда бота"] --> Service
    Test["тест"] --> Service
    Service -->|"1. get"| Repo["репозиторій"]
    Service -->|"2. cancel()"| Order["Order: правило"]
    Service -->|"3. commit"| Done["збережено"]

    class Web,Bot,Test,Repo step
    class Service warning
    class Order decision
    class Done success
```

```python
from dataclasses import dataclass, replace


class OrderError(Exception):
    """Сценарій неможливий: текст можна показати клієнту."""


class OrderNotFound(OrderError):
    pass


class TooLate(OrderError):
    pass


@dataclass
class Order:
    ref: str
    total: int
    status: str = "new"

    def cancel(self):                           # правило живе в моделі
        if self.status != "new":
            raise TooLate(f"{self.ref}: кухня вже почала")
        self.status = "cancelled"


class FakeUnitOfWork:                           # у програмі тут SqlUnitOfWork
    def __init__(self, *orders):
        self.saved = {order.ref: order for order in orders}

    def __enter__(self):
        self.changed = {}
        return self

    def __exit__(self, *exc):
        self.changed = {}

    def get(self, ref):
        if ref not in self.saved:
            raise OrderNotFound(f"{ref}: немає такого замовлення")
        return replace(self.saved[ref])

    def save(self, order):
        self.changed[order.ref] = order

    def commit(self):
        self.saved.update(self.changed)


def cancel_order(ref, uow):                     # сценарій: порядок кроків
    with uow:
        order = uow.get(ref)
        order.cancel()
        uow.save(order)
        uow.commit()
    return order.total                          # скільки повернути


def web_cancel(request, uow):                   # вхід: переклад туди й назад
    try:
        refund = cancel_order(request["ref"], uow)
    except OrderNotFound as error:
        return 404, str(error)
    except TooLate as error:
        return 409, str(error)
    return 200, {"refund": refund}


def bot_cancel(text, uow):
    try:
        refund = cancel_order(text.split()[1], uow)
    except OrderError as error:
        return f"Не вийшло. {error}"
    return f"Скасовано, повернемо {refund} грн"


uow = FakeUnitOfWork(Order("A-1", 155, "cooking"), Order("A-2", 60), Order("A-3", 90))
print(web_cancel({"ref": "A-1"}, uow), "|", bot_cancel("/cancel A-1", uow))
print(web_cancel({"ref": "A-2"}, uow), "|", bot_cancel("/cancel A-3", uow))
print(web_cancel({"ref": "A-9"}, uow))
```

```text
(409, 'A-1: кухня вже почала') | Не вийшло. A-1: кухня вже почала
(200, {'refund': 60}) | Скасовано, повернемо 90 грн
(404, 'A-9: немає такого замовлення')
```

Тепер обидва входи відмовляють однаково, кожен своєю мовою: сайт кодом 409, бот реченням. Сценарій не знає ні про HTTP, ні про Telegram.

## Тест на три рядки

```python
uow = FakeUnitOfWork(Order("T-1", 100))
assert cancel_order("T-1", uow) == 100
assert uow.saved["T-1"].status == "cancelled"
try:
    cancel_order("T-1", uow)
except TooLate as error:
    print("TooLate:", error)
```

```text
TooLate: T-1: кухня вже почала
```

Ні сервера, ні запиту, ні бази. Але придивись до повідомлення.

> 🤔 **Як думаєш:** чи правда, що кухня почала готувати T-1?

<details markdown="1">
<summary>Перевір себе</summary>

Ні, замовлення вже скасоване. Правило відмовило правильно, а пояснило неправильно: умова `!= "new"` зібрала дві різні причини. Тест, який друкує повідомлення, показав це раніше за клієнта. Виправляти треба в `Order.cancel`, і обидва входи отримають нове пояснення без змін.

</details>

## Що куди класти

| Питання | Де відповідь |
|---|---|
| Чи правильний формат запиту? Хто цей користувач? | вхід: маршрут, форма, команда бота |
| Що дістати, що викликати, коли зберегти? | сервіс |
| Чи можна скасувати це замовлення? | модель: `Order.cancel()` |
| Як записати це в таблицю? | [репозиторій](repository.md) |
| Який код відповіді повернути? | вхід |

## Дві пастки

**Сервіс знає про HTTP.** Якщо `cancel_order` приймає `request` або кидає `HTTPException`, бот і фонове завдання вже не можуть його викликати. Сервіс отримує прості значення й кидає власні винятки.

**Усі правила в сервісі.** Перевірка статусу легко оселяється в `cancel_order`, а `Order` стає мішком полів. Тоді сценарій «скасувати всі замовлення зміни» напише її вдруге. Таку модель називають **анемічною**. Правило про одне замовлення належить замовленню, а сервіс вирішує лише порядок кроків.

## У справжніх проєктах

- **Django.** Функції `create_note`, `update_note` у [сервісах Notes Chat App](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_services_full/) приймають готові значення, а не `request`, тому їх викликають і сторінки, і API.
- **FastAPI.** Маршрут отримує сесію через `Depends`, викликає функцію й перекладає її винятки. Як працює `Depends`, пояснює [News Hub](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/). Спільний переклад винятків можна винести в `@app.exception_handler`.

## Коли він зайвий

- Сервіс лише викликає `repository.get()` і повертає результат. Такий прошарок нічого не вирішує: нехай маршрут читає напряму.
- Вхід один, кроків два, і другого входу не видно. Винести функцію пізніше — робота на кілька хвилин.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому сервіс повертає суму, а не готовий текст «Скасовано, повернемо 60 грн»?</summary>

Текст потрібен лише боту. Сайту потрібне число, а англійській версії — інше речення. Подання вирішує вхід.

</details>

<details markdown="1">
<summary>Навіщо <code>TooLate</code> і <code>OrderNotFound</code> мають спільного предка <code>OrderError</code>?</summary>

Бот відповідає на обидві однаково і ловить предка. Сайту потрібні різні коди, тож він ловить кожну окремо. А справжні помилки програми, наприклад `KeyError`, ніхто з них не ховає.

</details>

<details markdown="1">
<summary>Чи може один сервіс викликати інший?</summary>

Може, але стеж за `commit`: якщо внутрішній зберіг свою частину, а зовнішній потім упав, половина лишиться. Спільні кроки краще винести у функцію без `commit` або передати [подією](domain_events.md).

</details>

**Зміни одну вимогу.** Власниця кафе Ірина може скасувати замовлення, навіть коли його вже готують. Що зміниться у вході, у сервісі й у моделі?

**Далі.** Сценарій один для всіх входів. Проте після нього треба ще надіслати SMS і нарахувати бали, і сервіс знову росте: [події](domain_events.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Unit of Work: усе або нічого](unit_of_work.md) · [Події предметної області](domain_events.md) · [Фасад (Facade)](../structural/facade.md)
- **Notes Chat App (Django):** [Services та Selectors](https://nikoriak.dev/notes_chat_app/06_application_architecture/services_selectors/)
- **News Hub (FastAPI):** [Залежності: Depends](https://nikoriak.dev/news_hub/03_fastapi_core/dependencies/)
- **Python Fundamentals:** [Сервіс і агрегат](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_service_aggregate/)
- **Додатково:** [Architecture Patterns with Python: Service Layer](https://www.cosmicpython.com/book/chapter_04_service_layer.html)
