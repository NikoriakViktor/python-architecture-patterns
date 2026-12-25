---
title: "Заступник (Proxy) на Python"
description: "Патерн Proxy на Python: кеш, права доступу й відкладене створення перед справжнім об'єктом."
---

# Заступник (Proxy) на Python

| Картка | |
|---|---|
| **Намір** | Поставити перед об'єктом замінника з тим самим інтерфейсом, щоб **контролювати доступ** до нього |
| **Задача в «Смачно + Таксі»** | Меню ресторанів приходить із повільного API партнерів (секунда на запит). Сторінка запитує те саме меню десятки разів за хвилину |
| **Учасники** | `Subject` (спільний інтерфейс); `RealSubject` (справжній повільний сервіс); `Proxy` (той самий інтерфейс; вирішує, чи й коли кликати справжній) |
| **Види** | **кешуючий** (запам'ятати відповідь); **віртуальний** (лінива ініціалізація: створити важкий об'єкт при першому зверненні); **захисний** (перевірити права); **віддалений** (локальний об'єкт, що ходить по мережі); **логуючий** |
| **Коли брати** | доступ до об'єкта треба обмежити, відкласти, закешувати чи порахувати, а клієнт не має про це знати |
| **Коли не брати** | `functools.cache` на функції вже робить те саме |
| **Пітонічно** | `@cache` / `@lru_cache`, `@property` з лінивим обчисленням (`functools.cached_property`), `__getattr__` для делегування всього інтерфейсу |

**Канонічна структура GoF:**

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
    Proxy --> RealSubject : контролює доступ
```

**У «Смачно + Таксі»:**

```mermaid
sequenceDiagram
    participant C as Сторінка
    participant P as CachedMenu
    participant R as PartnerMenuAPI
    C->>P: menu("Піца Поділ")
    alt немає в кеші
        P->>R: menu("Піца Поділ")
        R-->>P: ["Маргарита", ...]
        P->>P: зберегти в кеш
    else є в кеші
        P->>P: взяти з кешу
    end
    P-->>C: ["Маргарита", ...]
```

```python
class PartnerMenuAPI:                            # RealSubject — повільний
    def __init__(self):
        self.requests = 0

    def menu(self, restaurant):
        self.requests += 1                       # уявімо секунду мережі
        return {"Піца Поділ": ["Маргарита", "Пепероні"]}[restaurant]


class CachedMenu:                                # Proxy — той самий інтерфейс
    def __init__(self, real):
        self.real = real
        self.cache = {}

    def menu(self, restaurant):
        if restaurant not in self.cache:
            self.cache[restaurant] = self.real.menu(restaurant)
        return self.cache[restaurant]


class GuardedMenu:                               # захисний проксі
    def __init__(self, real, allowed):
        self.real, self.allowed = real, allowed

    def menu(self, restaurant):
        if restaurant not in self.allowed:
            raise PermissionError(f"{restaurant}: немає договору")
        return self.real.menu(restaurant)


api = PartnerMenuAPI()
menu = CachedMenu(api)
for _ in range(50):
    menu.menu("Піца Поділ")
print("запитів до API:", api.requests)

try:
    GuardedMenu(menu, allowed={"Борщ і Ко"}).menu("Піца Поділ")
except PermissionError as error:
    print("PermissionError:", error)
```

> 🤔 **Як думаєш:** сторінка запитала меню 50 разів. Скільки запитів отримав повільний API?

```text
запитів до API: 1
PermissionError: Піца Поділ: немає договору
```

<details markdown="1">
<summary>Перевір себе</summary>

Один. Решту 49 відповідей проксі віддав зі свого словника.

</details>

Проксі можна складати: `GuardedMenu(CachedMenu(PartnerMenuAPI()))` — спершу перевірка прав, потім кеш, потім мережа.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Ресторан оновив меню. Що побачить клієнт?</summary>

Старе меню: цей кеш ніколи не застаріває. Потрібен строк життя або очищення після змін.

</details>

<details markdown="1">
<summary>Чи є різниця між <code>GuardedMenu(CachedMenu(api))</code> і <code>CachedMenu(GuardedMenu(api))</code>?</summary>

Так. У другому варіанті права перевіряють лише за першим разом, далі відповідає кеш. Якщо договір розірвано, меню все одно віддадуть.

</details>

<details markdown="1">
<summary>Проксі й декоратор мають той самий інтерфейс. Як їх розрізнити?</summary>

За наміром: проксі керує доступом до об'єкта, декоратор додає йому поведінку.

</details>

<!-- links -->

## Далі за темою

- **У цій книзі:** [Декоратор (Decorator) як патерн на Python](decorator.md) · [Легковаговик (Flyweight) на Python](flyweight.md) · [Adapter, Decorator, Proxy, Facade: у чому різниця](comparison.md)
- **Python Fundamentals:** [@property, декоратори класів, dunder](https://nikoriak.dev/python-fundamentals/05_oop/07_property_dunder/)
- **Notes Chat App (Django):** [Кешування в Django](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_cache_full/)
- **News Hub (FastAPI):** [Стратегії кешу](https://nikoriak.dev/news_hub/06_middleware_cache_jobs/caching/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [модель даних Python](https://docs.python.org/3/reference/datamodel.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/proxy)
