---
title: "Proxy Pattern in Python: Cache and Access Control Example"
description: "The Proxy pattern in Python: a cache, access rights and lazy creation in front of the real object. An example and a UML diagram."
---

# Proxy Pattern in Python: Cache and Access Control Example

**In short.** A proxy stands in front of the real object, has the same interface and decides whether to let a call through. This is how you add a cache, an access check or lazy creation, and the calling code does not change. Python already has a cache for functions: `functools.cache`.

The menu of a restaurant comes from a partner, and each request takes a second. Anna remembered the answer right on the menu page. The partner still complains about the load.

```python
class SlowMenu:
    requests = 0

    def menu(self, restaurant):
        # imagine a second of network time
        self.requests += 1
        return ["Margherita", "Pepperoni"]


slow = SlowMenu()
page_cache = {}


def menu_page(restaurant):
    if restaurant not in page_cache:
        page_cache[restaurant] = slow.menu(restaurant)
    return page_cache[restaurant]


# the bot was written later
def bot_menu(restaurant):
    return slow.menu(restaurant)


for _ in range(50):
    menu_page("Pizza Podil")
    bot_menu("Pizza Podil")
print("requests to the partner:", slow.requests)
```

```text
requests to the partner: 51
```

> 🤔 **Predict first:** the page made one request and the bot made fifty. Where should the cache live, so that neither the page nor the bot has to remember about it?

Between them and the partner. Let us put there an object with the same method `menu`. Nobody will notice the substitution, and it will decide whether to disturb the real service.

## A substitute with the same interface

```python
class PartnerMenuAPI:                            # RealSubject: slow
    def __init__(self):
        self.requests = 0

    def menu(self, restaurant):
        self.requests += 1                       # imagine a second of network time
        return {"Pizza Podil": ["Margherita", "Pepperoni"]}[restaurant]


class CachedMenu:                                # Proxy: the same interface
    def __init__(self, real):
        self.real = real
        self.cache = {}

    def menu(self, restaurant):
        if restaurant not in self.cache:
            self.cache[restaurant] = self.real.menu(restaurant)
        return self.cache[restaurant]


class GuardedMenu:                               # protection proxy
    def __init__(self, real, allowed):
        self.real, self.allowed = real, allowed

    def menu(self, restaurant):
        if restaurant not in self.allowed:
            raise PermissionError(f"{restaurant}: no contract")
        return self.real.menu(restaurant)


api = PartnerMenuAPI()
menu = CachedMenu(api)
for _ in range(50):
    menu.menu("Pizza Podil")
print("requests to the API:", api.requests)

try:
    GuardedMenu(menu, allowed={"Borscht & Co"}).menu("Pizza Podil")
except PermissionError as error:
    print("PermissionError:", error)
```

> 🤔 **Predict first:** the page asks for the menu 50 times. How many requests does the slow API receive?

```text
requests to the API: 1
PermissionError: Pizza Podil: no contract
```

<details markdown="1">
<summary>Check yourself</summary>

One. The proxy gave the other 49 answers from its own dictionary.

</details>

Proxies can be stacked: `GuardedMenu(CachedMenu(PartnerMenuAPI()))` first checks permissions, then looks in the cache, and only then goes to the network.

An object that stands in front of the real one and decides whether to let the call through is called a **proxy**.

## Proxy: roles and diagram

| Card | |
|---|---|
| **Intent** | Put a substitute with the same interface in front of an object in order to **control access** to it |
| **Task in "Smachno + Taxi"** | Restaurant menus come from a slow partner API (one second per request). The page asks for the same menu dozens of times a minute |
| **Participants** | `Subject` (the shared interface); `RealSubject` (the real, slow service); `Proxy` (the same interface; decides whether and when to call the real one) |
| **Kinds** | **caching** (remember the answer); **virtual** (lazy initialization: create a heavy object on first use); **protection** (check permissions); **remote** (a local object that goes over the network); **logging** |
| **When to use it** | access to an object has to be limited, delayed, cached or counted, and the client should not know about it |
| **When not to use it** | `functools.cache` on a function already does the same |
| **The Pythonic way** | `@cache` / `@lru_cache`, a lazily computed property (`functools.cached_property`), `__getattr__` to delegate the whole interface |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Subject {
        <<interface>>
        +request()
    }
    class RealSubject {
        +request()
    }
    class Proxy {
        -RealSubject real
        +request()
    }
    Client --> Subject
    Subject <|.. RealSubject
    Subject <|.. Proxy
    Proxy --> RealSubject : controls access
```

**In "Smachno + Taxi":**

```mermaid
sequenceDiagram
    participant C as Page
    participant P as CachedMenu
    participant R as PartnerMenuAPI
    C->>P: menu("Pizza Podil")
    alt not in the cache
        P->>R: menu("Pizza Podil")
        R-->>P: ["Margherita", ...]
        P->>P: save to the cache
    else in the cache
        P->>P: take from the cache
    end
    P-->>C: ["Margherita", ...]
```

## Check your understanding

<details markdown="1">
<summary>The restaurant updates its menu. What does the customer see?</summary>

The old menu: this cache never expires. It needs a time limit or a reset after changes.

</details>

<details markdown="1">
<summary>Is there a difference between <code>GuardedMenu(CachedMenu(api))</code> and <code>CachedMenu(GuardedMenu(api))</code>?</summary>

Yes. In the second version the rights are checked only the first time, and then the cache answers. If the contract ends, the menu is still served.

</details>

<details markdown="1">
<summary>A proxy and a decorator keep the same interface. How do you tell them apart?</summary>

By the purpose: a proxy controls access to an object, and a decorator adds behaviour to it.

</details>

**Change one requirement.** The menu must be refreshed at least once an hour. Which single class changes? Will the page and the bot find out about it?

**What comes next.** An adapter, a decorator, a proxy and a facade look almost the same in code. How to tell them apart: [wrappers compared](comparison.md).

<!-- links -->

## Related pages and links

- **In this book:** [Decorator Pattern in Python: Example and @decorator](decorator.md) · [Flyweight Pattern in Python: Example That Saves Memory](flyweight.md) · [Adapter vs Decorator vs Proxy vs Facade in Python](comparison.md)
- **Python Fundamentals:** [Properties and special methods](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/)
- **Notes Chat App (Django):** [Caching in Django](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_cache_full/)
- **News Hub (FastAPI):** [Стратегії кешу](https://nikoriak.dev/news_hub/06_middleware_cache_jobs/caching/) (in Ukrainian)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [the Python data model](https://docs.python.org/3/reference/datamodel.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/proxy)
