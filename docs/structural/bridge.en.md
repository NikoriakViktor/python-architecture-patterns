---
title: "Bridge pattern in Python"
description: "The Bridge pattern in Python: two independent directions of change without an explosion of subclasses. UML, code and composition."
---

# Bridge pattern in Python

| Card | |
|---|---|
| **Intent** | Split two independent axes of change into two hierarchies and connect them by composition |
| **Task in "Smachno + Taxi"** | There are different kinds of notifications (order ready, promo, driver arrived), and they go through different channels (Telegram, SMS, email). With inheritance you need 3 × 3 = 9 classes, and each new channel adds 3 more |
| **Participants** | `Abstraction` (a notification; holds a reference to the implementation); `RefinedAbstraction` (a particular kind); `Implementor` (the channel interface); `ConcreteImplementor` (Telegram, SMS) |
| **When to use it** | classes multiply along two axes ("kind × platform", "shape × renderer"); the implementation has to be switched at run time |
| **When not to use it** | there is only one axis of change |
| **The Pythonic way** | the same composition; the channel can even be a function `send(text)` |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph BAD ["inheritance: 3 × 3 = 9 classes"]
        direction LR
        A1["ReadyTelegram"] ~~~ A2["ReadySMS"] ~~~ A3["ReadyEmail"]
        B1["PromoTelegram"] ~~~ B2["PromoSMS"] ~~~ B3["PromoEmail"]
    end
    subgraph GOOD ["bridge: 3 + 3 = 6 classes"]
        direction LR
        N["kinds of notifications<br>Ready · Promo · Arrived"] -- "has a channel" --> C["channels<br>Telegram · SMS · Email"]
    end
    BAD ~~~ GOOD

    class A1,A2,A3,B1,B2,B3 error
    class N,C success
```

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Abstraction {
        -Implementor impl
        +operation()
    }
    class Implementor {
        <<interface>>
        +operation_impl()
    }
    Abstraction <|-- RefinedAbstraction
    Abstraction o-- Implementor : bridge
    Implementor <|.. ConcreteImplementorA
    Implementor <|.. ConcreteImplementorB
```

**In "Smachno + Taxi":**

```mermaid
classDiagram
    direction LR
    class Notification {
        -Channel channel
        +send(customer)
        +text(customer)* str
    }
    class OrderReady
    class Promo
    class Channel {
        <<interface>>
        +deliver(customer, text) str
    }
    Notification <|-- OrderReady
    Notification <|-- Promo
    Notification o-- Channel
    Channel <|.. Telegram
    Channel <|.. SMS
```

```python
class Telegram:
    def deliver(self, customer, text):
        return f"telegram @{customer}: {text}"


class SMS:
    def deliver(self, customer, text):
        return f"sms {customer}: {text[:20]}…"      # SMS messages are shorter


class Notification:
    def __init__(self, channel):
        self.channel = channel                      # the bridge to the second hierarchy

    def send(self, customer):
        return self.channel.deliver(customer, self.text(customer))


class OrderReady(Notification):
    def text(self, customer):
        return f"{customer}, your order is on its way to you!"


class Promo(Notification):
    def text(self, customer):
        return "−20% on pizza until Sunday"


print(OrderReady(Telegram()).send("olena"))
print(OrderReady(SMS()).send("Olena"))
print(Promo(Telegram()).send("taras"))
```

```text
telegram @olena: olena, your order is on its way to you!
sms Olena: Olena, your order is…
telegram @taras: −20% on pizza until Sunday
```

<!-- links -->

## Related pages and links

- **In this book:** [Strategy pattern in Python](../behavioral/strategy.md) · [Adapter pattern in Python](adapter.md) · [OOP principles behind design patterns](../foundations/oop_principles.md)
- **Python Fundamentals:** [Composition — combine delivery and discounts](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_composition/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/bridge)
