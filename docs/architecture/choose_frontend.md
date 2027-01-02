---
title: "HTMX, Vue чи React для Django: як обрати фронтенд"
description: "Коли шаблонів Django вже не досить: фрагменти з HTMX, потік подій, острівець Vue, окремий застосунок на React, а також Tailwind чи Bootstrap. З прикладами."
---

# HTMX, Vue чи React для Django: як обрати фронтенд

Візьмімо для вправи першу версію сайту «Смачно». Її зроблено на шаблонах Django. Ірина просить три речі: міняти ціну, не перезавантажуючи сторінку; бачити, як замовлення переходить від «готується» до «готово»; і конструктор кави, де сума змінюється з кожною добавкою. «Шаблони скінчилися, переписуємо на React», каже Анна. «Усе?» питає Максим. «Скажи мені для кожної з трьох речей: чого саме сервер не знає, коли малює сторінку?»

Анна обвела на макеті конструктор кави.

— Один екран потребує миттєвої реакції. Чому через нього я вже переписую сторінку з адресою?

> Уяви п’ять секунд без мережі. Які дії мають лишатися доступними на екрані?

— Залишу сторінки, де достатньо відповіді сервера. Для конструктора окремо перевірю локальний перерахунок. Остаточну ціну підтвердить сервер.

**Коротко.** Фронтенд — це драбина, а не вибір «або-або». Внизу сторінки з сервера, далі оновлення окремих фрагментів, далі один інтерактивний віджет на звичайній сторінці, і нагорі окремий застосунок у браузері. Підіймайся на сходинку тоді, коли з'явився **стан, який живе лише в браузері**, а не тоді, коли захотілося оновлення без перезавантаження.

Приклади на стандартній бібліотеці продовжують один одного: запускай їх згори донизу. Блок із Django і сторінку з Vue запущено окремо, версії вказано.

## Наївна спроба: сторінка цілком

Ірина натискає «+5» біля лате. Звичайний шаблон у відповідь малює всю сторінку.

```python
MENU = {n: {"name": f"страва {n}", "price": 70 + n % 30} for n in range(1, 201)}


def row(n):
    dish = MENU[n]
    return f'<li id="dish-{n}">{dish["name"]}: {dish["price"]} <button>+5</button></li>\n'


def page():
    return "<h1>Меню</h1>\n<ul>\n" + "".join(row(n) for n in MENU) + "</ul>\n"


def raise_price(n):
    MENU[n]["price"] += 5


before = page()
raise_price(1)
after = page()
changed = sum(a != b for a, b in zip(before.splitlines(), after.splitlines()))
print(f"надіслано {len(after.encode())} байтів, змінилося рядків: {changed}")
```

```text
надіслано 12613 байтів, змінилося рядків: 1
```

Змінився один рядок, а надіслано все меню. До того ж браузер прокрутив сторінку нагору й забув недописану форму.

> 🤔 **Як думаєш:** Анна пропонує віддавати JSON і малювати рядок у браузері. Скільки місць тепер знатимуть, як виглядає рядок меню?

## Крок 1. Той самий шаблон, але фрагмент

Два: шаблон і JavaScript. А можна лишити одне: сервер уже вміє малювати рядок, тож нехай поверне лише його.

```python
def raise_price_view(n):
    raise_price(n)
    return row(n)                               # той самий шаблон рядка, що й на сторінці


fragment = raise_price_view(1)
print(len(fragment.encode()), "байтів:", fragment.strip())
```

```text
60 байтів: <li id="dish-1">страва 1: 81 <button>+5</button></li>
```

Лишилося вставити цей рядок на місце старого. Для цього є бібліотека [HTMX](https://htmx.org/): вона читає атрибути в HTML, робить запит і замінює вказаний елемент. А в Django 6 шаблон можна поділити на іменовані частини ([template partials](https://docs.djangoproject.com/en/6.1/ref/templates/language/)). Запущено на Django 6.1.4; атрибути `hx-` записано для HTMX 2.

```py
import django
from django.conf import settings

TEMPLATES = {
    "menu.html": """<h1>Menu</h1>
{% for dish in dishes %}{% partialdef row inline %}<li id="dish-{{ dish.id }}">{{ dish.name }}: {{ dish.price }}
  <button hx-post="/dishes/{{ dish.id }}/raise" hx-target="#dish-{{ dish.id }}" hx-swap="outerHTML">+5</button></li>
{% endpartialdef %}{% endfor %}"""}

settings.configure(ALLOWED_HOSTS=["*"], ROOT_URLCONF=__name__, TEMPLATES=[{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "OPTIONS": {"loaders": [("django.template.loaders.locmem.Loader", TEMPLATES)]}}])
django.setup()

from django.shortcuts import render
from django.test import Client
from django.urls import path

DISHES = [{"id": 1, "name": "latte", "price": 75}, {"id": 2, "name": "croissant", "price": 80}]


def menu(request):
    return render(request, "menu.html", {"dishes": DISHES})


def raise_price(request, dish_id):
    dish = next(dish for dish in DISHES if dish["id"] == dish_id)
    dish["price"] += 5
    return render(request, "menu.html#row", {"dish": dish})


urlpatterns = [path("", menu), path("dishes/<int:dish_id>/raise", raise_price)]

client = Client()
print(client.get("/").content.decode().count("<li"), "rows on the page")
print(client.post("/dishes/1/raise").content.decode())
```

```text
2 rows on the page
<li id="dish-1">latte: 80
  <button hx-post="/dishes/1/raise" hx-target="#dish-1" hx-swap="outerHTML">+5</button></li>

```

Рядок описано один раз: `menu.html` малює всю сторінку, `menu.html#row` лише його. Перше побажання Ірини закрито без жодного рядка JavaScript від нас. У справжньому проєкті до форми додай захист CSRF, а саму зміну ціни винеси в [сервіс](service_layer.md).

## Крок 2. Сервер говорить сам

Друге побажання: статус замовлення. Тут клієнт нічого не натискає, новина виникає на сервері.

> 🤔 **Як думаєш:** чи потрібен для живого статусу окремий застосунок у браузері?

```python
def order_events(statuses):
    """Server-Sent Events: одна довга відповідь, у якій сервер дописує події."""
    for number, status in enumerate(statuses, start=1):
        yield f"id: {number}\nevent: status\ndata: <b>{status}</b>\n\n"


for message in order_events(["готується", "готово"]):
    print(message, end="")
```

```text
id: 1
event: status
data: <b>готується</b>

id: 2
event: status
data: <b>готово</b>
```

Це весь формат: звичайний текст, який браузер уміє читати сам ([Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events)). `data` несе готовий фрагмент HTML. Так само приходить відповідь [мовної моделі](llm_port.md), слово за словом. Потрібен лише сервер, який тримає довгі з'єднання; про це йшлося в [розділі про async](choose_framework.md).

## Крок 3. Стан, якого сервер не знає

Третє побажання інше. Поки клієнтка ставить і знімає галочки, її вибір існує лише в браузері. Можна питати сервер на кожен клік, але тоді сума щоразу чекатиме на мережу.

Ось межа шаблонів. Але переписувати весь сайт і тут не треба: достатньо одного живого елемента на звичайній сторінці. Його називають **острівцем**. Сторінку з Vue 3.5 відкрито у справжньому браузері.

```html
<h1>Order</h1>
<div id="builder"></div>
<script id="builder-data" type="application/json">{"base": 75, "extras": {"syrup": 15, "oat milk": 20}}</script>
<script type="module">
  import { createApp } from "https://unpkg.com/vue@3.5.48/dist/vue.esm-browser.prod.js"

  createApp({
    data: () => ({ ...JSON.parse(document.getElementById("builder-data").textContent), chosen: [] }),
    computed: {
      total() { return this.chosen.reduce((sum, name) => sum + this.extras[name], this.base) },
    },
    template: `
      <label v-for="(price, name) in extras">
        <input type="checkbox" :value="name" v-model="chosen"> {{ name }} +{{ price }}
      </label>
      <strong>{{ total }}</strong>
      <input type="hidden" name="extras" :value="chosen.join(',')">`,
  }).mount("#builder")
</script>
```

Дві галочки: сума змінилася з 75 на 110, запитів до сервера 0. Дані на сторінку кладе сам шаблон; у Django для цього є фільтр [`json_script`](https://docs.djangoproject.com/en/6.1/ref/templates/builtins/). Решта сторінки, форма й вхід лишилися такими, як були. React теж так уміє, і його документація каже: «you don't have to rewrite it in React» ([джерело](https://react.dev/learn/add-react-to-an-existing-project)).

> 🤔 **Як думаєш:** браузер уже порахував 110. Чи може форма надіслати цю суму, щоб сервер не рахував удруге?

```python
BASE, EXTRAS = 75, {"сироп": 15, "вівсяне молоко": 20}


def checkout_trusting(form):
    return form["total"]


def checkout(form):                             # з браузера беремо вибір, а не ціну
    return BASE + sum(EXTRAS[name] for name in form["extras"])


form = {"extras": ["сироп", "вівсяне молоко"], "total": 1}      # суму підмінено в браузері
print("повірили:", checkout_trusting(form), "| порахували:", checkout(form))
```

```text
повірили: 1 | порахували: 110
```

Усе, що прийшло з браузера, могла змінити людина. Сума на екрані є підказкою, а правило живе на сервері, хоч який фронтенд ти обереш.

## Крок 4. Окремий застосунок у браузері

Буває, що таких острівців десятки і всі залежать один від одного: редактор плану зали, таблиця, де зміна однієї клітинки перераховує інші. Або застосунок має працювати без мережі. Документація Vue описує цей випадок як «rich interactivity, deep session depth, and non-trivial stateful logic on the frontend» ([Ways of Using Vue](https://vuejs.org/guide/extras/ways-of-using-vue.html)). Автор HTMX теж чесно пише, коли його підхід не пасує: багато динамічних взаємозалежностей або робота офлайн ([When to use hypermedia](https://htmx.org/essays/when-to-use-hypermedia/)).

Тоді сервер віддає лише API, а сторінки малює застосунок на Vue чи React (SPA). Разом із ним з'являється нова робота:

| Було | Стало |
|---|---|
| один застосунок | два, з окремими збірками й версіями |
| шаблон бачить дані напряму | API стає договором: зміна поля може зламати фронтенд, як у [міграціях](schema_evolution.md) |
| форма перевіряється на сервері | перевірка двічі: для зручності в браузері, для правди на сервері |
| вхід через сесію й cookie | треба вирішити, де тримати вхід |
| пошуковик бачить готову сторінку | потрібне ще й малювання на сервері |

Про вхід є свіжий стандарт, [RFC 10017](https://www.rfc-editor.org/rfc/rfc10017.html): для застосунків з особистими даними він наполегливо радить тримати токени на сервері, а браузеру давати cookie з прапорцем `HttpOnly`, якого не прочитає чужий скрипт. Токен у `localStorage` такий скрипт прочитає. Якщо фронтенд і API стоять на одному домені, звичайної сесії Django досить.

### Vue чи React

Обидва впораються з усім на цій сторінці. Різниця, важлива для Python-команди, така:

- **Vue** працює прямо з тега `<script>`, без збирання, як у прикладі вище. Зручно починати з острівця.
- **React** зазвичай потребує збирання. Натомість більше готових компонентів і людей, які його знають.

Якщо в команді хтось уже добре знає один із них, бери його. Вимірювання, яке показало б, що один із них кращий для Python-застосунків, ми не знайшли.

## Де ти на драбині

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    S1["1. Сторінки з сервера"] -->|"оновити частину"| S2["2. Фрагменти: HTMX"]
    S2 -->|"стан лише в браузері"| S3["3. Острівець: Vue / React"]
    S3 -->|"багато залежних віджетів, офлайн"| S4["4. Окремий застосунок"]

    class S1,S2 success
    class S3 decision
    class S4 warning
```

| Що просять | Сходинка |
|---|---|
| статті, меню, форми, адмінка | 1 |
| фільтр, правка на місці, вікно, живий статус, відповідь моделі | 2 |
| конструктор, карта, графік із повзунком | 3 |
| редактор, дошка, робота без мережі | 4 |

Зупинитися на будь-якій сходинці нормально, і вниз теж ходять. Компанія Contexte перейшла з React на HTMX, і код зменшився на 67 %. Це їхній власний звіт на сайті HTMX, і він сам застерігає: «We would not expect every web application to see these sorts of numbers» ([звіт](https://htmx.org/essays/a-real-world-react-to-htmx-port/)).

## Вигляд: Tailwind чи Bootstrap

| | Bootstrap | Tailwind |
|---|---|---|
| Що дає | готові кнопки, меню, вікна | дрібні класи, з яких складаєш свій вигляд |
| Підключення | один `<link>`, «without the need for any build steps» ([вступ](https://getbootstrap.com/docs/5.3/getting-started/introduction/)) | збирання; Node.js не обов'язковий ([django-tailwind-cli](https://django-tailwind-cli.readthedocs.io/latest/)) |
| Пасує | внутрішні сторінки, швидкий початок | власний стиль, інтерфейс із повторюваних частин |
| Заважає | сайти схожі один на одного | довгі рядки класів, якщо не виносити частини в шаблони |

У Tailwind є пастка саме для тих, хто пише на Python. Він збирає лише класи, які знайшов у файлах.

> 🤔 **Як думаєш:** у коді є `f"text-{color}-600"`, і `color` дорівнює `"green"`. Чи буде текст зеленим?

```python
import re

source = '''
color = "green"
css = f"text-{color}-600"
COLORS = {"ok": "text-blue-600"}
'''
print(re.findall(r"text-[a-z]+-\d+", source))    # спрощено: шукаємо готові назви класів у тексті
```

```text
['text-blue-600']
```

Не буде. Ми перевірили на справжньому Tailwind 4.3: у зібраному файлі є `text-blue-600` і немає `text-green-600`. Документація пояснює, що файли читають як звичайний текст, і радить: «Don't construct class names dynamically» ([джерело](https://tailwindcss.com/docs/detecting-classes-in-source-files)). Пиши назви класів цілком, наприклад у словнику.

## Як підійматися, не переписуючи

1. Винеси правила з подань у [сервіси](service_layer.md). Тоді сторінка, фрагмент і API викликатимуть одне й те саме.
2. Поділи шаблони на частини й оновлюй їх через HTMX.
3. Додай острівець там, де є стан лише в браузері.
4. API роби тоді, коли з'явився другий споживач: мобільний застосунок або SPA. У Django його дасть [Django Ninja](choose_framework.md).
5. Якщо справді потрібен SPA, почни з одного розділу сайту на тому самому домені.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Живий статус замовлення й конструктор кави обидва змінюють сторінку без перезавантаження. Чому вони на різних сходинках?</summary>

Статус знає сервер, браузер лише показує готовий фрагмент. Вибір добавок до надсилання форми існує тільки в браузері. Сходинку визначає те, де живе стан, а не те, чи рухається сторінка.

</details>

<details markdown="1">
<summary>Чому сервер рахує суму ще раз, якщо Vue вже порахував правильно?</summary>

Сервер не знає, що запит надіслав саме Vue. Його можна зібрати руками з `total = 1`. З браузера приймають вибір, а ціну беруть зі своєї бази.

</details>

<details markdown="1">
<summary>Команда винесла весь сайт у SPA заради фільтра в меню. За що вона тепер платить?</summary>

За дві збірки, договір API, подвійну перевірку форм, окреме рішення про вхід і видимість для пошуковиків. Фільтр знає сервер, тож досить було фрагмента.

</details>

**Зміни одну вимогу.** Офіціант приймає замовлення на планшеті, а в підвалі немає мережі. Що з трьох побажань Ірини тепер живе в браузері, і на яку сходинку це переносить лише екран офіціанта, а не весь сайт?

**Далі.** База, фреймворк і фронтенд обрані, але працюють поки що на одному ноутбуці. Як зібрати їх так, щоб на сервері запустилося те саме: [один образ Docker](docker_image.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Як обрати фреймворк](choose_framework.md) · [Яку базу даних обрати](choose_database.md) · [Дані для звітів](analytics_data.md) · [Service Layer](service_layer.md) · [Патерни інтерфейсу](distributed_and_ui.md)
- **Інші книги:** [шаблони й форми в книзі про Django](https://nikoriak.dev/notes_chat_app/) · [API в книзі про FastAPI](https://nikoriak.dev/news_hub/)
- **Документація:** [шаблони Django](https://docs.djangoproject.com/en/6.1/ref/templates/language/) · [HTMX](https://htmx.org/docs/) · [Vue](https://vuejs.org/guide/introduction.html) · [React](https://react.dev/learn) · [Tailwind CSS](https://tailwindcss.com/docs) · [Bootstrap](https://getbootstrap.com/docs/5.3/getting-started/introduction/)
- **Додатково:** [When Should You Use Hypermedia?](https://htmx.org/essays/when-to-use-hypermedia/) · [Islands architecture (Astro)](https://docs.astro.build/en/concepts/islands/) · [RFC 10017](https://www.rfc-editor.org/rfc/rfc10017.html)
