---
title: "Flyweight Pattern in Python: Example That Saves Memory"
description: "The Flyweight pattern in Python: shared state for many objects, functools.cache, __slots__, a memory measurement, an example and UML."
---

# Flyweight Pattern in Python: Example That Saves Memory

**In short.** A flyweight saves memory when there are very many objects and their data repeats. The same immutable part is stored once and shared by all, and each object keeps its own part separately. In Python a function with `functools.cache` is enough for this. For hundreds of objects you do not need it.

Iryna wants to see all the rides of the day on a map. There are a hundred thousand of them, and every point has its icon and colour. The map opens, but it eats all the memory of the laptop.

```python
class PlainMarker:
    def __init__(self, icon, color):
        self.icon, self.color = icon, color


markers = [PlainMarker("🚕", "yellow") for _ in range(100_000)]
print("objects:", len({id(m) for m in markers}))
print("different in content:", len({(m.icon, m.color) for m in markers}))
```

```text
objects: 100000
different in content: 1
```

> 🤔 **Predict first:** a hundred thousand objects, and all of them say the same thing. What in a point is really its own, and what can be one for all?

Only the coordinates are its own. A yellow taxi is the same everywhere, so one object is enough, and all the points refer to it.

## Shared things apart, own things apart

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

A shared immutable object that thousands of others refer to is called a **flyweight**.

## How much memory it saves

Let us not take it on trust, but measure. `tracemalloc` counts how much memory the code took:

```python
import tracemalloc


def memory(build):
    tracemalloc.start()
    # keep it while we measure
    data = build()
    size = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return size


own = memory(lambda: [PlainMarker("🚕", "yellow") for _ in range(100_000)])
shared = memory(lambda: [marker("🚕", "yellow") for _ in range(100_000)])
print("the shared marker is more than 5 times lighter:", own > 5 * shared)
```

```text
the shared marker is more than 5 times lighter: True
```

In the second case each point costs only a reference in the list. For a hundred points this saving is invisible, so measure first and complicate later.

## Flyweight: roles and diagram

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

**Change one requirement.** Every point must also show the time of the ride. Is it shared state or its own? And the name of the district?

**What comes next.** Here the cache keeps objects. And if you need to remember the answers of a slow service: [proxy](proxy.md).

<!-- links -->

## Related pages and links

- **In this book:** [Singleton Pattern in Python: Five Ways and Their Problems](../creational/singleton.md) · [Proxy Pattern in Python: Cache and Access Control Example](proxy.md)
- **Python Fundamentals:** [Properties and special methods](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [`__slots__`](https://docs.python.org/3/reference/datamodel.html#slots)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/flyweight)
