---
title: "Domain Events and the Transactional Outbox Pattern in Python"
description: "Domain events in Python: a payment that does not depend on SMS, a simple message bus, an outbox table against lost events and repeated delivery."
---

# Domain Events and the Transactional Outbox Pattern in Python

## Thursday. What was I supposed to tell him at a quarter past nine? { #correction }

At ten the internet came back at Bread Basket. Two messages for Taras were waiting in the queue.

> 09:04 · The van will pick up the bread at 11:00.
>
> 09:37 · The van will pick up the bread at 12:00.

“Good thing we haven’t sent anything yet,” Anna said. “Solomiia, have you called him?”

“He called me. Five to nine. I said ten, like we agreed yesterday. Then he rang again at a quarter past nine.”

“And what did you tell him?”

“Eleven. He swapped shifts with one of the guys for us.”

Anna called Taras herself. While she explained that the van wouldn’t be there until noon, Solomiia took the schedule down from the noticeboard.

“There’s a job for your agent,” Anna said as she hung up. “Have it drop everything except the latest correction. That’ll clear the queue and give us a single time in the report.”

She had the agent try it on a copy. All the log showed was “12:00”.

“Anna, what was I supposed to tell Taras at a quarter past nine?”

“Eleven, of course.”

“Show me how I knew that.”

Anna opened the log. Then she closed it and opened it again.

“Marta Petrivna, you heard the carrier call, didn’t you?”

“Today I did. In a month, when we sit down with them to count how many times we had to rearrange shifts, am I supposed to remember every call?”

Anna restored the first entry and ran the sender against a test inbox. Two messages. She removed the entry. One.

“I need the van to turn up at eleven and not turn up at eleven,” she said at last. “I don’t even know what I’m trying to keep anymore.”

> Pause here. What actually happened at 09:04 if the van hadn’t even set off yet?

Solomiia stood holding the old schedule over the recycling bin.

“Marta Petrivna, do you want this in the folder or back on the board?”

“In the folder. Put the new one on the board.”

“Let me have both for a second,” Anna said.

On the back of the old sheet she wrote “The van arrived at eleven.” She crossed it out.

“At four minutes past nine the carrier **moved the pickup to eleven**. That’s what happened. Half an hour later they moved it again. Solomiia, you told Taras exactly the right thing.”

“Which sheet do I take, then?”

“Both go in the folder. Only the latest goes on the board. And before we text Taras we check the current schedule again. Oh, and when you change the sheet on the board, you don’t need to call him again. I got through.”

Anna took a fresh sheet of paper.

“You know what tripped me up? I wrote ‘Notify Taras’. I should have started by writing down what changed. That alone is enough to make an entry in the log. To make a call we still need to know whether it’s worth making.”

“The pickup time changed” is a **domain event**. “Notify Taras” is a **command**. When several **handlers** each decide how to respond to the same event, we have a simple example of **event-driven architecture**.

### Predict what will survive

[On Wednesday Dmytro and Maksym retried the same correction.](unit_of_work.md#olena) Anna made the test harder. What if revision three arrives before revision two, then arrives again? Will checking for duplicates be enough?

Run this example separately. It replays the morning on a copy before Anna’s call. There’s one trip and one recipient. Both changes have been committed. Imagine a worker reading them from the outbox. `current` holds the current schedule. `inbox` simulates the recipient’s inbox.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class PickupTimeChanged:
    trip: str
    revision: int
    changed_at: str
    time: str


first = PickupTimeChanged("K", 2, "09:04", "11:00")
second = PickupTimeChanged("K", 3, "09:37", "12:00")
current = {"K": second}  # committed schedule
history = {}
inbox = {}


def record(event):
    history[event.trip, event.revision] = (event.changed_at, event.time)


def notify(event):
    if current[event.trip] == event:
        inbox.setdefault((event.trip, event.revision), event.time)


def dispatch(event):
    for handler in (record, notify):
        handler(event)


for item in [second, first, second]:
    dispatch(item)

print(sorted(history.items()))
print(list(inbox.values()))
assert history == {("K", 2): ("09:04", "11:00"), ("K", 3): ("09:37", "12:00")}
assert inbox == {("K", 3): "12:00"}
```

```text
[(('K', 2), ('09:04', '11:00')), (('K', 3), ('09:37', '12:00'))]
['12:00']
```

“What if the agent puts the check at the top of `dispatch`?” Solomiia asked.

“The inbox will pass the test. And once again you won’t be able to prove where you got eleven from. Move over. I want to see that first assertion fail.”

**Try it.** Move the condition from `notify` to `dispatch` before the loop so that it skips stale revisions. Which entry disappears? Put the condition back. Now process revision two while it’s still current, then update the schedule and process revision three. Why should there be two messages in the inbox this time?

The calls here run in sequence. Each trip and revision pair has a fixed message. In a service, the schedule change and the event go into one transaction. Time can still pass between the freshness check and actual delivery. If the schedule changes in that interval, another message may be necessary. Rolling back the database cannot recall a message someone has received.

Solomiia pinned the new sheet to the board. Beside eleven on the old one, in tiny letters, she’d written “Taras, 9:15”.

“Why didn’t you tell me you’d written it down?”

“You asked me what I’d told him.”

Anna slid her chair over to her.

“Will you show me how you keep these notes? I’d like to try it myself tomorrow.”

## Friday. One more { #friday }

At nine Anna came over to Solomiia’s desk with her mug, a pencil and a notebook.

“Where do you want me?”

Solomiia lifted her bag off the chair beside her.

“I thought you were just saying that yesterday.”

“Saying what?”

“That you wanted me to show you. You know, to make me feel good.”

Anna opened her notebook to a fresh page.

“Did it work?”

“Oh, yes. Come sit closer to the phone.”

The first call was from a woman at the bakery. Solomiia asked if she could put her on speaker so her colleague could listen in.

“Of course. It’s about those crates we left at your place yesterday. If our Petro’s going your way after lunch, he’ll pick them up. I’ll have to ask him.”

Anna wrote down the time, the name of the bakery and “Petro will collect the crates after lunch.”

Solomiia pulled the notebook towards her.

“Say I’m off today. You’re here on your own. It’s half past three and the crates are still by the door. Who do you call?”

“Petro.”

“And what do you say?”

“That he promised…”

Solomiia waited.

“He doesn’t even know about the crates yet,” Anna said. “And here I am getting cross with him.”

She crossed out the line.

“How do you get it all down word for word?”

“I don’t. Before we hang up I read them what I’ve written. They put me right. Sometimes that takes another five minutes.”

“And if they’ve already hung up?”

“Is there a rule against calling back?”

Anna called back.

“I think I got ahead of myself. Am I waiting for Petro or for a call from you?”

“A call from me, love. How late are you there, though? Knowing me, I might not remember till six.”

They agreed she’d ring by one. Anna read her note aloud and waited for a yes before hanging up.

“Well?” she asked.

“Now I can go to lunch.”

At twelve minutes to one the bakery rang back. Petro was going the other way. They arranged to have the crates picked up on Monday.

Anna was reaching for her eraser when she caught Solomiia watching her over the rim of her mug.

“I remember, I remember.”

She started a new line.

### That evening

At half past five Anna left Bread Basket, stopped under the archway and called Maksym.

“I’m taking you to the cinema. Seven tonight. It’s a musical.”

Something rustled at the other end.

“What are you doing?”

“Seeing if I’ve got a clean shirt.”

“Maks, you told me you can’t stand it when people burst into song in the middle of a conversation.”

“Still can’t. What are you wearing?”

“My green dress.”

“Right. I need the iron. See you there.”

He was waiting outside the cinema in a white shirt, his jacket unzipped. A second, shorter crease ran alongside the one he’d pressed into his left sleeve.

Anna traced it with a finger.

“The sleeve got away from me,” Maksym explained.

“You look lovely.”

He bent to kiss her. Someone behind him said a rather pointed “Excuse me,” and they finally moved out of the doorway.

Anna had booked seats at the end of a row. Maksym took the aisle. The moment a young woman on screen flung open a window and drew a deep breath, he whispered, “Please don’t.”

Anna clapped a hand over her mouth. She missed the first verse.

About halfway through the film Maksym took his hand off her knee and reached for his jacket.

“Anna, I need to step outside. Will you come with me?”

“Yes. Just let me find my bag.”

The foyer still smelled of coffee, though there was already a chair turned upside down by the coffee machine. They sat on a wide windowsill. Maksym undid the top button of his shirt. Anna settled her bag between her feet.

They sat there a while. On the other side of the doors the violins came in.

“How long have you wanted to come out?” she asked.

“Since they got on the train.”

That was a good ten minutes ago.

“I was so busy wishing you’d ask me to come with you I couldn’t tell you why they got on the train.”

Maksym turned to her.

“You could’ve asked me.”

“I could’ve.”

Someone began to sing behind the doors. Very softly, Anna joined in.

“Hang on. How do you know the words?”

“I’ve seen this film about eight times.”

“And you brought me here, a man who’s never done you any harm…”

“Ever since I was sixteen I’ve wanted someone to ask me to dance to this song.”

Maksym looked around the empty foyer. Then he looked at her.

“When you were sixteen, did you sit there like this and wait for someone to guess?”

“Mm-hmm.”

She slipped off the sill and held out her hand.

“Maks, will you dance with me?”

He put his hand in hers.

“Let’s take it slow.”

They could barely hear the music. Whenever the doors swung open, they had a whole orchestra for a few seconds. Then it was just Anna’s voice again. She sang the same line twice.

“Eight times, you said?”

“The next bit goes awfully high.”

He laughed. She felt it against her cheek through the thin cotton of his shirt.

The song ended. Behind the doors the talking started up again. Anna drew back a little to look at him.

“Shall we go?”

“One more,” Maksym said.

“They’re going to talk for a good five minutes now.”

“Then start again from the beginning.”

[Saturday. How do you know it’s me?](../saturday.md)

## From Anna’s old notebook. Payments at Smachno

In her notebook Anna found a question Iryna had asked long ago. “Why does taking payment depend on sending a text?” The café’s SMS service had stopped responding and payments had ground to a halt. See if you can identify the event and who needs to hear about it.

**In short.** A domain event is a fact that has already happened, for example “the order is paid”. The main action announces the fact, and the consequences are handled separately, so an SMS failure does not stop the payment. So that the event is not lost, it is written to an `outbox` table in the same transaction, and the handler is made safe to repeat.

| Card | |
|---|---|
| **Domain Event** | an immutable object that records a **fact** that has already happened: `OrderPaid`, `DriverAssigned` |
| **Command** | a request to do something: `PayOrder`. A command may be refused, an event may not |
| **Message Bus** | a dispatcher: it takes an event and calls the registered **handlers** |
| **Problem** | the main action should not know about all its consequences and fail together with them |
| **Related pattern** | [Observer](../behavioral/observer.md), raised to the level of the application |

The examples below continue one another: run them from top to bottom.

## The naive attempt: everything in one use case

```python
points = {}
kitchen = []


def send_sms(customer, text):
    raise ConnectionError("the SMS service does not answer")


def pay_order(order):
    order["status"] = "paid"
    send_sms(order["customer"], f"Paid {order['total']} UAH")
    points[order["customer"]] = points.get(order["customer"], 0) + order["total"] // 10
    kitchen.append(order["ref"])


order = {"ref": "A-1", "customer": "Olena", "total": 155, "status": "new"}
try:
    pay_order(order)
except ConnectionError as error:
    print("ConnectionError:", error)
print(order["status"], points, kitchen)
```

```text
ConnectionError: the SMS service does not answer
paid {} []
```

The money is paid, and the kitchen does not know about the order. A consequence that you can live without stopped one that you cannot.

> 🤔 **Predict first:** which of these four lines must happen together, and which may be a little late?

## The solution: the order reports a fact

`Order` writes the event into its own list and does not know who will react. The use case saves the payment, and only after the `commit` the bus hands the event out.

```mermaid
sequenceDiagram
    participant S as pay_order
    participant O as Order
    participant U as UnitOfWork
    participant B as MessageBus
    participant H as handlers
    S->>O: pay()
    O->>O: events.append(OrderPaid)
    S->>U: commit()
    S->>B: publish(OrderPaid)
    B->>H: notify_customer
    B->>H: add_points
    B->>H: tell_kitchen
```

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class OrderPaid:                                # a fact: past tense, no methods
    ref: str
    customer: str
    total: int


@dataclass
class Order:
    ref: str
    customer: str
    total: int
    status: str = "new"
    events: list = field(default_factory=list)

    def pay(self):
        if self.status != "new":
            raise ValueError(f"{self.ref}: {self.status}")
        self.status = "paid"
        self.events.append(OrderPaid(self.ref, self.customer, self.total))


def notify_customer(event):
    send_sms(event.customer, f"Paid {event.total} UAH")


def add_points(event):
    points[event.customer] = points.get(event.customer, 0) + event.total // 10


def tell_kitchen(event):
    kitchen.append(event.ref)


HANDLERS = {OrderPaid: [notify_customer, add_points, tell_kitchen]}


def publish(event):                             # the whole bus
    for handler in HANDLERS.get(type(event), []):
        try:
            handler(event)
        except Exception as error:              # one handler does not stop the rest
            print(f"   ! {handler.__name__}: {error}")


def pay_order(order, commit):
    order.pay()
    commit()
    while order.events:
        publish(order.events.pop(0))


points.clear(), kitchen.clear()
pay_order(Order("A-1", "Olena", 155), commit=lambda: print("   commit"))
print(points, kitchen)
```

```text
   commit
   ! notify_customer: the SMS service does not answer
{'Olena': 15} ['A-1']
```

The SMS did not go out, but the points are added and the kitchen is cooking. A new consequence, such as a letter to the accountant, is one more function in `HANDLERS`, and `pay_order` stays the same.

There is a price too: when you read `pay_order`, you no longer see what happens next. The list `HANDLERS` becomes the place to look at first.

## An event that got lost

> 🤔 **Predict first:** the server went down right after `commit` and before `publish`. Who learns about the payment after a restart?

Nobody: the event lived only in memory. If you publish before the `commit`, it is the other way round: the kitchen starts cooking an order that the database does not have. Two writes to different places cannot be one action.

Then write both to **one** place. The event goes into a table `outbox` in the same transaction as the payment, and a separate process hands it out later. This technique is called **Transactional Outbox**.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Pay["pay_order"] -->|"one transaction"| DB[("orders + outbox")]
    DB --> Relay["relay: a separate process"]
    Relay --> Handlers["handlers"]
    Relay -->|"after success"| Mark["done = 1"]

    class Pay warning
    class DB decision
    class Relay step
    class Handlers,Mark success
```

```python
import json
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, customer TEXT, total INTEGER, status TEXT)")
db.execute("CREATE TABLE outbox (id INTEGER PRIMARY KEY, body TEXT, done INTEGER DEFAULT 0)")
db.execute("INSERT INTO orders VALUES ('A-1', 'Olena', 155, 'new')")
db.commit()


def pay_with_outbox(ref):
    with db:                                    # commit or rollback for both tables
        customer, total = db.execute("SELECT customer, total FROM orders WHERE ref = ?", (ref,)).fetchone()
        db.execute("UPDATE orders SET status = 'paid' WHERE ref = ?", (ref,))
        body = json.dumps({"ref": ref, "customer": customer, "total": total})
        db.execute("INSERT INTO outbox (body) VALUES (?)", (body,))


def relay(handler, crash=False):
    for id_, body in db.execute("SELECT id, body FROM outbox WHERE done = 0 ORDER BY id").fetchall():
        handler(OrderPaid(**json.loads(body)))
        if crash:
            raise SystemError("the server went down")
        with db:
            db.execute("UPDATE outbox SET done = 1 WHERE id = ?", (id_,))


kitchen.clear()
pay_with_outbox("A-1")                          # and here the program crashed
print("kitchen:", kitchen, "| waiting:", db.execute("SELECT count(*) FROM outbox WHERE done = 0").fetchone()[0])
relay(tell_kitchen)                             # after the restart
print("kitchen:", kitchen, "| waiting:", db.execute("SELECT count(*) FROM outbox WHERE done = 0").fetchone()[0])
```

```text
kitchen: [] | waiting: 1
kitchen: ['A-1'] | waiting: 0
```

## An event that came twice

And what if the server goes down between the handler and the mark `done`?

```python
points.clear()
with db:
    db.execute("UPDATE outbox SET done = 0")
try:
    relay(add_points, crash=True)
except SystemError as error:
    print("SystemError:", error)
relay(add_points)
print(points)
```

```text
SystemError: the server went down
{'Olena': 30}
```

Olena got the points twice: 30 instead of 15. An outbox promises "**at least** once", not "exactly once". So a handler must be **idempotent**: a repeated call changes nothing.

```python
rewarded = set()                                # in a program this is a table with UNIQUE (ref)


def add_points_once(event):
    if event.ref in rewarded:
        return
    rewarded.add(event.ref)
    add_points(event)


points.clear()
with db:
    db.execute("UPDATE outbox SET done = 0")
try:
    relay(add_points_once, crash=True)
except SystemError:
    pass
relay(add_points_once)
print(points)
```

```text
{'Olena': 15}
```

## How much reliability you need

| Consequence | If it gets lost | What is enough |
|---|---|---|
| a log line, a screen update | no harm | a function call after `commit` |
| an SMS, a letter | annoying | a task queue with retries (Celery) |
| the kitchen, money, stock | a customer without dinner | an outbox + an idempotent handler |

## In real projects

- **Django.** `transaction.on_commit(...)` calls a function only after a successful save. In [Notes Chat App](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_tasks_full/) long work goes to Celery. `on_commit` does not protect from a crash between the `commit` and the sending: that needs an outbox.
- **Django signals** look like a bus, but they fire inside the transaction and are not visible in the use case. For the consequences of a business action, an explicit list of handlers is easier to read.

## When you do not need events

There is one consequence, it is fast, and it must happen together with the main action. Then it is an ordinary line of the use case inside the [Unit of Work](unit_of_work.md), and an event would only hide it.

## Check your understanding

<details markdown="1">
<summary>Why is the event called <code>OrderPaid</code> and not <code>SendSms</code>?</summary>

An event says what happened, not what to do. `SendSms` is a command: the order would know about messages again, and the kitchen would need one more.

</details>

<details markdown="1">
<summary>Why does the event carry <code>total</code>, although a handler could read it from the database?</summary>

A handler may run later, when the order has already changed. The event keeps the data as it was at the moment of payment.

</details>

<details markdown="1">
<summary>The bus catches every exception and prints it. What is missing for a real program?</summary>

A log that somebody reads, and a retry. An exception that is caught and forgotten means that the customer never gets the SMS and you never learn about it.

</details>

**Change one requirement.** An order can be cancelled, and the points must be taken back. Which event do you add, and who handles it?

**What comes next.** Side effects are apart from writing. But reading still builds a whole aggregate for one line on the screen: [CQRS](cqrs_and_events.md).

<!-- links -->

## Related pages and links

- **In this book:** [CQRS: writing apart from reading](cqrs_and_events.md) · [Observer](../behavioral/observer.md) · [Command](../behavioral/command.md) · [All together](all_together.md)
- **Notes Chat App (Django):** [Django Tasks and Celery](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_tasks_full/)
- **Django documentation:** [`transaction.on_commit`](https://docs.djangoproject.com/en/stable/topics/db/transactions/#performing-actions-after-commit)
- **Read more:** [Architecture Patterns with Python: Events and the Message Bus](https://www.cosmicpython.com/book/chapter_08_events_and_message_bus.html) · [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html)
