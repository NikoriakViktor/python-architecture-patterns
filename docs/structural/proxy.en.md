---
title: "Proxy Pattern in Python: Cache and Access Control Example"
description: "The Proxy pattern in Python: a cache, access rights and lazy creation in front of the real object. An example and a UML diagram."
---

# Proxy Pattern in Python: Cache and Access Control Example

## Monday. Who made call number fifty-one? { #menu-calls }

“[I did save it](flyweight.md#one-taxi),” Anna told Iryna. “I opened the page fifty times myself. One request reached our partner.”

“Then why did he send me fifty-one lines?”

Anna was halfway through typing “ask them to check their counter” when Solomiia held out her phone.

“I opened it fifty times too. You asked me to check that the prices matched.”

“Let me see which browser you’re using.”

“I’m in the bot.”

Anna deleted her reply.

Recreate their test in one Python session. Run the five blocks in order. There are no network calls. The page separates dishes with a vertical bar. The bot puts each dish on a new line. Keep an eye on those first two functions. We won’t edit them again.

```python
def menu_page(source, restaurant):
    return " | ".join(source.menu(restaurant))


def bot_menu(source, restaurant):
    return "\n".join(source.menu(restaurant))


class PartnerMenuAPI:
    def __init__(self):
        self.requests = 0
        self.catalog = {"Podil": ("Margherita", "Pepperoni"),
                        "Park": ("Tea",)}

    def menu(self, restaurant):
        self.requests += 1
        return self.catalog[restaurant]


api = PartnerMenuAPI()
saved_pages = {}
for _ in range(50):
    if "Podil" not in saved_pages:
        saved_pages["Podil"] = menu_page(api, "Podil")
    bot_menu(api, "Podil")

print(api.requests)
```

```text
51
```

“I’ll give the bot the saved page,” Anna said.

“Vertical bars and all?”

“Then I’ll save a separate copy for you.”

“When the restaurant drops a pizza, which of us will get the old menu?”

Anna drew two boxes labelled “page” and “bot”. She drew an arrow between them and crossed it out.

“If I give you both one finished answer, somebody has to change how they display the menu. If I keep two, they can disagree. I want you both to ask the way you always do and have just one question reach the restaurant. Where can it possibly be one question when you’re opening two different things?”

Solomiia reminded her it was time to leave for the café. Anna left the boxes empty except for their labels.

> Cover everything before `source.menu(restaurant)` in both functions. At what point have the dishes yet to become either a page or a message?

At 6:45 Solomiia sent a picture of the empty chair opposite her. “Made it here first.” A second photo followed. Taras’s jacket was already on the chair.

“He got here at half past six and went out for flowers. I asked the barista what kind of pie they had today. She didn’t even go to the kitchen. Apparently Taras had already asked.”

Anna read the last sentence again.

“The barista didn’t hand Solomiia somebody else’s receipt. She remembered what they baked today.”

Anna drew a line from each box to the word `menu`.

“Here’s where they still want the same thing. I’ll give them one source with the same method. It can keep the dishes. Each caller already knows how to display them.”

## A substitute with the same interface

Pass one shared object in place of `api`. How many of a hundred calls will reach the partner? Why create the object before the loop?

```python
class CachedMenu:
    def __init__(self, source):
        self.source = source
        self.entries = {}

    def menu(self, restaurant):
        if restaurant not in self.entries:
            self.entries[restaurant] = self.source.menu(restaurant)
        return self.entries[restaurant]

    def invalidate(self, restaurant):
        self.entries.pop(restaurant, None)


api = PartnerMenuAPI()
shared = CachedMenu(api)
for _ in range(50):
    page = menu_page(shared, "Podil")
    chat = bot_menu(shared, "Podil")

print(page)
print(chat)
print(api.requests)
```

```text
Margherita | Pepperoni
Margherita
Pepperoni
1
```

### What if we can no longer show the copy?

Iryna asked her to imagine that the contract with Podil had just expired.

“I’ll take the restaurant off the partner service’s list of approved restaurants,” Anna said.

“Did you just contact that service?”

Anna looked at the solitary one beneath the two versions of the menu.

“No. The better I get at remembering, the less often I check permission.”

She thought of the library reading room. If a folder is already on the librarian’s desk, can the next reader have it without showing a pass?

“I’ll check whether I’m allowed to answer first. Even when I already know the answer.”

Leave the previous menu in the cache. Let the page read it, revoke permission and try to read it through the bot.

```python
class GuardedMenu:
    def __init__(self, source, allowed):
        self.source = source
        self.allowed = allowed

    def menu(self, restaurant):
        if restaurant not in self.allowed:
            raise PermissionError(restaurant)
        return self.source.menu(restaurant)


allowed = {"Podil"}
guard = GuardedMenu(shared, allowed)
print(menu_page(guard, "Podil"))
allowed.remove("Podil")
try:
    bot_menu(guard, "Podil")
except PermissionError:
    print("denied")
else:
    raise AssertionError("access should have been denied")
print(api.requests)
```

```text
Margherita | Pepperoni
denied
1
```

The `allowed` set represents current contracts for one application. The method checks it on every call. The client still asks for a menu. Here the test catches the refusal. An application needs error handling at its interface boundary.

### What does a closed reading room cost?

“How many partner clients had you already created before turning anyone away?” Iryna asked.

Anna found the line `api = PartnerMenuAPI()`.

“One. Even if we never let anybody in today.”

That evening Maksym sent her thumbnails of the three bench photos. Anna tapped the third. Only then did a progress indicator appear.

“Why does the third one stay pixelated for so long?”

“You only just asked for the original.”

Anna reached to open the first one, then stopped.

“I need a way to get the original when I ask for it. Same with the menu. I’ll pass `connect` without parentheses. Whoever gets the first authorised request can add the parentheses.”

Now she recognised what the three solutions shared. The caller sees the familiar method. An object in front of the service decides whether and when to pass the call along. That’s a **Proxy**.

### Three decisions in one call

Start with an empty cache. Park has no contract yet. Then the two clients make a hundred calls between them for Podil. Finally Park gets permission. Predict two numbers at each stage. How many services have been created? How many menu requests have reached them?

```python
class LazyMenu:
    def __init__(self, factory):
        self.factory = factory
        self.instance = None

    def menu(self, restaurant):
        if self.instance is None:
            self.instance = self.factory()
        return self.instance.menu(restaurant)


created = []


def connect():
    service = PartnerMenuAPI()
    created.append(service)
    return service


lazy = LazyMenu(connect)
cache = CachedMenu(lazy)
contracts = {"Podil"}
source = GuardedMenu(cache, contracts)

try:
    menu_page(source, "Park")
except PermissionError:
    print("denied", len(created))
else:
    raise AssertionError("Park has no contract")

for _ in range(50):
    menu_page(source, "Podil")
    bot_menu(source, "Podil")

print(len(created), created[0].requests)
contracts.add("Park")
print(bot_menu(source, "Park"))
print(len(created), created[0].requests)
```

```text
denied 0
1 1
Tea
1 2
```

After the refusal the counts are **0 and 0**. After a hundred authorised calls for one menu they’re **1 and 1**. Another restaurant needs another request, but the same service can handle it. That gives **1 and 2**.

`LazyMenu` remembers the service it created. `CachedMenu` remembers answers by restaurant. `GuardedMenu` checks the contract every time. All we changed for the callers was the object passed to `menu_page` and `bot_menu`.

### There’s cake now. Why isn’t it on the page?

Imagine the kitchen has just added cake. Predict both menu lines. Who should tell the cache that something changed?

```python
created[0].catalog["Park"] = ("Tea", "Cake")
print(menu_page(source, "Park"))
cache.invalidate("Park")
print(menu_page(source, "Park"))
print(len(created), created[0].requests)
```

```text
Tea
Tea | Cake
1 3
```

In the exercise we call `invalidate` manually. An application could do this when it receives an update from the restaurant. If there are no updates, you can limit how long an entry stays valid. Checking expiry on read refreshes the menu only when the next request arrives.

This simulation runs sequentially in one process. Separate servers don’t automatically share this dictionary. A restaurant name is enough as a key only if all authorised readers see the same menu. Different languages or price plans need distinct entries. The tuple of strings prevents a caller from accidentally modifying the shared result.

## Proxy: roles and diagram

| Role | Anna’s solution |
|---|---|
| Shared interface | `menu(restaurant)` returns a tuple of dish names |
| Real service | `PartnerMenuAPI` simulates contacting the partner |
| Protection proxy | `GuardedMenu` can deny a request before reading the cache |
| Caching proxy | `CachedMenu` can answer without sending a request |
| Virtual proxy | `LazyMenu` delays service creation until its first call |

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

**How far does the call travel?**

```mermaid
sequenceDiagram
    participant C as Client
    participant G as GuardedMenu
    participant M as CachedMenu
    participant L as LazyMenu
    participant A as PartnerMenuAPI
    C->>G: menu(restaurant)
    alt no contract
        G-->>C: PermissionError
    else allowed
        G->>M: menu(restaurant)
        opt cache miss
            M->>L: menu(restaurant)
            opt first use
                L->>A: connect()
            end
            L->>A: menu(restaurant)
            A-->>L: dishes
            L-->>M: dishes
        end
        M-->>G: dishes
        G-->>C: dishes
    end
```

## Check your understanding

<details markdown="1">
<summary>What breaks with <code>CachedMenu(GuardedMenu(api, allowed))</code>?</summary>

After the first authorised response the outer cache can return a menu even after the contract is revoked. The revocation test will raise `AssertionError`.

</details>

<details markdown="1">
<summary>What changes if we pass <code>connect()</code> instead of <code>connect</code>?</summary>

The service is created immediately. On the first cache miss `LazyMenu` will try to call the resulting object as a function and get a `TypeError`.

</details>

### Try it outside the restaurant

1. **Family archive.** A screen shows a hundred thumbnails. Someone opens two different originals, then opens the first again. How many full files are fetched on demand if none are retained? What if both are cached?
2. **Reading room.** A researcher received a scan. The next day her pass expired. The scan is still in the service’s memory. What should happen before another copy is issued?
3. **Rainfall map.** A viewer stays in the same area but switches observation hours. Why are tile coordinates `z/x/y` alone an insufficient key?

<details markdown="1">
<summary>Check your reasoning</summary>

Without keeping results, there are three on-demand downloads. Caching both files brings that down to two. Count thumbnails separately.

Check permission every time a copy is requested. Revoking access to the service cannot erase a copy the researcher already received.

Include at least the layer and observation time in the tile key. Otherwise yesterday’s rain could appear under today’s timestamp.

</details>

**Change one requirement.** An answer is valid for less than one hour. Use a controllable clock to test requests after 3,599 and 3,600 seconds. At the hour mark, expect a fresh request. Leave both client functions untouched.

Maksym sent a detail from the third photograph. At the edge of the frame, his sleeve touched hers.

“Shall we print this one?”

“Yes. Just don’t crop out the empty path.”

His code review was waiting in the next tab. Anna had labelled a wrapper “Decorator”. Maksym had left one word. “Proxy?”

**Next.** Cover the class names. What can you tell from the reason each class was written? [Comparing wrappers](comparison.md#intent).

<!-- links -->

## Related pages and links

- **In this book:** [Decorator Pattern in Python: Example and @decorator](decorator.md) · [Flyweight Pattern in Python: Example That Saves Memory](flyweight.md) · [Adapter vs Decorator vs Proxy vs Facade in Python](comparison.md)
- **Python Fundamentals:** [Properties and special methods](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/)
- **Notes Chat App (Django):** [Caching in Django](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_cache_full/)
- **News Hub (FastAPI):** [Стратегії кешу](https://nikoriak.dev/news_hub/06_middleware_cache_jobs/caching/) (in Ukrainian)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [the Python data model](https://docs.python.org/3/reference/datamodel.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/proxy)
