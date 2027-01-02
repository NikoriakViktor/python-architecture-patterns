---
title: "UML Class and Sequence Diagrams with Python Examples"
description: "How to read and draw UML: a class diagram, six relationships, multiplicity, sequence, state and activity diagrams in Mermaid with Python code."
---

# UML Class and Sequence Diagrams with Python Examples

Anna picked a familiar example from Smachno to practise UML. Maksym describes it aloud: "A restaurant has couriers, a menu has dishes, a driver has an order." Anna writes three identical classes with lists. A week later she closes a restaurant in the program, and with it disappear couriers who also worked for two others.

> **Predict first:** Maksym said "has" three times. What different things hide behind this word? Does a dish disappear without its menu? And a courier without a restaurant?

Anna erased one line on the diagram. A name vanished from two other lists.

“My arrows are identical. How do I erase one shift and still let the courier work tomorrow?”

> Cover the restaurant’s name. Whose phone number do you still need?

“I erased a person along with an assignment! I’ll distinguish a link from a part whose lifetime depends on the whole.”

**In short.** A class diagram shows what a program consists of: classes, their fields, methods and relationships. A sequence diagram shows who calls whom and when. The type of line matters: a filled diamond means that a part does not live without the whole, an empty one that it does.

The word "has" does not tell these cases apart, and a line on a diagram does. That is what a shared language is for.

**UML** (Unified Modeling Language) is a standard language of diagrams for software systems. The version **UML 2** (2005, the current one is 2.5.1) defines 14 types of diagrams. In everyday work a developer uses four or five of them, and all of those are in this chapter.

We draw UML in **Mermaid**, a text format that GitHub and MkDocs show as a diagram. The diagram lives next to the code and changes together with it.

## A class on a diagram

Let's start with the card of the class `Order` from the chapter [Classes and instances](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/) and see how it turns into a UML rectangle:

```python
class Order:
    service_fee = 20                       # class attribute (shared)

    def __init__(self, customer, dishes):
        self.customer = customer           # public attribute
        self._dishes = list(dishes)        # "internal" attribute
        self.__paid = False                # "private" (name mangling)

    def total(self):                       # public method
        return sum(price for _, price in self._dishes) + Order.service_fee

    @classmethod
    def from_names(cls, customer, *names):  # factory class method
        prices = {"borscht": 120, "varenyky": 95, "uzvar": 35}
        return cls(customer, [(n, prices[n]) for n in names])


order = Order.from_names("Olena", "borscht", "uzvar")
print(order.customer, order.total())
```

```text
Olena 175
```

```mermaid
classDiagram
    class Order {
        +int service_fee$
        +str customer
        #list _dishes
        -bool __paid
        +total() int
        +from_names(customer, names)$ Order
    }
```

The rectangle has three parts: the **class name**, the **attributes** and the **operations**. In front of each member stands its **visibility**:

| UML symbol | Visibility | In Python |
|---|---|---|
| `+` | public | `customer` |
| `#` | protected: for subclasses | `_dishes` (an agreement: "do not touch from outside") |
| `-` | private: only this class | `__paid` (name mangling → `_Order__paid`, see the chapter [on encapsulation](https://nikoriak.dev/python-fundamentals/en/05_oop/05_encapsulation/)) |
| `~` | package: inside the package | Python does not have it; in practice, a module with `_` |

Other notation:

- **underline** (in Mermaid, `$` after the member): a static member, that is, a class attribute or a `@classmethod`/`@staticmethod`;
- **italics** (in Mermaid, `*` after the method): an abstract method (`@abstractmethod`);
- `«interface»`, `«abstract»` above the name: a **stereotype**, the role of the class;
- `: int` after an operation: the return type; in Python this is the annotation `-> int`.

## Six relationships between classes

> **Predict first:** back to "has". Which of the two lines below, with an empty diamond or with a filled one, fits the couriers, and which fits the dishes?

The most important things on a class diagram are the **lines**. Each line is one sentence about the code. There are six kinds, from the weakest to the strongest:

```mermaid
classDiagram
    direction LR
    class Courier
    class Bike
    class Order
    class Dish
    class Restaurant
    class Menu
    class Kitchen
    class Driver
    class Payment
    class Mono
    class Tariff

    Courier ..> Tariff : dependency
    Driver --> Order : association
    Restaurant o-- Courier : aggregation
    Menu *-- Dish : composition
    Bike <|-- Courier : inheritance
    Payment <|.. Mono : realization
```

| Relationship | UML arrow | Mermaid | Sentence | What it looks like in Python |
|---|---|---|---|---|
| **Dependency** | dashed line, open arrow | `A ..> B` | A *uses* B for a moment | B is a method parameter or a local variable |
| **Association** | solid line, arrow | `A --> B` | A *knows about* B for a long time | B is stored in an attribute: `self.order = order` |
| **Aggregation** | empty diamond next to the whole | `A o-- B` | A *has* B, but B can live without A | a list of objects created outside |
| **Composition** | filled diamond next to the whole | `A *-- B` | A *consists of* B; B does not exist without A | A itself creates B in `__init__` |
| **Inheritance** (generalization) | solid line, empty triangle | `A <\|-- B` | B *is* an A | `class B(A)` |
| **Realization** | dashed line, empty triangle | `A <\|.. B` | B *fulfills the contract* of A | `class B(A)` for an ABC, or matching a `Protocol` |

!!! warning "In Mermaid the arrow symbol stands next to the &quot;main&quot; class"

    `Bike <|-- Courier` reads "Courier inherits from Bike": the triangle is next to the parent. In `Menu *-- Dish` the diamond is next to the whole, that is, next to the menu.

> **Predict first:** the code below deletes the restaurant with the line `del cafe`. Will it still be possible to print the name of the courier?

Here are the same six relationships in code, so that you can "read" each line in Python:

```python
from abc import ABC, abstractmethod


class Tariff:                                  # for the dependency
    per_km = 12


class Payment(ABC):                            # the "interface" for the realization
    @abstractmethod
    def pay(self, amount): ...


class Mono(Payment):                           # Payment <|.. Mono: realization
    def pay(self, amount):
        return f"mono: charged {amount} UAH"


class Bike:                                    # Bike <|-- Courier: inheritance
    wheels = 2


class Courier(Bike):
    def __init__(self, name):
        self.name = name

    def price(self, km, tariff):               # Courier ..> Tariff: only a parameter
        return km * tariff.per_km


class Dish:
    def __init__(self, title):
        self.title = title


class Menu:                                    # Menu *-- Dish: composition
    def __init__(self, *titles):
        self.dishes = [Dish(t) for t in titles]  # the menu ITSELF creates the dishes


class Restaurant:                              # Restaurant o-- Courier: aggregation
    def __init__(self, couriers):
        self.couriers = couriers               # the couriers were passed in from outside


class Order:
    pass


class Driver:                                  # Driver --> Order: association
    def __init__(self):
        self.current_order = None              # knows about the order for a long time

    def take(self, order):
        self.current_order = order


taras = Courier("Taras")
cafe = Restaurant([taras])
del cafe                                       # the restaurant is gone, the courier is alive
print(taras.name, taras.wheels, taras.price(5, Tariff()))

menu = Menu("borscht", "varenyky")
print([d.title for d in menu.dishes])          # the dishes live inside the menu
print(Mono().pay(175))
```

```text
Taras 2 60
['borscht', 'varenyky']
mono: charged 175 UAH
```

The courier outlived the restaurant because he was created **outside** and only passed in. The menu created its dishes itself, so without it nobody can reach them. The difference between the diamonds is visible in one line of code: who called the constructor.

**Multiplicity** is written near the ends of a line: how many objects there are on each side.

| Notation | Meaning |
|---|---|
| `1` | exactly one |
| `0..1` | zero or one (in Python, `None` or an object) |
| `*` or `0..*` | any number (a list, which may be empty) |
| `1..*` | at least one |

```mermaid
classDiagram
    direction LR
    class Order {
        +str customer
        +total() int
    }
    class OrderItem {
        +str dish
        +int price
        +int qty
    }
    class Driver {
        +str name
    }
    Order "1" *-- "1..*" OrderItem : contains
    Driver "0..1" --> "0..1" Order : is delivering now
```

Read it like this: an order has one or more items, and each item belongs to exactly one order; a driver delivers at most one order, and an order may not have a driver yet.

## Interfaces and abstract classes

In Python you can set a contract in two ways, and UML draws both in the same manner, with a stereotype:

```python
from abc import ABC, abstractmethod
from typing import Protocol


class Notifier(ABC):                     # an explicit contract: inherit and implement
    @abstractmethod
    def send(self, text): ...


class Payable(Protocol):                 # a structural contract: just have the method
    def pay(self, amount) -> str: ...


class Telegram(Notifier):
    def send(self, text):
        return f"telegram: {text}"


class Cash:                              # inherits from nothing
    def pay(self, amount):
        return f"cash: {amount} UAH"


def checkout(method: Payable, amount):  # accepts anything that has a pay method
    return method.pay(amount)


print(Telegram().send("Your order is ready"))
print(checkout(Cash(), 175))
try:
    Notifier()
except TypeError as error:
    print("TypeError:", error)
```

```text
telegram: Your order is ready
cash: 175 UAH
TypeError: Can't instantiate abstract class Notifier without an implementation for abstract method 'send'
```

```mermaid
classDiagram
    direction LR
    class Notifier {
        <<abstract>>
        +send(text)*
    }
    class Telegram {
        +send(text)
    }
    class Payable {
        <<interface>>
        +pay(amount) str
    }
    class Cash {
        +pay(amount) str
    }
    Notifier <|-- Telegram
    Payable <|.. Cash
```

- **ABC** (`abc.ABC`) is a nominal contract: a class must explicitly inherit from it and implement every `@abstractmethod`, otherwise you cannot create an object. On the diagram: `«abstract»` and inheritance.
- **`Protocol`** (`typing`) is a structural contract, "duck typing with a check": any class with the right methods fits, and it does not have to inherit. The check is done by mypy or the IDE, not by Python at run time. On the diagram: `«interface»` and realization (a dashed line).

In the pattern diagrams below, "interface" means either of these two ways.

## The sequence diagram: who calls whom

> **Predict first:** a class diagram shows `Payment` and `Dispatcher`. Can you see from it which one is called first?

A class diagram shows the **structure**: what exists. A **sequence diagram** shows **behavior over time**: who calls whom during one operation. Time runs from top to bottom.

```mermaid
sequenceDiagram
    actor C as Customer
    participant A as Application
    participant P as Payment
    participant D as Dispatcher
    C->>A: place an order
    activate A
    A->>P: pay(175)
    activate P
    P-->>A: "charged 175 UAH"
    deactivate P
    A-)D: new order (asynchronous)
    A-->>C: order number
    deactivate A
    Note over D: looks for a free driver
```

| Element | Notation | Meaning |
|---|---|---|
| **Lifeline** | a rectangle + a vertical dashed line | an object or a participant |
| **Actor** | a stick figure | a person or an external system |
| **Synchronous message** | a solid arrow `->>` | a method call: we wait for the answer |
| **Reply** | a dashed arrow `-->>` | `return` |
| **Asynchronous message** | an arrow `-)` | sent, and we do not wait (a queue, an event, `create_task`) |
| **Activation** | a narrow rectangle on the lifeline | the method is running now |
| **Fragments** | `alt` / `opt` / `loop` / `par` frames | `if/else`, `if`, a loop, in parallel |

## The state diagram: the life of one object

> **Predict first:** the order is already on its way, and the customer presses "Cancel". Where in the code is it written whether this is allowed? How many places do you have to read to answer?

An order goes through states: new → preparing → on the way → delivered, and it can be cancelled from the first two. A **state machine diagram** shows which transitions are allowed and what triggers them. You will need it for the State pattern.

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Preparing : the restaurant accepted it
    New --> Cancelled : the customer cancelled
    Preparing --> OnTheWay : the driver picked it up
    Preparing --> Cancelled : the restaurant refused
    OnTheWay --> Delivered : the customer received it
    Delivered --> [*]
    Cancelled --> [*]
```

`[*]` is the start and the end. An arrow with a label is a **transition** with the **event** that triggers it. If something is not on the diagram (for example, `Delivered → Preparing`), the code must not allow it either.

## The activity diagram: the algorithm of a process

An **activity diagram** is a flowchart of a process with branches. Mermaid draws it as a `flowchart`. You have seen diagrams like this in every chapter of the book.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    S["new order"] --> Q1{"are the dishes<br>available?"}
    Q1 -- no --> X["cancel<br>tell the customer"]
    Q1 -- yes --> Q2{"did the payment<br>go through?"}
    Q2 -- no --> X
    Q2 -- yes --> K["send to the kitchen"]
    K --> D["find a driver"]
    D --> OK["the order is in progress"]

    class S,K,D step
    class Q1,Q2 decision
    class X error
    class OK success
```

## All 14 UML 2 diagrams

| Group | Diagram | What it shows | Mermaid | In this chapter |
|---|---|---|---|---|
| Structural | **Class** | classes, attributes, relationships | `classDiagram` | yes, in every pattern |
| Structural | **Object** | specific objects at one moment in time | with `classDiagram` or `flowchart` | Composite, Flyweight |
| Structural | Component | the modules of a system and their interfaces | with `flowchart` | section [“Architecture Patterns in Python: Repository, DDD, CQRS and More”](../architecture/index.md) |
| Structural | Package | classes grouped into packages | with `flowchart` and `subgraph` | section [“Architecture Patterns in Python: Repository, DDD, CQRS and More”](../architecture/index.md) |
| Structural | Deployment | servers, containers, nodes | with `flowchart` | — |
| Structural | Composite structure | the internal structure of a class | — | — |
| Structural | Profile | extensions of UML itself | — | — |
| Behavioral | **Sequence** | calls between objects over time | `sequenceDiagram` | yes, most behavioral patterns |
| Behavioral | **State machine** | the states of an object and the transitions | `stateDiagram-v2` | State, Memento |
| Behavioral | **Activity** | the algorithm of a process | `flowchart` | Chain, Template Method, section [“Which Design Pattern to Use: a Table from Problem to Pattern”](../choosing/how_to_choose.md) |
| Behavioral | Use case | who does what with the system | with `flowchart` | section [“Architecture Patterns in Python: Repository, DDD, CQRS and More”](../architecture/index.md) |
| Behavioral | Communication | the same calls as in a sequence diagram, but as a graph | with `flowchart` | Mediator |
| Behavioral | Interaction overview | sequence fragments connected by an activity | — | — |
| Behavioral | Timing | state changes on a time scale | — | — |

The main rule of UML in practice: **draw exactly as much as you need to explain the decision**. A diagram that repeats every field of the code is out of date in a week. A diagram with five classes and three lines explains the architecture for years.

## Check your understanding

<details markdown="1">
<summary><code>Order</code> creates its <code>OrderItem</code> objects in the constructor. Which diamond do you draw?</summary>

A filled one: the order itself creates the items, and without it they have no meaning. This is composition.

</details>

<details markdown="1">
<summary>A method takes <code>tariff</code> as a parameter and does not store it anywhere. Is it an association?</summary>

No, it is a dependency: a dashed arrow. An association appears when the object is kept in an attribute.

</details>

<details markdown="1">
<summary>The state diagram has no arrow "On the way → Cancelled". Was it forgotten, or is that right?</summary>

The diagram says there is no such transition, so the code must forbid it. If Iryna disagrees, the mistake is visible on the diagram, before any code is written.

</details>

**Change one requirement.** A courier may carry up to three orders at once. Which multiplicity changes, and what happens to the attribute `current_order`?

**What comes next.** Now we can draw classes and relationships. It remains to understand which relationships to choose: [OOP principles](oop_principles.md).

<!-- links -->

## Related pages and links

- **In this book:** [What Is a Design Pattern? The 23 GoF Patterns Explained](what_is_a_pattern.md) · [OOP Principles in Python: Examples, Composition or Inheritance](oop_principles.md) · [State Pattern in Python: State Machine Example](../behavioral/state.md)
- **Python Fundamentals:** [Who owns the receipts? Classes and instances](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/) · [Inheritance and polymorphism in delivery quotes](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/)
