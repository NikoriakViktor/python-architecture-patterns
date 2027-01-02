---
title: "HTMX vs React vs Vue for Django: How to Choose a Frontend"
description: "When Django templates are no longer enough: fragments with HTMX, an event stream, a Vue island, a separate React app, and Tailwind or Bootstrap. With examples."
---

# HTMX vs React vs Vue for Django: How to Choose a Frontend

For this exercise, take the first version of Smachno’s website. It was built with Django templates. Iryna asks for three things: to change a price without reloading the page; to see an order move from "cooking" to "ready"; and a coffee builder where the total changes with every extra. "Templates are over, let us rewrite it in React," says Anna. "All of it?" asks Maksym. "Tell me for each of the three: what exactly does the server not know when it draws the page?"

Anna circled the coffee builder on the mock-up.

“One screen needs instant feedback. Why am I rewriting the address page too?”

> Imagine five seconds offline. What should the screen still let you do?

“I’ll keep pages where a server response suffices. For the customiser I’ll test local recalculation. The server confirms the final price.”

**In short.** A frontend is a ladder, not an "either-or" choice. At the bottom are pages from the server, then updates of separate fragments, then one interactive widget on an ordinary page, and at the top a separate application in the browser. Climb a step when **state that lives only in the browser** appears, not when you want an update without a reload.

The standard library examples continue one another: run them from top to bottom. The Django block and the page with Vue were run separately, and the versions are given.

## The naive attempt: the whole page

Iryna presses "+5" next to the latte. An ordinary template draws the whole page in response.

```python
MENU = {n: {"name": f"dish {n}", "price": 70 + n % 30} for n in range(1, 201)}


def row(n):
    dish = MENU[n]
    return f'<li id="dish-{n}">{dish["name"]}: {dish["price"]} <button>+5</button></li>\n'


def page():
    return "<h1>Menu</h1>\n<ul>\n" + "".join(row(n) for n in MENU) + "</ul>\n"


def raise_price(n):
    MENU[n]["price"] += 5


before = page()
raise_price(1)
after = page()
changed = sum(a != b for a, b in zip(before.splitlines(), after.splitlines()))
print(f"sent {len(after.encode())} bytes, lines changed: {changed}")
```

```text
sent 11009 bytes, lines changed: 1
```

One line changed, and the whole menu was sent. Besides, the browser scrolled the page to the top and forgot a half-filled form.

> 🤔 **Predict first:** Anna suggests returning JSON and drawing the row in the browser. How many places will now know what a menu row looks like?

## Step 1. The same template, but a fragment

Two: the template and the JavaScript. But it can stay one: the server already knows how to draw a row, so let it return only that.

```python
def raise_price_view(n):
    raise_price(n)
    return row(n)                               # the same row template as on the page


fragment = raise_price_view(1)
print(len(fragment.encode()), "bytes:", fragment.strip())
```

```text
52 bytes: <li id="dish-1">dish 1: 81 <button>+5</button></li>
```

It remains to put this row in place of the old one. The library [HTMX](https://htmx.org/) does this: it reads attributes in the HTML, makes the request and replaces the named element. And in Django 6 a template can be divided into named parts ([template partials](https://docs.djangoproject.com/en/6.1/ref/templates/language/)). It was run on Django 6.1.4; the `hx-` attributes are written for HTMX 2.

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

The row is described once: `menu.html` draws the whole page, `menu.html#row` only the row. Iryna's first wish is covered without a line of JavaScript of ours. In a real project add CSRF protection, and move the price change itself into a [service](service_layer.md).

## Step 2. The server speaks by itself

The second wish: the status of an order. Here the customer presses nothing, and the news arises on the server.

> 🤔 **Predict first:** does a live status need a separate application in the browser?

```python
def order_events(statuses):
    """Server-Sent Events: one long response to which the server appends events."""
    for number, status in enumerate(statuses, start=1):
        yield f"id: {number}\nevent: status\ndata: <b>{status}</b>\n\n"


for message in order_events(["cooking", "ready"]):
    print(message, end="")
```

```text
id: 1
event: status
data: <b>cooking</b>

id: 2
event: status
data: <b>ready</b>
```

That is the whole format: plain text the browser can read by itself ([Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events)). `data` carries a ready HTML fragment. The answer of a [language model](llm_port.md) arrives the same way, word by word. You only need a server that holds long connections; the [chapter with async](choose_framework.md) covers it.

## Step 3. State the server does not know

The third wish is different. While the customer ticks and unticks boxes, her choice exists only in the browser. You can ask the server on every click, but then the total waits for the network every time.

This is the limit of templates. But even here there is no need to rewrite the whole site: one live element on an ordinary page is enough. It is called an **island**. The page with Vue 3.5 was opened in a real browser.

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

Two ticks: the total changed from 75 to 110, with 0 requests to the server. The template itself puts the data on the page; Django has the filter [`json_script`](https://docs.djangoproject.com/en/6.1/ref/templates/builtins/) for it. The rest of the page, the form and the login stayed as they were. React can do it too, and its documentation says: "you don't have to rewrite it in React" ([source](https://react.dev/learn/add-react-to-an-existing-project)).

> 🤔 **Predict first:** the browser has already computed 110. May the form send this total so that the server does not compute it again?

```python
BASE, EXTRAS = 75, {"syrup": 15, "oat milk": 20}


def checkout_trusting(form):
    return form["total"]


def checkout(form):                             # take the choice from the browser, not the price
    return BASE + sum(EXTRAS[name] for name in form["extras"])


form = {"extras": ["syrup", "oat milk"], "total": 1}      # the total was changed in the browser
print("trusted:", checkout_trusting(form), "| computed:", checkout(form))
```

```text
trusted: 1 | computed: 110
```

Anything that came from the browser could have been changed by a person. The total on the screen is a hint, and the rule lives on the server, whatever frontend you choose.

## Step 4. A separate application in the browser

Sometimes there are dozens of such islands, all dependent on one another: an editor of the hall plan, a table where a change in one cell recalculates the others. Or the application has to work without a network. The Vue documentation describes this case as "rich interactivity, deep session depth, and non-trivial stateful logic on the frontend" ([Ways of Using Vue](https://vuejs.org/guide/extras/ways-of-using-vue.html)). The author of HTMX also writes honestly when his approach does not fit: many dynamic interdependencies or offline work ([When to use hypermedia](https://htmx.org/essays/when-to-use-hypermedia/)).

Then the server returns only an API, and an application in Vue or React (an SPA) draws the pages. New work appears together with it:

| It was | It became |
|---|---|
| one application | two, with separate builds and versions |
| the template sees the data directly | the API becomes a contract: a changed field may break the frontend, as with [migrations](schema_evolution.md) |
| a form is checked on the server | checks twice: for convenience in the browser, for truth on the server |
| login through a session and a cookie | you have to decide where the login is kept |
| a search engine sees a ready page | drawing on the server is needed as well |

There is a recent standard about login, [RFC 10017](https://www.rfc-editor.org/rfc/rfc10017.html): for applications with personal data it strongly recommends keeping tokens on the server and giving the browser a cookie with the `HttpOnly` flag, which a foreign script cannot read. Such a script can read a token in `localStorage`. If the frontend and the API are on one domain, an ordinary Django session is enough.

### Vue or React

Both will handle everything on this page. The difference that matters to a Python team is this:

- **Vue** works straight from a `<script>` tag, without a build, as in the example above. It is convenient to start with an island.
- **React** usually needs a build. In return there are more ready-made components and more people who know it.

If someone on the team already knows one of them well, take it. We found no measurement showing that one of them is better for Python applications.

## Where you are on the ladder

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    S1["1. Pages from the server"] -->|"update a part"| S2["2. Fragments: HTMX"]
    S2 -->|"state only in the browser"| S3["3. An island: Vue / React"]
    S3 -->|"many dependent widgets, offline"| S4["4. A separate application"]

    class S1,S2 success
    class S3 decision
    class S4 warning
```

| What is asked for | Step |
|---|---|
| articles, a menu, forms, an admin | 1 |
| a filter, editing in place, a dialog, a live status, a model's answer | 2 |
| a builder, a map, a chart with a slider | 3 |
| an editor, a board, work without a network | 4 |

Stopping at any step is fine, and people go down too. The company Contexte moved from React to HTMX, and the code shrank by 67%. It is their own report on the HTMX site, and it warns by itself: "We would not expect every web application to see these sorts of numbers" ([report](https://htmx.org/essays/a-real-world-react-to-htmx-port/)).

## Looks: Tailwind or Bootstrap

| | Bootstrap | Tailwind |
|---|---|---|
| What it gives | ready buttons, menus, dialogs | small classes you compose your own look from |
| Setup | one `<link>`, "without the need for any build steps" ([introduction](https://getbootstrap.com/docs/5.3/getting-started/introduction/)) | a build; Node.js is not required ([django-tailwind-cli](https://django-tailwind-cli.readthedocs.io/latest/)) |
| Fits | internal pages, a quick start | your own style, an interface of repeated parts |
| Gets in the way | sites look alike | long strings of classes unless parts go into templates |

Tailwind has a trap especially for those who write in Python. It collects only the classes it found in the files.

> 🤔 **Predict first:** the code has `f"text-{color}-600"`, and `color` equals `"green"`. Will the text be green?

```python
import re

source = '''
color = "green"
css = f"text-{color}-600"
COLORS = {"ok": "text-blue-600"}
'''
print(re.findall(r"text-[a-z]+-\d+", source))    # simplified: look for complete class names in the text
```

```text
['text-blue-600']
```

It will not. We checked on the real Tailwind 4.3: the built file has `text-blue-600` and no `text-green-600`. The documentation explains that files are read as plain text and advises: "Don't construct class names dynamically" ([source](https://tailwindcss.com/docs/detecting-classes-in-source-files)). Write class names in full, for example in a dictionary.

## How to climb without a rewrite

1. Move the rules out of the views into [services](service_layer.md). Then a page, a fragment and an API will call the same thing.
2. Divide the templates into parts and update them through HTMX.
3. Add an island where there is state only in the browser.
4. Make an API when a second consumer appears: a mobile app or an SPA. In Django, [Django Ninja](choose_framework.md) gives it.
5. If an SPA is really needed, start with one section of the site on the same domain.

## Check your understanding

<details markdown="1">
<summary>A live order status and a coffee builder both change the page without a reload. Why are they on different steps?</summary>

The server knows the status, and the browser only shows a ready fragment. The choice of extras exists only in the browser until the form is sent. The step is decided by where the state lives, not by whether the page moves.

</details>

<details markdown="1">
<summary>Why does the server compute the total again if Vue has already computed it correctly?</summary>

The server does not know that it was Vue that sent the request. It can be made by hand with `total = 1`. The choice is accepted from the browser, and the price is taken from your own database.

</details>

<details markdown="1">
<summary>A team moved the whole site into an SPA for the sake of a filter in the menu. What does it pay for now?</summary>

For two builds, an API contract, double checks of forms, a separate decision about login, and visibility to search engines. The server knows the filter, so a fragment was enough.

</details>

**Change one requirement.** A waiter takes orders on a tablet, and there is no network in the basement. Which of Iryna's three wishes now lives in the browser, and to which step does it move only the waiter's screen rather than the whole site?

**What comes next.** The database, the framework and the frontend are chosen, but so far they run on one laptop. How to pack them so that the server starts the same thing: [one Docker image](docker_image.md).

<!-- links -->

## Related pages and links

- **In this book:** [How to choose a framework](choose_framework.md) · [Which database to choose](choose_database.md) · [Data for reports](analytics_data.md) · [Service Layer](service_layer.md) · [Interface patterns](distributed_and_ui.md)
- **Other books:** [templates and forms in the Django book](https://nikoriak.dev/notes_chat_app/) · [an API in the FastAPI book](https://nikoriak.dev/news_hub/)
- **Documentation:** [Django templates](https://docs.djangoproject.com/en/6.1/ref/templates/language/) · [HTMX](https://htmx.org/docs/) · [Vue](https://vuejs.org/guide/introduction.html) · [React](https://react.dev/learn) · [Tailwind CSS](https://tailwindcss.com/docs) · [Bootstrap](https://getbootstrap.com/docs/5.3/getting-started/introduction/)
- **Read more:** [When Should You Use Hypermedia?](https://htmx.org/essays/when-to-use-hypermedia/) · [Islands architecture (Astro)](https://docs.astro.build/en/concepts/islands/) · [RFC 10017](https://www.rfc-editor.org/rfc/rfc10017.html)
