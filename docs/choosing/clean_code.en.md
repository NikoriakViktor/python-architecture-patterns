---
title: "Clean code in Python: smells, antipatterns and needless patterns"
description: "Clean code in Python: smells that patterns cure, antipatterns, the Law of Demeter, CQS and F.I.R.S.T. tests."
---

# Clean code in Python: smells, antipatterns and needless patterns

Patterns answer the question "how do I arrange this?". **Clean code** (Robert Martin, *Clean Code*, 2008) answers the question "how do I see that something is arranged badly?". Its list of **code smells** (marked G1–G36 in chapter 17 of the book) is the best detector of places that need a pattern.

## What clean code is

Martin collected definitions from several authors. Bjarne Stroustrup: clean code is **elegant and efficient**, its logic is **straightforward**, so that it is hard for bugs to hide; dependencies are **minimal**; error handling is **complete**; and it **does one thing well**. Dave Thomas adds: code without tests cannot be clean.

Kent Beck's **four rules of simple design** (in order of importance):

1. it passes all the tests;
2. it contains no duplication;
3. it expresses the intent of the programmer;
4. it has as few classes and methods as possible.

The fourth rule directly forbids "patterns for the sake of patterns".

## Smells that patterns cure

#### G23: "one switch per type"

For each kind of choice in a program there should be **no more than one** `switch`/`if-elif`, and it should create polymorphic objects that do everything else themselves. This is exactly step 2 of the refactoring (section [“Refactoring to patterns in Python, step by step”](../refactoring/smachno_taxi.md)): `if kind == …` was replaced by one choice, inside the factory.

#### G14: Feature Envy

A method uses the data of **another** object more often than its own: it "envies" that object. The cure is to move the method to where the data is.

```python
class Order:
    def __init__(self, items, discount):
        self.items, self.discount = items, discount


class ReceiptBad:
    def total(self, order):                    # ❌ everything comes from order
        s = sum(price for _, price in order.items)
        return s - s * order.discount // 100


class OrderGood:
    def __init__(self, items, discount):
        self.items, self.discount = items, discount

    def total(self):                           # ✅ the method lives next to its data
        s = sum(price for _, price in self.items)
        return s - s * self.discount // 100


items = [("borscht", 120), ("uzvar", 35)]
print(ReceiptBad().total(Order(items, 10)), OrderGood(items, 10).total())
```

```text
140 140
```

#### The Law of Demeter: "talk only to your friends"

A method may call the methods of its own object, of its parameters, of objects that it created itself, and of its own attributes. But it may **not** call the methods of objects that these "friends" returned. The chain `a.b().c().d()` is a "train wreck": the code knows the inner structure of three classes that are not its own.

```python
class Phone:
    def __init__(self, number):
        self.number = number


class Driver:
    def __init__(self, phone):
        self._phone = phone

    def contact(self):                         # ✅ the driver knows how to be contacted
        return self._phone.number


class Delivery:
    def __init__(self, driver):
        self.driver = driver


d = Delivery(Driver(Phone("+380671112233")))
print(d.driver._phone.number)                  # ❌ we know the structure of Driver and Phone
print(d.driver.contact())                      # ✅ we know only the interface of Driver
```

```text
+380671112233
+380671112233
```

Facade and Mediator are the Law of Demeter at the level of subsystems.

#### Command–Query Separation (CQS)

A method either **changes** state (a command, returns `None`) or **answers** a question (a query, changes nothing). `list.sort()` is a command, `sorted()` is a query. A method `set_status("x")` that returns `True`/`False` makes the reader guess: "is this a check or a change?". At the level of architecture CQS becomes CQRS (section [“CQRS, domain events and a message bus in Python”](../architecture/cqrs_and_events.md)).

#### Temporal Coupling

Methods must be called in a certain order, but the code does not show it: `builder.reset(); builder.load(); builder.run()`. The cure is to make the order explicit: the result of one step becomes an argument of the next one, or a Template Method fixes the order in one method.

#### The antisymmetry of data and objects

| | Objects (classes with behavior) | Data structures (dict, dataclass without methods) |
|---|---|---|
| Do they hide data? | yes, they show operations | no, they show data |
| Easy to add… | **a new type** (a new class, the same interface) | **a new operation** (a new function) |
| Hard to add… | a new operation (in all the classes) | a new type (in all the functions) |

Neither of them is the "right" one: choose by what will change more often. Visitor is an attempt to get the advantages of data structures in the world of objects (an operation is easy to add); State and Strategy are the opposite.

## Antipatterns

| Antipattern | Sign | Cure |
|---|---|---|
| **God Object** | a class of 2000 lines that knows everything: `DeliveryService` from section [“Refactoring to patterns in Python, step by step”](../refactoring/smachno_taxi.md) before the refactoring, if it keeps growing | SRP, Facade + services, Repository |
| **Singletonitis** | "it is handy to get it from anywhere" → global state everywhere | Dependency Injection, composition root |
| **Golden Hammer** | "I have just learned Visitor, so now it is everywhere" | the rule "start from the pain", section [“How to choose a design pattern”](how_to_choose.md) |
| **Speculative Generality** | interfaces and factories "for the future" that have one implementation | YAGNI; add the abstraction when a second implementation appears |
| **Anemic Model** | entity classes are only fields, and all the logic is in "managers" | move the rules into the entities (the cure for Feature Envy) |
| **Lasagna** | more layers than content: controller → service → manager → repository → DAO for one `SELECT` | clean architecture "as needed" (section [“Clean architecture in Python: layers, ports and adapters”](../foundations/clean_architecture.md)) |
| **Poltergeist** | a class that lives for a moment and only passes a call on | delete it, call directly |
| **Copy-paste** | identical blocks with small differences | Template Method, Strategy, a function |

Three short rules that hold back excess:

- **YAGNI** (You Aren't Gonna Need It): do not write what nobody has asked for yet;
- **KISS** (Keep It Simple): the simplest solution that works;
- **DRY** (Don't Repeat Yourself): one piece of knowledge in one place; but two similar lines are not yet duplicated knowledge.

## Clean tests: F.I.R.S.T.

Patterns make code **testable** (ports, fakes, DI). The tests themselves must be clean too:

| Letter | Requirement | How patterns help |
|---|---|---|
| **F**: Fast | milliseconds | `FakeRepository` instead of a database |
| **I**: Independent | tests do not depend on each other | no singletons with state; each test builds its own objects |
| **R**: Repeatable | the same result anywhere | time, network, randomness go through ports |
| **S**: Self-validating | a "yes/no" result, without reading logs | `assert`, not `print` |
| **T**: Timely | written together with the code | TDD: test → code → refactoring |

<!-- links -->

## Related pages and links

- **In this book:** [SOLID principles in Python with examples](../foundations/solid.md) · [Refactoring to patterns in Python, step by step](../refactoring/smachno_taxi.md) · [How to choose a design pattern](how_to_choose.md)
- **Python Fundamentals:** [Testing a pricing rule with pytest](https://nikoriak.dev/python-fundamentals/en/04_program/09_pytest/)
- **Notes Chat App (Django):** [Part VIII. Testing and Quality](https://nikoriak.dev/notes_chat_app/en/08_testing_and_quality/)
- **Python documentation:** [`unittest.mock`](https://docs.python.org/3/library/unittest.mock.html)
