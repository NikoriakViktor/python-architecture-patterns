---
title: "Bridge Pattern in Python: Example and UML Diagram"
description: "The Bridge pattern in Python: two independent directions of change without an explosion of subclasses. An example with messages, UML, composition."
---

# Bridge Pattern in Python: Example and UML Diagram

## Thursday. How many times do we have to move the gate? { #gate-notices }

On Thursday morning Solomiia pulled two cardboard coffee sleeves out of her pocket. On one Taras had drawn [yesterday’s side gate](adapter.md#gate). On the other he’d written, “Could you find it without a map?”

“What did you tell him?” Anna asked.

“That I could. But he should show me again on Friday.”

Solomiia flattened the first sleeve with her palm and laid it beside the driver’s printout.

“This is why I brought it. Look where we’re sending him.”

On paper it said “Meet at the main gate.” The chat preview said “Meet at the side gate by the pharmacy.”

Anna recognised yesterday’s edit. She’d asked the agent to clarify the meeting point, checked the chat and closed the task.

“I’ll fix the paper version now. I asked for a separate class for each case myself. So nobody changing the printout could accidentally break the chat.”

Solomiia turned the screen towards her. Four names.

| | Chat | Driver’s slip |
|---|---|---|
| Where to meet | `AccessChat` | `AccessSlip` |
| When to collect | `PickupChat` | `PickupSlip` |

“Could we have those on the dispatch board too?” Marta Petrivna asked from the doorway.

Anna added two classes.

“And I’d like to see how many kits they’ve confirmed. Wherever I look.”

Anna added three more. The last one ran off the edge of the sheet.

“Now show me where you’d fix the gate,” Solomiia said.

Anna touched the first cell. The second. The third.

“I could give everything about access a common parent. Then I’d only have to fix it once.”

“And if we need bigger print on every paper slip?”

Anna circled the column. She tried drawing a tree starting with paper. Now the meeting point was scattered across three branches again.

“Why does the column fall apart every time I save the row?”

She flipped the sheet over and drew the very same tree. This time she didn’t even finish writing the names.

> Pause here. Which change could you explain to someone who knows nothing about printers? Which would make sense to a printer who’s never been near the pharmacy?

Solomiia picked up the sleeve with the drawing.

“Read this out to me.”

“Meet at the side gate by the pharmacy.”

Solomiia held out her phone.

“Now text me the same thing.”

Anna typed three words and stopped.

“I didn’t have to ring Taras again for a special phone version of where the gate is.”

She cut the strip of message names off the left of the table. Then she cut the channel names off the top. She put “Where to meet” beside “Chat”. She slid it across to “Driver’s slip”.

“These move separately. I can change the meeting point and keep the paper. Or keep the meeting point and give Taras a chat message instead of a slip. Why did I give every cell a name in the first place?”

### What Anna kept from the table

Anna found **two independent axes of change**. The kind of notice determines what to say. The channel determines how to present it. **Bridge** connects them through a reference. A notice receives a channel and hands it the prepared text.

“Shall I throw the table away, then?” Solomiia asked.

“Give it here. I’ll use it to check we haven’t lost anything.”

**Predict first.** Which method should contain the word “meet”? Who needs to know it’s a paper slip? Run these two blocks in order. The time is illustrative. Everything is a preview. Nothing is sent or printed.

```python
class Chat:
    def render(self, text):
        return f"[chat] {text}"


class Slip:
    def render(self, text):
        return f"[paper] {text}"


class Notice:
    def __init__(self, channel):
        self.channel = channel

    def preview(self, stop, value):
        text = self.message(stop, value)
        return self.channel.render(text)


class Access(Notice):
    def message(self, stop, value):
        return f"{stop}: meet at {value}"


class Pickup(Notice):
    def message(self, stop, value):
        return f"{stop}: pickup at {value}"


print(Access(Slip()).preview("B", "side gate by pharmacy"))
print(Access(Chat()).preview("B", "side gate by pharmacy"))
print(Pickup(Chat()).preview("B", "10:30"))
```

```text
[paper] B: meet at side gate by pharmacy
[chat] B: meet at side gate by pharmacy
[chat] B: pickup at 10:30
```

Now fulfil both of Marta Petrivna’s requests. Add the board and the quantity notice. **Leave every class above untouched.** Remember why yesterday’s missing reply couldn’t be replaced by zero.

```python
class Board:
    def render(self, text):
        return f"[board] {text}"


class Quantity(Notice):
    def message(self, stop, value):
        return f"{stop}: confirm quantity" if value is None else f"{stop}: kits = {value}"


cases = [
    (Access, "side gate by pharmacy", "B: meet at side gate by pharmacy"),
    (Pickup, "10:30", "B: pickup at 10:30"),
    (Quantity, 2, "B: kits = 2"),
]
channels = [(Chat, "[chat]"), (Slip, "[paper]"), (Board, "[board]")]
checked = 0
for kind, value, expected in cases:
    for channel, prefix in channels:
        result = kind(channel()).preview("B", value)
        assert result == f"{prefix} {expected}"
        checked += 1

print(checked)
print(Quantity(Board()).preview("B", None))
print(Quantity(Board()).preview("B", 0))
```

```text
9
[board] B: confirm quantity
[board] B: kits = 0
```

### Where did the nine possibilities go?

| Step | One class per pair | Concrete classes across both groups with Bridge |
|---|---:|---:|
| 2 notice types and 2 channels | 4 | 2 + 2 = 4 |
| Add the board | 6 | 2 + 3 = 5 |
| Add the quantity | 9 | 3 + 3 = 6 |
| Suppose we add email too | 12 | 3 + 4 = 7 |

Count the shared base class `Notice` separately on the right. At the first step we actually have more classes with it. The benefit comes when we change a rule in one place or add a new channel. Nine combinations still give us nine checks.

**Try to break it.** Have the board show only the first 12 characters of the message. Which check catches it? Will the driver know about the pharmacy? If a channel can’t fit the text, agree on a way to preserve the meaning or reject the preview. Silently dropping part of an address is unacceptable.

“Will this go up on the board in the corridor too?” Marta Petrivna asked.

“That’s a different board. Who can see it?”

“Anyone who walks in.”

Anna put down the scissors.

“Then we need to decide what we’re allowed to put there first.”

Being able to combine two parts doesn’t give you permission to use the combination. All three channels in the exercise are internal. A public board needs a separate check on permitted combinations.

### Try it without the table

1. **Photo studio.** Portraits and collages can go on a screen or to a printer. Tomorrow the studio adds calendars, then a projector. What should know where the photos go, and what should know how to output the image?
2. **River basin map.** Catchment boundaries and water levels at gauges must appear in a browser and a PDF report. Where do you decide what a dot’s colour means? Where do you draw the circle? What changes if the PDF has no hover tooltips?
3. **One note.** You need to print “The attendant has the key” just once. What second axis of change can you actually see?

<details markdown="1">
<summary>Check your reasoning</summary>

The layout places the photos. The device outputs the finished composition. The thematic layer defines the meaning of a colour, and the renderer draws it. A value available only on hover in the browser needs a label or table in the report. When channels differ substantially in capability, check whether their shared operations suffice. For a single note, just print it.

</details>

Yesterday **Adapter** reconciled existing interfaces. Today Anna chose a boundary between two things she expects to change independently. A chat service with an awkward interface could use an adapter at one end of the bridge.

Solomiia folded the second sleeve and slipped it into her pocket.

“Do you actually remember the way to that café?” Anna asked.

“I spent half a year waiting for lectures there.”

## From Anna’s old notebook. Two versions of one order

Smachno notified customers by Telegram and SMS. Compare the two messages. Which one might send Olena out of the house too early? These examples run separately and send no real notifications.

```python
class OrderReadyTelegram:
    def send(self, customer):
        return f"telegram @{customer}: your order is on its way"


class OrderReadySMS:
    def send(self, customer):
        return f"sms {customer}: your order is ready"


print(OrderReadyTelegram().send("olena"))
print(OrderReadySMS().send("olena"))

# ready, promo, driver has arrived × Telegram, SMS, email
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
        return f"sms {customer}: {text}"


class Notification:
    def __init__(self, channel):
        self.channel = channel                      # the bridge to the second hierarchy

    def send(self, customer):
        return self.channel.deliver(customer, self.text(customer))


class OrderReady(Notification):
    def text(self, customer):
        return f"{customer}, your order is ready!"


class Promo(Notification):
    def text(self, customer):
        return "−20% on pizza until Sunday"


print(OrderReady(Telegram()).send("olena"))
print(OrderReady(SMS()).send("Olena"))
print(Promo(Telegram()).send("taras"))
```

> 🤔 **Predict first:** there are 3 kinds of notifications and 4 channels. How many concrete classes do you need with one class per pair? With Bridge?

```text
telegram @olena: olena, your order is ready!
sms Olena: Olena, your order is ready!
telegram @taras: −20% on pizza until Sunday
```

<details markdown="1">
<summary>Check yourself</summary>

One per pair gives 3 × 4 = 12. With a bridge 3 + 4 = 7, plus the shared `Notification`.

</details>

The reference `self.channel` is the **bridge**. Instead of the multiplication `3 × 4` there is now the addition `3 + 4`.

## Bridge: roles and diagram

| Card | |
|---|---|
| **Intent** | Split two independent axes of change into two hierarchies and connect them by composition |
| **Task in "Smachno + Taxi"** | There are different kinds of notifications (order ready, promo, driver arrived), and they go through different channels (Telegram, SMS, email). With one class per pair you need 3 × 3 = 9 classes, and each new channel adds 3 more |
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

    subgraph BAD ["one class per pair: 3 × 3 = 9"]
        direction LR
        A1["ReadyTelegram"] ~~~ A2["ReadySMS"] ~~~ A3["ReadyEmail"]
        B1["PromoTelegram"] ~~~ B2["PromoSMS"] ~~~ B3["PromoEmail"]
        D1["ArrivedTelegram"] ~~~ D2["ArrivedSMS"] ~~~ D3["ArrivedEmail"]
    end
    subgraph GOOD ["bridge: 3 + 3 concrete classes plus a base"]
        direction LR
        N["kinds of notifications<br>Ready · Promo · Arrived"] -- "has a channel" --> C["channels<br>Telegram · SMS · Email"]
    end
    BAD ~~~ GOOD

    class A1,A2,A3,B1,B2,B3,D1,D2,D3 error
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
<summary>Where should we check whether a message fits?</summary>

The channel knows its limits. Here it returns the full text. If a shorter version changes the meaning, the author needs to approve it.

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
