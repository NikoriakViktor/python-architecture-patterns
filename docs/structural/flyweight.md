---
title: "Патерн Легковаговик (Flyweight) на Python: економія пам'яті"
description: "Патерн Легковаговик (Flyweight) на Python: спільний стан для багатьох об'єктів, functools.cache, __slots__, вимір пам'яті, UML."
---

# Патерн Легковаговик (Flyweight) на Python: економія пам'яті

**Коротко.** Легковаговик заощаджує пам'ять, коли об'єктів дуже багато, а дані в них повторюються. Однакову незмінну частину зберігають один раз і ділять між усіма, а власну тримають окремо. У Python для цього вистачає функції з `functools.cache`. Для сотень об'єктів він не потрібен.

Ірина хоче бачити на карті всі поїздки за день. Їх сто тисяч, і кожна точка має свою іконку й колір. Карта відкривається, але вкладка браузера з'їдає всю пам'ять ноутбука.

```python
class PlainMarker:
    def __init__(self, icon, color):
        self.icon, self.color = icon, color


markers = [PlainMarker("🚕", "жовтий") for _ in range(100_000)]
print("об'єктів:", len({id(m) for m in markers}))
print("різних за змістом:", len({(m.icon, m.color) for m in markers}))
```

```text
об'єктів: 100000
різних за змістом: 1
```

> 🤔 **Як думаєш:** сто тисяч об'єктів, і всі кажуть те саме. Що в точці справді своє, а що можна мати одне на всіх?

Свої лише координати. Жовте таксі всюди однакове, тож досить одного об'єкта, на який посилаються всі точки.

## Спільне окремо, своє окремо

```python
from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True)                       # незмінний — можна ділити
class MarkerType:
    icon: str
    color: str


@cache                                        # FlyweightFactory
def marker(icon, color):
    return MarkerType(icon, color)


class Point:
    __slots__ = ("lat", "lon", "kind")        # без __dict__ — менше пам'яті

    def __init__(self, lat, lon, kind):
        self.lat, self.lon, self.kind = lat, lon, kind


points = [Point(50 + i / 1e5, 30.5, marker("🚕", "жовтий") if i % 3 else marker("🍲", "зелений"))
          for i in range(100_000)]
kinds = {id(p.kind) for p in points}
print(len(points), "точок,", len(kinds), "об'єкти маркерів")
print(marker("🚕", "жовтий") is points[1].kind)
```

> 🤔 **Як думаєш:** точок 100 000. Скільки об'єктів `MarkerType` створить програма?

```text
100000 точок, 2 об'єкти маркерів
True
```

<details markdown="1">
<summary>Перевір себе</summary>

Два, бо в прикладі два види маркерів. `@cache` віддає вже створений об'єкт для тих самих значень.

</details>

Спільний незмінний об'єкт, на який посилаються тисячі інших, зветься **легковаговиком**.

## Скільки пам'яті заощаджено

Не вірмо на слово, а виміряймо. `tracemalloc` рахує, скільки пам'яті взяв код:

```python
import tracemalloc


def memory(build):
    tracemalloc.start()
    # тримаємо, поки міряємо
    data = build()
    size = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return size


own = memory(lambda: [PlainMarker("🚕", "жовтий") for _ in range(100_000)])
shared = memory(lambda: [marker("🚕", "жовтий") for _ in range(100_000)])
print("спільний маркер легший більш ніж у 5 разів:", own > 5 * shared)
```

```text
спільний маркер легший більш ніж у 5 разів: True
```

У другому випадку на кожну точку припадає лише посилання у списку. Для сотні точок ця економія непомітна, тож спершу міряй, а потім ускладнюй.

## Легковаговик: ролі й схема

| Картка | |
|---|---|
| **Намір** | Тримати мільйони дрібних об'єктів, ділячи між ними **спільний незмінний стан** |
| **Задача в «Смачно + Таксі»** | Карта міста показує 100 000 точок поїздок за день. Кожна точка має координати (унікальні) і «тип маркера» — іконку, колір, підпис (їх лише 3 види). Зберігати іконку в кожній точці — марнувати пам'ять |
| **Учасники** | `Flyweight` (внутрішній, спільний, **незмінний** стан: тип маркера); `FlyweightFactory` (віддає вже створений легковаговик за ключем); `Context` (зовнішній, унікальний стан: координати + посилання на легковаговик) |
| **Коли брати** | об'єктів дуже багато, а більша частина їхнього стану повторюється |
| **Коли не брати** | об'єктів сотні — економія не варта складності |
| **Пітонічно** | кеш-фабрика (`functools.cache`), `__slots__`, кортежі; так само Python ділить малі цілі й інтерновані рядки |

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class FlyweightFactory {
        -dict cache
        +get(key) Flyweight
    }
    class Flyweight {
        -intrinsic_state
        +operation(extrinsic_state)
    }
    class Context {
        -extrinsic_state
        -Flyweight flyweight
    }
    FlyweightFactory o-- Flyweight
    Context --> Flyweight : спільний
```

**У «Смачно + Таксі»** — діаграма об'єктів: багато точок, кілька маркерів (показано два з трьох видів):

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    P1["point 1<br>50.46, 30.51"] --> T["taxi : MarkerType<br>🚕 жовтий"]
    P2["point 2<br>50.45, 30.52"] --> T
    P3["point 3<br>50.44, 30.50"] --> F["food : MarkerType<br>🍲 зелений"]
    P4["… ще 99 997 точок"] --> T
    P4 --> F

    class P1,P2,P3,P4 step
    class T,F success
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>MarkerType</code> мусить бути незмінним?</summary>

Один об'єкт ділять десятки тисяч точок. Зміна кольору в одній перефарбувала б усі.

</details>

<details markdown="1">
<summary>Що зміниться, якщо прибрати <code>@cache</code>?</summary>

Маркери лишаться рівними за значенням, але кожна точка отримає власний об'єкт. Економія зникне.

</details>

<details markdown="1">
<summary>Чому координати не можна винести в легковаговик?</summary>

У кожної точки вони свої, ділити нічого. У спільну частину йде тільки те, що повторюється.

</details>

**Зміни одну вимогу.** Кожна точка має показувати ще й час поїздки. Це спільний стан чи власний? А назва району?

**Далі.** Тут кеш тримає об'єкти. А якщо запам'ятовувати треба відповіді повільного сервісу: [заступник](proxy.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Одинак (Singleton) на Python: п'ять способів](../creational/singleton.md) · [Патерн Проксі (Proxy, Заступник) на Python: кеш і доступ](proxy.md)
- **Python Fundamentals:** [@property, декоратори класів, dunder](https://nikoriak.dev/python-fundamentals/05_oop/07_property_dunder/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [`__slots__`](https://docs.python.org/3/reference/datamodel.html#slots)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/flyweight)
