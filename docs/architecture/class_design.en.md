---
title: "Class Design in Python: Class Card, Value Object, Example"
description: "How to design classes: start from a scenario, not from the tables. A class card, a value object, a rule inside the class, aggregate boundaries. Runnable code."
---

# Class Design in Python: Class Card, Value Object, Example

The practice schema for Smachno is ready, and Anna writes the classes: one per table, with the same fields. She puts the rule "you cannot refund more than was paid" into the function for the site. In June a support bot appears with its own refund function, written in a hurry. In July Iryna finds a payment of 155 UAH with 180 refunded. "But there was a check," says Anna. "It was in one of the two places," Maksym answers. "And who is *responsible* for this rule?"

Anna checked the arithmetic twice.

“Each refund is below 155. How did two valid decisions give an impossible total?”

> After returning 100, put the remaining money on the table. Can you hand out another 80?

“Only 55 remains. The payment must account for prior refunds. I’ll try the second refund through another channel.”

**In short.** Tables are designed from facts, and classes from behaviour. A class gets a different question: not "what does it store" but "what does it decide and which rule will it not let anyone break". A class that only holds fields leaves the rules without an owner, and they scatter across functions.

The examples on this page continue one another: run them from top to bottom. This chapter continues the [chapter on the database schema](schema_design.md): a rule about several rows was left there, one that the database cannot check.

## The naive attempt: a class per table

```python
from dataclasses import dataclass


@dataclass
class PaymentRow:                               # the fields of the table payments
    id: int
    order_id: int
    amount: int
    status: str


@dataclass
class RefundRow:
    payment_id: int
    amount: int


refunds = []


def refund_from_site(payment, amount):          # March: with a check
    done = sum(row.amount for row in refunds if row.payment_id == payment.id)
    if done + amount > payment.amount:
        raise ValueError("more than was paid")
    refunds.append(RefundRow(payment.id, amount))


def refund_from_bot(payment, amount):           # June: in a hurry
    refunds.append(RefundRow(payment.id, amount))
    payment.status = "refuned"


payment = PaymentRow(id=1, order_id=1, amount=155, status="succeeded")
refund_from_site(payment, 80)
refund_from_bot(payment, 100)
print("refunded", sum(row.amount for row in refunds), "of", payment.amount)
print("status:", payment.status)
```

```text
refunded 180 of 155
status: refuned
```

180 refunded out of 155, and the status has a typo nobody noticed. Both classes are correct as a *description of rows*. But the rule belongs to neither of them, so every new function has to remember it. Martin Fowler called such a structure an anemic model: in his words it has "all of the costs of a domain model, without yielding any of the benefits" ([AnemicDomainModel](https://martinfowler.com/bliki/AnemicDomainModel.html)).

> 🤔 **Predict first:** who in this program *knows* everything needed to decide whether 100 UAH more may be refunded? What do you need to know for that?

## Step 1. A scenario and a class card

To decide, you need to know the amount of the payment and all the earlier refunds. So the one who knows both should decide. This way of reasoning has a name and authors. In 1989 Kent Beck and Ward Cunningham proposed writing a class on a card with three lines: "We settled on three dimensions which identify the role of an object in a design: class name, responsibilities, and collaborators" ([the CRC cards paper](https://c2.com/doc/oopsla89/paper.html)). The cards are not filled in from memory but by playing a scenario: "We start with only one or two obvious cards and start playing "what-if"".

Let us play the scenario "Olena returns a croissant for 80 UAH, then asks to refund 100 more":

1. Someone receives a request to refund 80. Who knows how much was paid? The payment.
2. Who knows how much has already been refunded? The payment again: a refund does not exist without a payment.
3. Who says "no" to the second 100? The one who knows both numbers, that is, the payment.
4. Who transfers the money to the card? Not the payment: it is the outside world, the job of an adapter.

The class card of this book (thing / knows / does / rules / does not do) descends from Beck and Cunningham's card. Let us add the line that the original has: whom the class collaborates with.

| | `Payment` |
|---|---|
| **Thing** | a payment for an order |
| **Knows** | the amount; its refunds |
| **Does** | refund a part; say how much may still be refunded; tell its status |
| **Rules** | the sum of refunds does not exceed the amount; a refund is greater than zero |
| **Collaborates with** | `Money` |
| **Does not do** | does not go to the bank, write to the database or send messages |

The word "refund" is not among the classes: it became a part of the payment. The nouns from the description of the domain give *candidates* for classes, not a ready list.

## Step 2. Values that cannot be spoiled

Two small holes of the naive version are closed before the main class. An amount as a bare `int` lets you add hryvnias to a number of dishes. A status as a string allows a typo.

```python
from enum import StrEnum


@dataclass(frozen=True, order=True)
class Money:                                    # a value object: compared by content, never changed
    amount: int
    currency: str = "UAH"

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("money cannot be negative")

    def __add__(self, other):
        if self.currency != other.currency:
            raise ValueError(f"different currencies: {self.currency} + {other.currency}")
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other):
        return Money(self.amount - other.amount, self.currency)


class PaymentStatus(StrEnum):
    SUCCEEDED = "succeeded"
    PARTLY_REFUNDED = "partly_refunded"
    REFUNDED = "refunded"


print(Money(80) + Money(75) == Money(155))
for attempt in ("Money(80) + Money(5, 'EUR')", "Money(-5)", "PaymentStatus('refuned')"):
    try:
        eval(attempt)
    except ValueError as error:
        print(f"{attempt}: {error}")
```

```text
True
Money(80) + Money(5, 'EUR'): different currencies: UAH + EUR
Money(-5): money cannot be negative
PaymentStatus('refuned'): 'refuned' is not a valid PaymentStatus
```

`Money` is fully covered in the [chapter on DDD](ddd_building_blocks.md); something else matters here. We did not add checks to functions: we made a wrong value *impossible to create*. Alexis King called this approach ["Parse, don't validate"](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/): check once at the entrance and then pass on a type that can no longer be wrong.

## Step 3. The rule lives in the class

```python
class RefundRejected(Exception):
    pass


class Payment:
    def __init__(self, id, amount: Money):
        self.id = id
        self.amount = amount
        self._refunds: list[Money] = []

    @property
    def refunded(self) -> Money:
        return sum(self._refunds, Money(0))

    @property
    def refundable(self) -> Money:
        return self.amount - self.refunded

    @property
    def status(self) -> PaymentStatus:          # the status is computed, not assigned
        if not self._refunds:
            return PaymentStatus.SUCCEEDED
        if self.refunded == self.amount:
            return PaymentStatus.REFUNDED
        return PaymentStatus.PARTLY_REFUNDED

    def refund(self, amount: Money):
        if amount.amount == 0:
            raise RefundRejected("a refund must be greater than zero")
        if amount > self.refundable:
            raise RefundRejected(f"still refundable: {self.refundable.amount}")
        self._refunds.append(amount)


payment = Payment(1, Money(155))
payment.refund(Money(80))                       # the site
try:
    payment.refund(Money(100))                  # the bot
except RefundRejected as error:
    print("RefundRejected:", error)
print(payment.status, payment.refunded.amount)

payment.refund(Money(75))
print(payment.status, payment.refunded.amount)

try:
    payment.status = "refuned"
except AttributeError as error:
    print("AttributeError:", error)
```

```text
RefundRejected: still refundable: 75
partly_refunded 80
refunded 155
AttributeError: property 'status' of 'Payment' object has no setter
```

The site and the bot now call one method, and there is no way round the rule. Look at the status: you can neither write it with a typo nor forget to update it, because it *follows* from the refunds. A state that can be computed is better not stored as a separate field: then it cannot diverge from the data.

This is the difference between the two kinds of classes. `PaymentRow` answered the question "what fields does a payment have". `Payment` answers the question "what can be done with a payment and what cannot".

## Step 4. Where one object ends and another begins

> 🤔 **Predict first:** we hid the refunds inside the payment. Should we put the payment inside the order in the same way, and the order inside the customer?

A group of objects that is changed and saved as one whole is called an **aggregate**. Eric Evans describes it this way: "Cluster the entities and value objects into aggregates and define boundaries around each. Choose one entity to be the root of each aggregate, and allow external objects to hold references to the root only" ([DDD Reference](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf)). There is one question for the boundary: **which rule has to be true at the moment of saving?** Vaughn Vernon states it as the first of four rules, and all four are visible in the section titles of his paper "Effective Aggregate Design" ([part I](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_1.pdf), [part II](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_2.pdf)):

| Vernon's rule | In the café |
|---|---|
| Model True Invariants in Consistency Boundaries | "refunds ≤ payment" must always be true → refunds inside the payment |
| Design Small Aggregates | a customer with all orders of five years would be too large: every change loads everything |
| Reference Other Aggregates by Identity | a payment holds `order_id`, an order holds `customer_id`, not the objects themselves |
| Use Eventual Consistency Outside the Boundary | after a refund the order learns about it through an [event](domain_events.md), not in the same transaction |

Vernon himself warns that it is a guideline: about one transaction per aggregate he writes "it is a rule of thumb and should be the goal in most cases".

```mermaid
flowchart TB
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph A1["the Customer aggregate"]
        Customer["Customer"]
    end
    subgraph A2["the Order aggregate"]
        Order["Order"] --- Lines["lines"]
    end
    subgraph A3["the Payment aggregate"]
        Payment["Payment"] --- Refunds["refunds"]
    end
    Order -.->|customer_id| Customer
    Payment -.->|order_id| Order

    class Customer step
    class Order,Lines warning
    class Payment,Refunds decision
```

A solid line means "a part of the whole, saved together". A dotted line means "knows only the number". So the answer to the question is "no": the word "has" in a sentence ("a customer has orders") does not yet make one thing a part of another. A rule draws the boundary, not grammar.

The link to the schema from the [previous chapter](schema_design.md) is direct here. Inside an aggregate the database has `ON DELETE CASCADE` (lines go away with the order), and between aggregates `RESTRICT`. And the rule that `CHECK` could not express got an owner: the method `Payment.refund`.

## The classes no longer look like the tables

| In the database | In the code | Why they diverged |
|---|---|---|
| the column `amount` | the class `Money` | a value has rules of its own but no table of its own |
| the tables `payments` and `refunds` | one class `Payment` | the rule covers both |
| the column `status` | a computed property | the database stores it for queries, in the class it follows from the data |
| `order_id` in `payments` | a field `order_id`, not an `Order` object | another aggregate |

How to translate one into the other, and when it is worth doing at all, is the subject of the [next chapter](classes_and_tables.md).

## When you do not need a class

Not every table deserves a class with behaviour, and not every action deserves a class at all.

- **Reference data and simple records.** A dish on the menu has a name and a price, and almost no rules. A class with fields is an honest choice here.
- **A scenario without rules.** Fowler describes the Transaction Script pattern: it "organizes business logic by procedures where each procedure handles a single request from the presentation" ([catalogue](https://martinfowler.com/eaaCatalog/transactionScript.html)). For simple logic it is simpler and clearer than a model with objects.
- **An action, not a thing.** A revenue report remembers nothing between calls, so it is a function. The authors of "Architecture Patterns with Python" write about such a case: "we can take advantage of the fact that Python is a multiparadigm language and just make it a function" ([chapter 1](https://www.cosmicpython.com/book/chapter_01_domain_model.html)).

The sign that it is time to move to a class with rules: the same check has appeared in a second function.

!!! note "How well proven this is"
    The advice of this chapter is the experience and arguments of well-known practitioners, not the results of measurements. Studies that link class structure to the number of defects exist, but they concern class size and coupling, were done on C++ and Java, and their conclusions are still disputed. So treat the rules as working guidelines and test them on your own code.

## Check your understanding

<details markdown="1">
<summary>Why is the method <code>refund</code> in <code>Payment</code> and not in a separate class <code>RefundService</code>?</summary>

The decision needs the amount of the payment and the earlier refunds, and the payment knows them. A service would have to pull this data out, and then anyone else could do the same without the check. The service keeps its own job: find the payment, call the method, save.

</details>

<details markdown="1">
<summary><code>Payment</code> has no method <code>set_status</code>. How does the status change then?</summary>

It does not change by itself: the refunds change, and the status is computed from them every time. So the state "status refunded and no refunds" is impossible.

</details>

<details markdown="1">
<summary>Why does a customer not hold a list of its orders?</summary>

There is no rule that has to hold for a customer and all of its orders at one moment. And the price would be high: every phone change would load and lock the whole history. A customer's orders are found by a query on `customer_id`.

</details>

<details markdown="1">
<summary>Two operators refund 100 UAH each from one payment of 155 at the same time. Will <code>Payment.refund</code> stop them?</summary>

Not by itself: each process loaded its own copy of the payment, and the rule holds in each copy. Protection at save time is also needed: a row version number or a lock. The next chapter covers it.

</details>

**Change one requirement.** Iryna allows refunds only within 14 days after the payment. What appears in the lines "knows" and "rules" of the card, and who should give the payment today's date?

**What comes next.** The class and the tables now have different shapes, and one still has to be saved into the other. The [next chapter](classes_and_tables.md) decides who does the translation.

<!-- links -->

## Related pages and links

- **In this book:** [Database design: from facts to tables](schema_design.md) · [DDD: entity, value object, aggregate](ddd_building_blocks.md) · [Service Layer](service_layer.md) · [State](../behavioral/state.md)
- **Other books:** [classes in Python Fundamentals](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/)
- **Documentation:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html) · [`enum`](https://docs.python.org/3/library/enum.html)
- **Primary sources:** [A Laboratory For Teaching Object-Oriented Thinking (Beck, Cunningham, 1989)](https://c2.com/doc/oopsla89/paper.html) · [Effective Aggregate Design (Vernon)](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_1.pdf) · [DDD Reference (Evans)](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf) · [AnemicDomainModel (Fowler)](https://martinfowler.com/bliki/AnemicDomainModel.html) · [Parse, don't validate (Alexis King)](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/)
