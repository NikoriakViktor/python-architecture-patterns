---
title: "Adapter Pattern in Python: Example and UML"
description: "The Adapter pattern in Python: how to connect someone else's interface without changing your own code. An example, UML and a wrapper function."
---

# Adapter Pattern in Python: Example and UML

## Wednesday. What exactly is closed? { #gate }

At eight forty Solomiia put [yesterday’s sheet](../creational/comparison.md#repeat) in front of Anna. Stop B came first. In the margin she’d written “Ask about the gate”.

“You can cross that one off,” Anna said. “We’ve heard from the partner.”

There was a zero beside B on the screen. Solomiia dialled anyway.

“Good morning. It’s Bread Basket. We’re coming over today and… Yes, hang on, let me write that down. On the pharmacy side? How many should we bring, then?”

Solomiia put a two in the empty box. Underneath, in tiny letters, she added “They’ll meet us at the side gate.”

“They’re replacing the hinges on the main gate. The people are there. They’re asking for two kits.”

Anna leaned closer to the monitor.

“Who sent the zero, then?”

### Where the zero came from

The agent had connected the partner’s data to a practice copy of the sheet. There was just one entry for B.

```json
{"gate": "closed"}
```

“I wrote the instruction myself,” Anna remembered. “‘If closed, put zero.’ I thought it meant the distribution point. All right. I’ll take that condition out and keep the quantity from their table.”

She opened the record again.

“Solomiia, where’s the quantity?”

“Under my pencil.”

“Then I’ll take yesterday’s. It was two as well.”

Solomiia covered the two with her thumb.

“I haven’t got through to them yet. How many have they asked for?”

Anna crossed out yesterday’s figure so hard the pencil tip broke.

“Look, I even guessed right. If we’d only checked the result after the call, I’d have signed off on the agent’s work.”

In the margin she wrote “gate closed” three times. Beside the first she put zero, beside the second a two. She left the third blank.

“I’ve got one answer on their side. On ours all three are possible. What am I supposed to write in the program to make it pick the right one?”

> Pause before the hint. Which question could you cross off the sheet **before the call**? Which one must stay, even if you know exactly what every word in the reply means?

Taras, who’d been rummaging through a drawer for a pencil sharpener, put the van keys on the desk.

“Just tell me one thing. Can I drive through that gate?”

“No,” Anna said at once.

“Thanks. That’s all I needed.”

Anna watched him go.

“I answered him without a second thought. And I can’t answer Solomiia from the very same line. Because he asked about the gate.”

She ruled two columns on the sheet. “Is the gate open?” No. “How many kits?” We don’t know yet.

“The partner can keep sending `closed`. Where their data enters our program, I’ll translate it as ‘gate closed’. If they send a quantity, I’ll read that too. We’ll decide here who to call first and what to tell Taras.”

### Where translation ends

Anna has just described **Adapter**. The charity’s program expects to call `reply(stop)` and get a reply with two fields. The partner offers `lookup(code=...)` and returns a dictionary. The adapter translates the call and the values. It has no grounds for turning a missing reply into a refusal.

In this exercise the partner sends quantities as strings of digits from 0 to 9. An absent field or `None` means unknown. The string `"0"` means a confirmed zero. An unfamiliar gate status stays unknown. Only vehicle access through this gate is described here.

**Before running the code**, predict the next step for each row. B is the record before the call. X, Y and Z are fictional test cases. Run the two blocks in order in Python 3.10 or later.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Reply:
    gate_open: bool | None
    kits: int | None


class Partner:
    def __init__(self, rows):
        self.rows = rows

    def lookup(self, code):
        return self.rows[code]


class PartnerAdapter:
    def __init__(self, partner):
        self.partner = partner

    def reply(self, stop):
        row = self.partner.lookup(code=stop)
        gate = {"open": True, "closed": False}.get(row.get("gate"))
        raw = row.get("requested")
        if raw is None:
            return Reply(gate, None)
        if not isinstance(raw, str) or not raw.isascii() or not raw.isdecimal():
            raise ValueError("invalid quantity")
        return Reply(gate, int(raw))


def next_step(source, stop):
    answer = source.reply(stop)
    if answer.kits is None:
        return "ask quantity"
    if answer.kits == 0:
        return "no kits"
    if answer.gate_open is not True:
        return "check access"
    return "review route"


source = PartnerAdapter(Partner({
    "B": {"gate": "closed"},
    "X": {"gate": "closed", "requested": "0"},
    "Y": {"gate": "closed", "requested": "2"},
    "Z": {"gate": "open", "requested": "2"},
}))

for stop in ("B", "X", "Y", "Z"):
    print(stop, next_step(source, stop))
```

```text
B ask quantity
X no kits
Y check access
Z review route
```

“Once we enter two for B, it’ll look just like Y. Why check access again?” Solomiia asked. “I’ve already written down the bit about the side gate.”

“On paper. Show me where in those two fields it says where the pharmacy is and who’ll meet Taras.”

Solomiia ran a fingernail under her note.

“We need to keep that too, then.”

“Yes. And until we have somewhere to put it, I won’t say the route’s ready.”

### Can we swap sources?

Imagine a dispatcher entering confirmed information directly. Here `Desk` gives one fixed reply for test case Y. Try substituting it for the partner service without touching `next_step`.

```python
class Desk:
    def reply(self, stop):
        return Reply(False, 2)


assert source.reply("B") == Reply(False, None)
assert source.reply("X") == Reply(False, 0)
assert source.reply("Y") == Desk().reply("Y")
assert next_step(source, "Y") == next_step(Desk(), "Y") == "check access"

bad = PartnerAdapter(Partner({"X": {"requested": "-1"}}))
try:
    bad.reply("X")
except ValueError as error:
    print(error)
else:
    raise AssertionError("invalid quantity accepted")
```

```text
invalid quantity
```

“So we can change the rule about who to call even if the partner hasn’t changed a thing?” Solomiia asked.

“And if they rename `requested` to `pieces` tomorrow, I’ll only have to change the translation. I want the confirmed-zero test to fail when they do that. Otherwise we’ll start ringing back everyone who’s already answered.”

**Test Anna’s claim.** In row X only, rename `requested` to `pieces`. Run both blocks again. Which line of output changed? Which assertion caught it? If you change the whole source format, update the other examples to match.

### The same trap elsewhere

- **Cinema.** The box office says online sales have ended. Can you tell Maksym there are no seats left? What should you ask the cashier?
- **River gauge.** One instrument reports 125 cm, another 1.25 m. What can you convert if they share a gauge zero? What else do you need if their zeros differ?
- **Map.** A new service returns route lengths in metres. The old calculator expects kilometres. Does the pricing formula have to change? If the service can’t find a route, is the distance zero?

<details markdown="1">
<summary>Check your answers</summary>

Ask about seat availability separately. Divide centimetres by a hundred to get metres. To compare water surface elevations when gauge zeros differ, you need the elevations of both zeros in a common vertical datum. Divide the route length in metres by a thousand. If no route is returned, report that separately to the code that decides whether to quote a price.

</details>

Taras came back with the sharpener. He sharpened Anna’s pencil and slid the sheet over to Solomiia.

“Will you draw me a map to that side gate?”

Solomiia drew the pharmacy, the side gate and two arrows. Then a third arrow pointing the other way.

“What’s that one?”

“That’s for the way back. They do good coffee there.”

“What would you like?”

Beside the third arrow Solomiia wrote “For two.”

## From Anna’s old notebook. How did it come to 88,800 hryvnias?

In an old Smachno exercise Anna connected a different mapping service. Olena saw two prices for the same journey. Try to spot the mistake before running the code. The next two examples run independently.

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
