---
title: "Django, FastAPI чи Flask: що обрати і в чому різниця"
description: "Django, FastAPI чи Flask: що кожен фреймворк вирішує за тебе, той самий сценарій за трьома входами, Django Ninja, пастка async і запис рішення."
---

# Django, FastAPI чи Flask: що обрати і в чому різниця

Анна повертається до часу, коли «Смачно» готувало запуск замовлень із сайту. Анна прочитала три статті: одна каже, що FastAPI найшвидший, друга, що Django найнадійніший, третя, що Flask найпростіший. «Який кращий?» питає вона. «Для чого?» відповідає Максим. «Через місяць Ірина попросить сторінку, де можна виправити ціну. Потім вхід для працівників. Потім новий стовпець у базі. Хто з трьох це вже вміє, а де це писатимеш ти?»

Анна ще раз перечитала заголовок статті про швидкість.

— Найшвидша відповідь на запит може коштувати нам ще тиждень до запуску. Яку швидкість я обіцяла Ірині?

> Замість порожньої домашньої сторінки спробуй змінити одну ціну від імені працівниці.

— Порівняю час до готового сценарію з входом і перевіркою прав. Час відповіді виміряю окремо на тому самому навантаженні.

**Коротко.** Фреймворк — це перелік рішень, які хтось уже ухвалив за тебе. Django вирішив майже все: базу, міграції, вхід, адмінку. FastAPI вирішив лише те, що відбувається на вході HTTP. Flask вирішив ще менше. Обирай за тим, **які рішення ти не хочеш ухвалювати сам**, а свої правила тримай у звичайних функціях, щоб помилка у виборі не коштувала переписування.

Перший і останній приклади працюють на стандартній бібліотеці. Три блоки посередині потребують Flask, FastAPI і Django Ninja; їхній вивід узято зі справжнього запуску, версії вказано.

## Наївна спроба: «фреймворк не потрібен»

Щоб побачити, що робить фреймворк, спробуймо без нього. Python має стандарт для веб-застосунків, [WSGI](https://docs.python.org/3/library/wsgiref.html): функція отримує запит словником і повертає байти.

```python
import io
import json

PRICES = {"лате": 75, "круасан": 80}


def place_order(dish, quantity):                # сценарій: про HTTP не знає
    return {"dish": dish, "total": PRICES[dish] * quantity}


def app(environ, start_response):               # наш «фреймворк»
    if (environ["REQUEST_METHOD"], environ["PATH_INFO"]) != ("POST", "/orders"):
        start_response("404 Not Found", [])
        return [b"{}"]
    data = json.load(environ["wsgi.input"])
    answer = place_order(data["dish"], data["quantity"])
    start_response("201 Created", [("Content-Type", "application/json")])
    return [json.dumps(answer, ensure_ascii=False).encode()]


def call(path, data):
    status = []
    body = app({"REQUEST_METHOD": "POST", "PATH_INFO": path, "wsgi.input": io.StringIO(json.dumps(data))},
               lambda code, headers: status.append(code))
    return status[0], json.loads(b"".join(body))


print(call("/orders", {"dish": "лате", "quantity": 2}))
print(call("/menu", {}))
```

```text
('201 Created', {'dish': 'лате', 'total': 150})
('404 Not Found', {})
```

Працює, і зайвого немає. Тепер сайт надсилає кількість так, як її віддає звичайне поле форми: рядком.

> 🤔 **Як думаєш:** у запиті `"quantity": "2"`. Буде помилка, 150 чи щось третє?

```python
status, answer = call("/orders", {"dish": "лате", "quantity": "2"})
print(status, len(answer["total"]), answer["total"][:20] + "…")
```

```text
201 Created 75 22222222222222222222…
```

Відповідь «201 Created», а сума є рядком із 75 двійок: Python чесно повторив `"2"` сімдесят п'ять разів. Перевірка входу — це перше рішення, яке ми не ухвалили. Далі в черзі: база, міграції, вхід користувача, захист форм, сторінка для Ірини, документація API. Кожне доведеться або написати, або взяти готовим.

## Крок 1. Той самий сценарій за трьома входами

Функція `place_order` в усіх трьох прикладах однакова. Надсилаємо два запити: з `"2"` і з `"two"`.

### Flask 3.1

```py
from flask import Flask, request


def place_order(dish, quantity):
    return {"dish": dish, "total": {"latte": 75}[dish] * quantity}


app = Flask(__name__)


@app.post("/orders")
def create():
    data = request.get_json()
    return place_order(data["dish"], data["quantity"]), 201


client = app.test_client()
for quantity in ("2", "two"):
    response = client.post("/orders", json={"dish": "latte", "quantity": quantity})
    print(response.status_code, str(response.json["total"])[:12])
```

```text
201 222222222222
201 twotwotwotwo
```

Маршрут і розбір JSON готові, а перевірку Flask лишив тобі, і це його свідома позиція. Документація каже: «Flask will never have a database layer. It will not have a form library or anything else in that direction» ([Design Decisions](https://flask.palletsprojects.com/en/stable/design/)).

### FastAPI 0.168

```py
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel


def place_order(dish, quantity):
    return {"dish": dish, "total": {"latte": 75}[dish] * quantity}


class OrderIn(BaseModel):
    dish: str
    quantity: int


app = FastAPI()


@app.post("/orders", status_code=201)
def create(order: OrderIn):
    return place_order(order.dish, order.quantity)


client = TestClient(app)
print(client.post("/orders", json={"dish": "latte", "quantity": "2"}).json())
bad = client.post("/orders", json={"dish": "latte", "quantity": "two"})
print(bad.status_code, bad.json()["detail"][0]["msg"])
print(list(client.get("/openapi.json").json()["paths"]))
```

```text
{'dish': 'latte', 'total': 150}
422 Input should be a valid integer, unable to parse string as an integer
['/orders']
```

Тип `int` став перевіркою, перетворенням і документацією водночас. Але база, міграції, вхід і адмінка досі за тобою.

### Django 6.1 + Django Ninja 1.8

```py
import django
from django.conf import settings

settings.configure(INSTALLED_APPS=[], ALLOWED_HOSTS=["*"])
django.setup()

from ninja import NinjaAPI, Schema, Status
from ninja.testing import TestClient


def place_order(dish, quantity):
    return {"dish": dish, "total": {"latte": 75}[dish] * quantity}


class OrderIn(Schema):
    dish: str
    quantity: int


class OrderOut(Schema):
    dish: str
    total: int


api = NinjaAPI()


@api.post("/orders", response={201: OrderOut})
def create(request, order: OrderIn):
    return Status(201, place_order(order.dish, order.quantity))


client = TestClient(api)
print(client.post("/orders", json={"dish": "latte", "quantity": "2"}).json())
bad = client.post("/orders", json={"dish": "latte", "quantity": "two"})
print(bad.status_code, bad.json()["detail"][0]["msg"])
```

```text
{'dish': 'latte', 'total': 150}
422 Input should be a valid integer, unable to parse string as an integer
```

Вхід майже такий самий, як у FastAPI: автори [Django Ninja](https://django-ninja.dev/) пишуть, що ним надихалися. Різниця в тому, що стоїть поруч: моделі, міграції, вхід користувачів і адмінка Django.

Порівняй три блоки: змінився лише вхід. Функція `place_order` не знає, хто її викликав. Це [сервісний шар](service_layer.md), і саме він робить вибір фреймворка оборотним.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Page["сторінка Django"] --> Service["place_order()"]
    Api["API: Ninja / FastAPI"] --> Service
    Task["фонова задача"] --> Service
    Service --> Rules["правила й дані"]

    class Page,Api,Task step
    class Service decision
    class Rules success
```

## Крок 2. Хто ухвалив рішення

✓ означає «є в коробці», «ти» означає, що обираєш і підтримуєш бібліотеку сам.

| Рішення | Django | Django + Ninja | FastAPI | Flask |
|---|---|---|---|---|
| маршрути | ✓ | ✓ | ✓ | ✓ |
| перевірка входу | форми | схеми з типів | схеми з типів | ти |
| документація API | ти | ✓ | ✓ | ти |
| база й міграції | ✓ | ✓ | ти: SQLAlchemy, Alembic | ти |
| користувачі, вхід, сесії | ✓ | ✓ | є інструменти, збираєш ти | ти |
| сторінка для Ірини (адмінка) | ✓ | ✓ | ти | ти |
| сторінки HTML | ✓ | ✓ | шаблони підключаєш ти | ✓ |
| фонові задачі | опис є, виконавець твій | так само | прості, у тому ж процесі | ти |

Про задачі документація Django каже прямо: «It does not provide a worker mechanism to run Tasks» ([Tasks](https://docs.djangoproject.com/en/6.1/topics/tasks/)). Це порт, до якого адаптер обираєш ти.

Слово «ти» в таблиці не вада. Якщо в тебе вже є база з іншою схемою, інша система входу, а сторінок немає, то готові рішення Django заважатимуть. Погано лише не помітити, що рішення тепер твоє.

У Django Ninja є своє «ти»: права доступу. «Authentication identifies who's calling; what they're allowed to do is up to you» ([документація](https://django-ninja.dev/guide/authentication/)). Старший варіант для API на Django називається Django REST Framework; в [опитуванні 2026 року](https://lp.jetbrains.com/django-developer-survey-2026/) його назвали 73% розробників Django, а Ninja 17%, тож у чужому проєкті ти радше зустрінеш DRF.

## Крок 3. «Async, тому швидкий»

Аргумент за швидкість зазвичай звучить так: фреймворк асинхронний, тож обслужить більше людей. Перевірмо на трьох запитах, кожен з яких 0,2 секунди чекає на чужий сервіс.

> 🤔 **Як думаєш:** перша функція оголошена як `async def`, але всередині викликає звичайну бібліотеку, яка чекає. Скільки триватимуть три запити разом: 0,2 чи 0,6 секунди?

```python
import asyncio
import time


async def blocking():
    time.sleep(0.2)                             # звичайна бібліотека: тримає весь процес


async def waiting():
    await asyncio.sleep(0.2)                    # бібліотека з await: відпускає інших


async def in_thread():
    await asyncio.to_thread(time.sleep, 0.2)    # звичайна бібліотека в окремому потоці


async def three(handler):
    start = time.perf_counter()
    await asyncio.gather(handler(), handler(), handler())
    return round(time.perf_counter() - start, 1)


for handler in (blocking, waiting, in_thread):
    print(f"{handler.__name__:<10}", asyncio.run(three(handler)))
```

```text
blocking   0.6
waiting    0.2
in_thread  0.2
```

Слово `async` саме нічого не прискорило: блокувальний виклик усередині зупинив усіх. Тому документація FastAPI радить: «If you just don't know, use normal `def`» ([async](https://fastapi.tiangolo.com/async/)); звичайну функцію FastAPI запускає в окремому потоці, як у третьому рядку.

Async справді потрібен, коли застосунок довго **чекає на інших**: багато запитів до чужих сервісів, потік відповіді від [мовної моделі](llm_port.md), живі сповіщення. Для «прочитати замовлення з бази й показати» швидкість визначать [запити до бази](cqrs_and_events.md), а не фреймворк. Чужі таблиці швидкості міряють порожній застосунок; міряй свій.

## Як обрати

| Твоя ситуація | Почни з | Чому |
|---|---|---|
| сайт із користувачами, сторінками й даними, які хтось править | Django | вхід, адмінка й міграції є одразу |
| те саме, але ще й API для застосунку чи окремого фронтенду | Django + Ninja | API з типів поруч із готовим Django |
| лише API, база вже є або її немає | FastAPI | типи, документація, async; зайвого не нав'язує |
| шлюз до моделі чи багатьох чужих сервісів | FastAPI | довге чекання й потокові відповіді |
| маленький сервіс або сторінка, де ти сам обираєш кожну частину | Flask | мінімум вирішено за тебе |

Це орієнтир із власних міркувань, а не результат вимірювань. І ще одна річ, якої немає в таблиці: якщо команда вже добре знає один із трьох, це вагомий аргумент за нього.

### Django і FastAPI разом

Можна, але це два застосунки, які треба розгортати, оновлювати й тримати в злагоді щодо користувачів. Спершу спитай, чи не досить Django з Ninja. Фаулер помітив, що успішні історії мікросервісів майже завжди починалися з моноліту, який став завеликим ([MonolithFirst](https://martinfowler.com/bliki/MonolithFirst.html)).

## Скільки патернів класти поверх Django

Ця книга показує [репозиторій](repository.md) і [Unit of Work](unit_of_work.md), а в Django вже є ORM, який робить частину їхньої роботи. Автори Architecture Patterns with Python чесно кажуть, що ці патерни поверх Django «are going to be quite a lot of work», і радять простіший крок: класти логіку в окремий `logic.py` в кожному застосунку ([додаток D](https://www.cosmicpython.com/book/appendix_django.html)).

Тобто в Django почни з сервісних функцій, а репозиторій додавай там, де правил багато і [клас уже не схожий на таблицю](classes_and_tables.md). У FastAPI свого ORM немає, тож шари доведеться провести самому від початку.

## Запиши рішення

```markdown
# Рішення 5: Django 6.1 з Django Ninja
- **Не хочемо писати самі:** вхід, адмінку, міграції
- **Лишаємо собі:** права доступу, правила замовлень (services.py)
- **Відкинули:** FastAPI: адмінку й вхід довелося б збирати; Flask: те саме і ще перевірка входу
- **Переглянемо, якщо:** більшість запитів чекатиме на чужі сервіси, а не на нашу базу
```

Це такий самий ADR, як у [розділі про базу](choose_database.md); формат запропонував Майкл Найгард ([стаття](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)).

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому Flask відповів «201» на <code>"quantity": "two"</code>, а FastAPI й Ninja відмовили?</summary>

У FastAPI й Ninja схема каже, що `quantity` є цілим числом, і запит перевіряють до виклику функції. Flask віддає дані як є. Це не помилка Flask, а рішення, яке він лишив тобі.

</details>

<details markdown="1">
<summary>Схема перевірила, що кількість є числом. Чи пройде замовлення на −3 круасани?</summary>

Так, у наших прикладах пройде: `int` не каже нічого про знак. Формат перевіряє вхід, а правило «кількість додатна» має жити в [класі чи сервісі](class_design.md), бо замовлення може прийти й повз цей вхід.

</details>

<details markdown="1">
<summary>Що зміниться в <code>place_order</code>, якщо перейти з Flask на Django Ninja?</summary>

Нічого. Зміниться функція входу і те, звідки беруться дані. Якби `place_order` приймала `request`, довелося б переписати і її.

</details>

**Зміни одну вимогу.** Ірина каже, що сторінок не буде: лише API для мобільного застосунку, а користувачі вже є в іншій системі. Які рядки таблиці рішень тепер не важать, і чи змінився б твій вибір?

**Далі.** У таблиці рішень був рядок «сторінки HTML». Коли шаблонів із нього вже не досить, розбирає [розділ про фронтенд](choose_frontend.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Service Layer](service_layer.md) · [Composition Root](composition_root.md) · [Як обрати фронтенд](choose_frontend.md) · [Яку базу даних обрати](choose_database.md) · [Класи і таблиці](classes_and_tables.md)
- **Інші книги:** [книга про Django](https://nikoriak.dev/notes_chat_app/) · [книга про FastAPI](https://nikoriak.dev/news_hub/)
- **Документація:** [Django](https://docs.djangoproject.com/en/6.1/) · [Django Ninja](https://django-ninja.dev/) · [FastAPI](https://fastapi.tiangolo.com/) · [Flask](https://flask.palletsprojects.com/en/stable/) · [async у Django](https://docs.djangoproject.com/en/6.1/topics/async/) · [потокові відповіді у FastAPI](https://fastapi.tiangolo.com/tutorial/server-sent-events/)
- **Додатково:** [MonolithFirst (Fowler)](https://martinfowler.com/bliki/MonolithFirst.html) · [Django Styleguide (HackSoft)](https://github.com/HackSoftware/Django-Styleguide) · [Cosmic Python: додаток про Django](https://www.cosmicpython.com/book/appendix_django.html)
