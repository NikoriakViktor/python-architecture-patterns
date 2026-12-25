---
title: "Flyweight pattern in Python"
description: "The Flyweight pattern in Python: shared state for many objects, less memory, cache and __slots__."
---

# Flyweight pattern in Python

| Card | |
|---|---|
| **Intent** | Keep millions of small objects by sharing their **common immutable state** |
| **Task in "Smachno + Taxi"** | The city map shows 100,000 ride points for one day. Each point has coordinates (unique) and a "marker type": an icon, a color and a caption (there are only 3 kinds). Storing the icon in every point wastes memory |
| **Participants** | `Flyweight` (the intrinsic, shared, **immutable** state: the marker type); `FlyweightFactory` (returns an already created flyweight by its key); `Context` (the extrinsic, unique state: coordinates + a reference to the flyweight) |
| **When to use it** | there are very many objects, and most of their state is repeated |
| **When not to use it** | there are only hundreds of objects: the savings are not worth the complexity |
| **The Pythonic way** | a caching factory (`functools.cache`), `__slots__`, tuples; Python shares small integers and interned strings in the same way |

**The canonical GoF structure:**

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
    Context --> Flyweight : shared
```

**In "Smachno + Taxi"**, as an object diagram: many points, few markers (two of the three kinds are shown):

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    P1["point 1<br>50.46, 30.51"] --> T["taxi : MarkerType<br>🚕 yellow"]
    P2["point 2<br>50.45, 30.52"] --> T
    P3["point 3<br>50.44, 30.50"] --> F["food : MarkerType<br>🍲 green"]
    P4["… 99,997 more points"] --> T
    P4 --> F

    class P1,P2,P3,P4 step
    class T,F success
```

```python
from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True)                       # immutable, so it can be shared
class MarkerType:
    icon: str
    color: str


@cache                                        # FlyweightFactory
def marker(icon, color):
    return MarkerType(icon, color)


class Point:
    __slots__ = ("lat", "lon", "kind")        # no __dict__, less memory

    def __init__(self, lat, lon, kind):
        self.lat, self.lon, self.kind = lat, lon, kind


points = [Point(50 + i / 1e5, 30.5, marker("🚕", "yellow") if i % 3 else marker("🍲", "green"))
          for i in range(100_000)]
kinds = {id(p.kind) for p in points}
print(len(points), "points,", len(kinds), "marker objects")
print(marker("🚕", "yellow") is points[1].kind)
```

> 🤔 **Predict first:** there are 100,000 points. How many `MarkerType` objects does the program create?

```text
100000 points, 2 marker objects
True
```

<details markdown="1">
<summary>Check yourself</summary>

Two, because the example has two kinds of markers. `@cache` returns the object that already exists for the same values.

</details>

## Check your understanding

<details markdown="1">
<summary>Why must <code>MarkerType</code> be immutable?</summary>

Tens of thousands of points share one object. A new colour in one of them would repaint them all.

</details>

<details markdown="1">
<summary>What changes if you remove <code>@cache</code>?</summary>

The markers stay equal by value, but every point gets its own object. The saving is gone.

</details>

<details markdown="1">
<summary>Why can't the coordinates go into the flyweight?</summary>

Every point has its own, so there is nothing to share. Only what repeats goes into the shared part.

</details>

<!-- links -->

## Related pages and links

- **In this book:** [Singleton in Python: five ways and their problems](../creational/singleton.md) · [Proxy pattern in Python](proxy.md)
- **Python Fundamentals:** [Properties and special methods](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [`__slots__`](https://docs.python.org/3/reference/datamodel.html#slots)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/flyweight)
