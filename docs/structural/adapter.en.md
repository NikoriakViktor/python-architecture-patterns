---
title: "Adapter Pattern in Python: Example and UML"
description: "The Adapter pattern in Python: how to connect someone else's interface without changing your own code. An example, UML and a wrapper function."
---

# Adapter Pattern in Python: Example and UML

**In short.** An adapter turns the interface of someone else's class into the one your code expects: other method names, other units, another response format. All the differences live in one class, and the rest of the program does not know about them. For one function a wrapper function is enough.

Anna found a better map service. Its method has a different name, so a condition was added to the price calculation. That same evening Olena was shown a price of 88,800 UAH.

```python
class OwnMap:
    def distance_km(self, a, b):
        return 7.4


# somebody else's code
class NewMap:
    def route(self, origin, destination):
        return {"meters": 7400, "seconds": 900}


def price(routes, a, b):
    if isinstance(routes, NewMap):
        km = routes.route(a, b)["meters"]
    else:
        km = routes.distance_km(a, b)
    return round(km * 12)


print(price(OwnMap(), "Podil", "Obolon"), price(NewMap(), "Podil", "Obolon"))
```

```text
89 88800
```

> 🤔 **Predict first:** somebody forgot to divide the metres by a thousand. The distance is also needed for the travel time and for the report. How many such `if`s will there be, and who will remember about the metres in each of them?

The price calculation is not to blame for the new service's different names and units. Let one object **translate** the foreign language into ours, and the rest of the code will not even learn about the change.

## A translator between two interfaces

```python
class GeoMapsAPI:                                   # external code: we do not touch it
    ROUTES = {("Podil", "Obolon"): 7400, ("Podil", "Center"): 2100}

    def route(self, origin, destination):
        return {"meters": self.ROUTES[(origin, destination)], "seconds": 900}


class GeoMapsAdapter:                               # our interface on top of theirs
    def __init__(self, api):
        self.api = api

    def distance_km(self, a, b):
        return self.api.route(origin=a, destination=b)["meters"] / 1000


class PriceCalculator:
    PER_KM = 12

    def __init__(self, routes):                     # expects anything with distance_km
        self.routes = routes

    def price(self, a, b):
        return round(self.routes.distance_km(a, b) * self.PER_KM)


calc = PriceCalculator(GeoMapsAdapter(GeoMapsAPI()))
print(calc.price("Podil", "Obolon"), calc.price("Podil", "Center"))
```

> 🤔 **Predict first:** it is 7400 metres from Podil to Obolon, and a kilometre costs 12 UAH. What is the price, and who converts metres to kilometres?

```text
89 25
```

<details markdown="1">
<summary>Check yourself</summary>

89 UAH: 7.4 × 12 = 88.8, and `round` rounds it. The adapter converts the metres. The calculator knows nothing about them.

</details>

`PriceCalculator` knows nothing about meters and dictionaries. If the provider changes tomorrow, we write a new adapter, and the calculator stays the same.

Such a translator is called an **adapter**, like a travel plug: the device has not changed, and neither has the wall.

## Adapter: roles and diagram

| Card | |
|---|---|
| **Intent** | Convert the interface of someone else's class into the one our code expects |
| **Task in "Smachno + Taxi"** | Our code gets the distance through `distance_km(a, b)`. The new map service has only `route(origin, destination)` and returns **meters** in a dictionary. We cannot change someone else's code |
| **Participants** | `Target` (the interface the client expects); `Adaptee` (the external class with an inconvenient interface); `Adapter` (implements `Target`, calls `Adaptee` inside and translates the data) |
| **When to use it** | a third-party library, old code, an external API with different names or units; replacing a provider without changes in the rest of the code |
| **When not to use it** | you can change the interface yourself: then just change it |
| **The Pythonic way** | for one function, a wrapper function or a `lambda`; for a class, composition, as below |

**The canonical GoF structure:**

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
    Adapter o-- Adaptee : delegates
```

**In "Smachno + Taxi":**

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
    P->>A: distance_km("Podil", "Obolon")
    A->>G: route(origin="Podil", destination="Obolon")
    G-->>A: {"meters": 7400, "seconds": 900}
    A-->>P: 7.4
```

## Check your understanding

<details markdown="1">
<summary>What happens if you give the calculator <code>GeoMapsAPI()</code> itself?</summary>

`AttributeError`: the foreign class has no method `distance_km`.

</details>

<details markdown="1">
<summary>A new provider returns miles. Where is the change?</summary>

In a new adapter. `PriceCalculator` still receives kilometres.

</details>

<details markdown="1">
<summary>How does an adapter differ from a facade?</summary>

An adapter fits one object to an interface that is already expected. A facade invents a new simple entrance to several objects.

</details>

**Change one requirement.** Sometimes the new service does not know the route and returns an empty dictionary. Who should turn this into a clear error: the adapter or the calculator?

**What comes next.** An adapter helps when classes already do not fit. And if you can see in advance that things will grow in two directions: [bridge](bridge.md).

<!-- links -->

## Related pages and links

- **In this book:** [Facade Pattern in Python: Example and UML](facade.md) · [Proxy Pattern in Python: Cache and Access Control Example](proxy.md) · [Clean Architecture in Python: Example with Ports and Adapters](../foundations/clean_architecture.md)
- **Python Fundamentals:** [Composition — combine delivery and discounts](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_composition/)
- **Python documentation:** [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/adapter)
