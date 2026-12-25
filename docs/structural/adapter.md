---
title: "Адаптер (Adapter) на Python"
description: "Патерн Adapter на Python: як під'єднати чужий інтерфейс, не змінюючи свого коду. UML, приклад і функція-обгортка."
---

# Адаптер (Adapter) на Python

| Картка | |
|---|---|
| **Намір** | Перетворити інтерфейс чужого класу на той, якого чекає наш код |
| **Задача в «Смачно + Таксі»** | Наш код рахує відстань через `distance_km(a, b)`. Новий картографічний сервіс має лише `route(origin, destination)` і повертає **метри** в словнику. Чужий код змінити не можна |
| **Учасники** | `Target` (інтерфейс, якого чекає клієнт); `Adaptee` (чужий клас з незручним інтерфейсом); `Adapter` (реалізує `Target`, усередині викликає `Adaptee` і перекладає дані) |
| **Коли брати** | стороння бібліотека, старий код, зовнішній API з іншими назвами чи одиницями; заміна постачальника без змін у решті коду |
| **Коли не брати** | інтерфейс можна змінити самому — просто зміни його |
| **Пітонічно** | для однієї функції — функція-обгортка чи `lambda`; для класу — композиція, як нижче |

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Client
    class Target {
        <<interface>>
        +request()
    }
    class Adapter {
        -Adaptee adaptee
        +request()
    }
    class Adaptee {
        +specific_request()
    }
    Client --> Target
    Target <|.. Adapter
    Adapter o-- Adaptee : делегує
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    direction LR
    class RouteService {
        <<interface>>
        +distance_km(a, b) float
    }
    class GeoMapsAdapter {
        -GeoMapsAPI api
        +distance_km(a, b) float
    }
    class GeoMapsAPI {
        +route(origin, destination) dict
    }
    class PriceCalculator {
        +price(a, b) int
    }
    PriceCalculator --> RouteService
    RouteService <|.. GeoMapsAdapter
    GeoMapsAdapter o-- GeoMapsAPI
```

```mermaid
sequenceDiagram
    participant P as PriceCalculator
    participant A as GeoMapsAdapter
    participant G as GeoMapsAPI
    P->>A: distance_km("Поділ", "Оболонь")
    A->>G: route(origin="Поділ", destination="Оболонь")
    G-->>A: {"meters": 7400, "seconds": 900}
    A-->>P: 7.4
```

```python
class GeoMapsAPI:                                   # чужий код — не чіпаємо
    ROUTES = {("Поділ", "Оболонь"): 7400, ("Поділ", "Центр"): 2100}

    def route(self, origin, destination):
        return {"meters": self.ROUTES[(origin, destination)], "seconds": 900}


class GeoMapsAdapter:                               # наш інтерфейс поверх чужого
    def __init__(self, api):
        self.api = api

    def distance_km(self, a, b):
        return self.api.route(origin=a, destination=b)["meters"] / 1000


class PriceCalculator:
    PER_KM = 12

    def __init__(self, routes):                     # чекає будь-що з distance_km
        self.routes = routes

    def price(self, a, b):
        return round(self.routes.distance_km(a, b) * self.PER_KM)


calc = PriceCalculator(GeoMapsAdapter(GeoMapsAPI()))
print(calc.price("Поділ", "Оболонь"), calc.price("Поділ", "Центр"))
```

> 🤔 **Як думаєш:** від Подолу до Оболоні 7400 метрів, кілометр коштує 12 грн. Яка буде ціна, і хто переведе метри в кілометри?

```text
89 25
```

<details markdown="1">
<summary>Перевір себе</summary>

89 грн: 7,4 × 12 = 88,8, а `round` округлює. Метри переводить адаптер, калькулятор про них не знає.

</details>

`PriceCalculator` нічого не знає про метри й словники. Завтра постачальник зміниться — з'явиться новий адаптер, а калькулятор лишиться тим самим.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Що буде, якщо передати калькулятору сам <code>GeoMapsAPI()</code>?</summary>

`AttributeError`: у чужого класу немає методу `distance_km`.

</details>

<details markdown="1">
<summary>Новий постачальник повертає милі. Де буде зміна?</summary>

У новому адаптері. `PriceCalculator` і далі отримує кілометри.

</details>

<details markdown="1">
<summary>Чим адаптер відрізняється від фасаду?</summary>

Адаптер підганяє один об'єкт під інтерфейс, якого вже чекають. Фасад придумує новий простий вхід до кількох об'єктів.

</details>

<!-- links -->

## Далі за темою

- **У цій книзі:** [Фасад (Facade) на Python](facade.md) · [Заступник (Proxy) на Python](proxy.md) · [Чиста архітектура на Python: шари, порти, адаптери](../foundations/clean_architecture.md)
- **Python Fundamentals:** [Патерн: композиція замість успадкування — ComposedDelivery](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_composition/)
- **Документація Python:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/adapter)
