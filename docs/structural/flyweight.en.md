---
title: "Flyweight Pattern in Python: Example That Saves Memory"
description: "The Flyweight pattern in Python: shared state for many objects, functools.cache, __slots__, a memory measurement, an example and UML."
---

# Flyweight Pattern in Python: Example That Saves Memory

## Sunday. I clicked one { #one-taxi }

On Sunday Anna propped her phone at the far end of the [bench](facade.md#two-coffees), set the timer and sat down beside Maksym. The picture caught two sleeves, the tip of a blue pencil and a narrow strip of empty path.

“Where’s the bench?” Maksym asked.

“Under us. We’ve looked at it twice already. I wanted to see what the view was like from here with both of us in it.”

He zoomed in.

“That’s my pencil.”

“Now you have proof.”

On Monday Iryna asked Anna to put a hundred thousand rides from a single day on a map. Yellow for ordinary taxis, blue for wheelchair-accessible ones. Click a car and a ring should appear around it, with the ride number on the right.

Anna started with a separate object holding the picture and colour for each point. Then she looked at all those identical yellow cars.

“Why am I making the same thing over and over? I’ll make one yellow car for everyone. Three rides should be enough to test it.”

She kept the numbers and coordinates in a separate list. The icon and the selection flag went into a dictionary together.

```python
taxi = {"icon": "🚕", "color": "yellow", "selected": False}
rides = [taxi] * 3
rides[1]["selected"] = True

print([ride["selected"] for ride in rides])
print(rides[0] is rides[1])
```

```text
[True, True, True]
True
```

“I clicked one,” Solomiia said. “The number on the right is eighteen. But seventeen has a ring too. Which ride am I about to open?”

Anna gave each ride its own copy of the dictionary. The extra rings disappeared. She was back to a hundred thousand dictionaries.

“I’ll put the ride number in the key. That’ll keep them apart.”

She wrote “yellow, 17”, “yellow, 18”, “yellow, 19”. Slowly she crossed out the numbers and put coordinates in their place.

“Those two picked people up outside the same pharmacy,” Solomiia reminded her.

Anna put down the pencil.

“The moment I distinguish one ride from another, I lose all the savings. The moment I let them be the same, I can’t pick just one. I can see both the colour and the ring on the icon. What makes one part of the icon and the other something else?”

> Cover the numbers and coordinates. What could you print in advance, before the first ride? What would you still be unable to tell after the last ride until Solomiia touched the screen?

Solomiia took out her library card. After the children’s reading, the library had let the children stamp their own bookmarks. A slightly crooked owl sat on the back of her card too.

“Taras was concentrating so hard on getting it straight he bit his tongue.”

Anna put two sheets of paper side by side and drew an owl on each. She circled one in blue.

“If I put the circle on the stamp, every owl I stamp from now on will have a circle. I want to circle just this one impression.”

She drew a line down the middle of the page.

“On the left, everything I can make in advance. The taxi picture and the colour. On the right, what belongs to a particular ride. Its number, its location and whether Solomiia picked it. Even if two cars stood in exactly the same place, I can still circle just one.”

“How many stamps will you order?”

“Two. And a hundred thousand places to use them.”

The shared object Anna has just separated from the individual ride is called a **Flyweight**.

## Shared things apart, own things apart

The style, `MarkerType`, holds **intrinsic state**. It makes sense without a ride. The point, `Point`, holds state **extrinsic** to the style. For now only one person is looking at the map.

Predict two answers before running the code. Are rides 17 and 18 the same object? What about their styles?

```python
from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True, slots=True)
class MarkerType:
    icon: str
    color: str


@cache
def marker(icon, color):
    return MarkerType(icon, color)


@dataclass(slots=True)
class Point:
    ride_id: int
    lat: float
    lon: float
    kind: MarkerType
    selected: bool = False


a = Point(17, 49.84, 24.03, marker("🚕", "yellow"))
b = Point(18, 49.84, 24.03, marker("🚕", "yellow"))
b.selected = True

print(a is b, a.kind is b.kind)
print(a.selected, b.selected)
print(a.kind == MarkerType("🚕", "yellow"))
```

```text
False True
False True
True
```

The `is` operator checks whether two references lead to the same object. Here `==` compares field values. The new style on the final line has the same values even though it was created separately.

`@cache` remembers the function result for each pair of arguments. With `frozen=True`, ordinary assignment to the style fields is blocked. Both fields here are immutable strings. A list inside a frozen instance could still be mutated.

### A hundred thousand rides

Every fourth car is blue. The coordinates form a synthetic grid. How many style objects should remain after selecting one car?

```python
def build(make_style, count=100_000):
    points = []
    for i in range(count):
        color = "blue" if i % 4 == 3 else "yellow"
        lat = 49.8 + (i // 400) / 10_000
        lon = 24.0 + (i % 400) / 10_000
        points.append(Point(i, lat, lon, make_style("🚕", color)))
    return points


points = build(marker)
points[1].selected = True
print(len(points), len({id(p.kind) for p in points}))
print(sum(p.selected for p in points))
print(points[0].kind is points[3].kind)
```

```text
100000 2
1
False
```

“What if we use just the picture as the key?” Solomiia asked.

“The blue and yellow cars have the same picture. Whichever gets into the cache first will decide the colour for both.”

An incomplete key mixes different styles. An overly specific key, say one including a unique ride number, creates a separate entry for each ride. Since `@cache` has no size limit, the number of possible keys matters.

## How much memory it saves

“Fifty thousand times less?” Solomiia had divided a hundred thousand by two.

“We counted the stamps. What about the paper?”

We build the same points twice. First we pass the `MarkerType` constructor, then the `marker` function. Both versions use `slots=True`, keeping the effect of `__slots__` on field storage the same. We clear the cache before measuring. Run the blocks in order in one Python 3.10 or later session.

```python
import gc
import tracemalloc


def measure(make_style):
    marker.cache_clear()
    gc.collect()
    tracemalloc.start()
    try:
        data = build(make_style)
        current, peak = tracemalloc.get_traced_memory()
        return current, peak
    finally:
        tracemalloc.stop()


own, own_peak = measure(MarkerType)
shared, shared_peak = measure(marker)
print(shared < own)
print(marker.cache_info().misses, marker.cache_info().hits)
```

```text
True
2 99998
```

In a test on CPython 3.12.16, individual styles gave **19.83 MiB** and shared styles **15.25 MiB**, a difference of about 4.58 MiB. Run `print(own / 2**20, shared / 2**20)` after the block to see your own numbers.

Here `tracemalloc` reports tracked Python allocations while the list is still alive. We record the peak separately. Results depend on the environment. We didn’t measure browser tab memory or map rendering speed. The two cache misses correspond to two styles created in this sequential run. The other 99,998 lookups found an existing style.

## Flyweight: roles and diagram

| Role | In the example |
|---|---|
| Intrinsic state | `MarkerType` holds the icon and colour |
| Factory | `marker(icon, color)` returns a shared style by key |
| Context | `Point` holds the ride number, coordinates, selection and a reference to the style |
| When to use it | Measurements show significant costs from repeated objects |
| When to skip it | Every style differs or the cache costs more than it saves |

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

**The first four points before selection**

```mermaid
flowchart LR
    A["Point 0"] --> Y["🚕 yellow"]
    B["Point 1"] --> Y
    C["Point 2"] --> Y
    D["Point 3"] --> U["🚕 blue"]
    classDef shared fill:#e3f2fd,stroke:#1565c0,color:#1a1a1a
    class Y,U shared
```

## Check your understanding

### When identical values need separate homes

1. **Theatre.** Two people have tickets to the same performance. Could you store row, seat and admission status on the shared poster? What would happen after the first scan?
2. **Print shop.** The word “mama” contains two copies of “m” in the same typeface and size. An editor highlights the second one. What can stay shared?
3. **River gauges.** Two gauges both report a water level of 120 cm. Does that reading belong in the icon style? What happens when one rises to 135 cm?
4. **Two dispatchers.** Solomiia selects ride 18. Anna opens the same map on another computer. Where should the selection live now?

<details markdown="1">
<summary>Compare your reasoning with Anna’s</summary>

The poster is shared. The seat and admission status belong to the ticket for a particular performance. Otherwise the first visitor could invalidate someone else’s ticket.

The glyph outline can be reused with the same rendering settings. Each occurrence has its own position. Selection belongs to the current editor view.

The gauges can share a map symbol. The value, time and station code belong to the observation. Equal readings today don’t tie tomorrow’s measurements together.

If the server shares one model between viewers, remove `selected` from the shared points. For single selection, each map window can keep its own `selected_ride_id` and compare it with the ride number when drawing.

</details>

**Change one requirement.** A correction comes in for the second car’s type. How can you change just its style and keep the first car yellow?

```python
first, second = build(marker, 2)
second.kind = marker("🚕", "blue")
print(first.kind.color, second.kind.color)
print(first.kind is second.kind)
```

```text
yellow blue
False
```

Anna closed the map. On her phone was a photo of two owl bookmarks. On one Taras had written “Seven tonight?” On the other Solomiia had drawn an arrow towards the familiar café and written “6:45”.

“Why earlier?” Anna asked.

“I’d like to be the first to get there for once.”

A minute later Iryna wrote. “Our partner says we keep requesting the same menu. Didn’t you already save it?”

**Next.** Where else besides the menu page does the program call the partner? [Proxy](proxy.md#menu-calls).

<!-- links -->

## Related pages and links

- **In this book:** [Singleton Pattern in Python: Five Ways and Their Problems](../creational/singleton.md) · [Proxy Pattern in Python: Cache and Access Control Example](proxy.md)
- **Python Fundamentals:** [Properties and special methods](https://nikoriak.dev/python-fundamentals/en/05_oop/07_property_dunder/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [`__slots__`](https://docs.python.org/3/reference/datamodel.html#slots)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/flyweight)
