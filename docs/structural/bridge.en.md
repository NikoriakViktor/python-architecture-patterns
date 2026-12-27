---
title: "Bridge Pattern in Python: Example and UML Diagram"
description: "The Bridge pattern in Python: two independent directions of change without an explosion of subclasses. An example with messages, UML, composition."
---

# Bridge Pattern in Python: Example and UML Diagram

**In short.** A bridge splits two things that change independently, for example the kind of message and the delivery channel, into two hierarchies and joins them with composition. Instead of a class for every combination you get addition: a new channel is one class. If there is one direction of change, a bridge is needless.

"Smachno" writes to customers in Telegram and sends SMS. There is a class for every combination, because that was the fastest way.

```python
class OrderReadyTelegram:
    def send(self, customer):
        return f"telegram @{customer}: your order is on its way"


class OrderReadySMS:
    def send(self, customer):
        return f"sms {customer}: your order is ready"


print(OrderReadyTelegram().send("olena"))
print(OrderReadySMS().send("olena"))

# ready, promo, driver has arrived
kinds, channels = 3, 3
print("classes:", kinds * channels, "| with Viber:", kinds * (channels + 1))
```

```text
telegram @olena: your order is on its way
sms olena: your order is ready
classes: 9 | with Viber: 12
```

> 🤔 **Predict first:** Iryna changed the text in Telegram, and the SMS kept the old one. Viber is added, and that means three more classes. How many separate ideas are there in the name `OrderReadyTelegram`?

Two: **what** to say and **how** to deliver it. They change independently, so let them live apart, and one reference will connect them.

## Two axes, one link between them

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

> 🤔 **Predict first:** there are 3 kinds of notifications and 4 channels. How many classes do you need with inheritance, and how many with a bridge?

```text
telegram @olena: olena, your order is on its way to you!
sms Olena: Olena, your order is…
telegram @taras: −20% on pizza until Sunday
```

<details markdown="1">
<summary>Check yourself</summary>

With inheritance 3 × 4 = 12. With a bridge 3 + 4 = 7, plus the shared `Notification`.

</details>

The reference `self.channel` is the **bridge**. Instead of the multiplication `3 × 4` there is now the addition `3 + 4`.

## Bridge: roles and diagram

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

## Check your understanding

<details markdown="1">
<summary>We add e-mail. Which notification classes change?</summary>

None. You need one class, `Email`, with a method `deliver`.

</details>

<details markdown="1">
<summary>Why does <code>SMS</code> cut the text and not <code>OrderReady</code>?</summary>

The length limit belongs to the channel. If the kind of notification knew it, every kind would repeat the check.

</details>

<details markdown="1">
<summary>How does a bridge differ from a strategy if the code looks alike?</summary>

In its purpose. A strategy replaces one algorithm, and a bridge separates two directions that grow on their own.

</details>

**Change one requirement.** Promo messages may be sent only in the daytime, and order messages at any time. On which axis does this rule live?

**What comes next.** Here an object holds one other object. And when there is a whole tree inside: [composite](composite.md).

<!-- links -->

## Related pages and links

- **In this book:** [Strategy Pattern in Python: Example Instead of if/elif](../behavioral/strategy.md) · [Adapter Pattern in Python: Example and UML](adapter.md) · [OOP Principles in Python: Examples, Composition or Inheritance](../foundations/oop_principles.md)
- **Python Fundamentals:** [Composition — combine delivery and discounts](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_composition/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/bridge)
