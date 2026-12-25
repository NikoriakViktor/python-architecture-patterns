---
title: "Легковаговик (Flyweight) на Python"
description: "Патерн Flyweight на Python: спільний стан для багатьох об'єктів, економія пам'яті, cache і __slots__."
---

# Легковаговик (Flyweight) на Python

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

<!-- links -->

## Далі за темою

- **У цій книзі:** [Одинак (Singleton) на Python: п'ять способів](../creational/singleton.md) · [Заступник (Proxy) на Python](proxy.md)
- **Python Fundamentals:** [@property, декоратори класів, dunder](https://nikoriak.dev/python-fundamentals/05_oop/07_property_dunder/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [`__slots__`](https://docs.python.org/3/reference/datamodel.html#slots)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/flyweight)
