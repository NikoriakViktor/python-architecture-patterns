---
title: "Clean Code in Python: Code Smells and Antipatterns"
description: "Clean code in Python: code smells that patterns cure, antipatterns, the Law of Demeter, command-query separation and clean F.I.R.S.T. tests."
---

# Clean Code in Python: Code Smells and Antipatterns

Maksym is looking through Anna's code. He has not read a single line to the end yet, but he is already pointing at the screen: "Something is wrong here." "How do you know?" "It smells." This chapter is about what such a sense of smell is made of.

Anna split the long method in two.

“I’ll halve the function. But if I call the pieces part1 and part2, whose job gets easier?”

> Ask Solomiia to find where she can change just the message text. How many unrelated rules must she read?

“There’s my experiment. Let her try again after I rename and split the code. Then I’ll check the calculation still gives the same answer.”

**In short.** Clean code is easy to read and safe to change. A code smell is a sign that something is built badly: a long `if` by type in several places, a method that works with someone else's data, a long chain of dots. Each smell suggests which refactoring is needed.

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

Each smell below starts with a question. Try to answer before you read on.

### G23: "one switch per type"

> 🤔 **Predict first:** the same `if kind == "taxi"` stands in the price calculation, in the report and in the SMS. A drone appears. How many places will you remember?

For each kind of choice in a program there should be **no more than one** `switch`/`if-elif`, and it should create polymorphic objects that do everything else themselves. This is exactly step 2 of the refactoring (section [“Refactoring Python Code to Patterns: Step-by-Step Example”](../refactoring/smachno_taxi.md)): `if kind == …` was replaced by one choice, inside the factory.

### G14: Feature Envy

> 🤔 **Predict first:** the class `ReceiptBad` below has no field of its own. What does it say about the method `total`?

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

### The Law of Demeter: "talk only to your friends"

> 🤔 **Predict first:** the driver got a second phone, and `Driver` now holds a list. Which of the two `print` lines below will break?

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

<details markdown="1">
<summary>Check yourself</summary>

The first one: it knows that there is one phone and that it is in the field `_phone`. The second does not care, because the driver answers.

</details>

Facade and Mediator are the Law of Demeter at the level of subsystems.

### Command–Query Separation (CQS)

A method either **changes** state (a command, returns `None`) or **answers** a question (a query, changes nothing). `list.sort()` is a command, `sorted()` is a query. A method `set_status("x")` that returns `True`/`False` makes the reader guess: "is this a check or a change?". At the level of architecture CQS becomes CQRS (section [“CQRS in Python: Example, Read Model and the N+1 Problem”](../architecture/cqrs_and_events.md)).

### Temporal Coupling

Methods must be called in a certain order, but the code does not show it: `builder.reset(); builder.load(); builder.run()`. The cure is to make the order explicit: the result of one step becomes an argument of the next one, or a Template Method fixes the order in one method.

This is how it breaks:

```python
class DayReport:
    def load(self):
        self.rows = [120, 35]

    def total(self):
        return sum(self.rows)


try:
    print(DayReport().total())
except AttributeError as error:
    print("AttributeError:", error)


def load():
    return [120, 35]


def total(rows):
    return sum(rows)


print(total(load()))
```

```text
AttributeError: 'DayReport' object has no attribute 'rows'
155
```

In the second version you cannot mix up the order: without `load()` there is nothing to pass to `total`.

### The antisymmetry of data and objects

| | Objects (classes with behavior) | Data structures (dict, dataclass without methods) |
|---|---|---|
| Do they hide data? | yes, they show operations | no, they show data |
| Easy to add… | **a new type** (a new class, the same interface) | **a new operation** (a new function) |
| Hard to add… | a new operation (in all the classes) | a new type (in all the functions) |

Neither of them is the "right" one: choose by what will change more often. Visitor is an attempt to get the advantages of data structures in the world of objects (an operation is easy to add); State and Strategy are the opposite.

## Antipatterns

> 🤔 **Predict first:** you have learned 23 patterns. Which of the antipatterns below now threatens you the most?

| Antipattern | Sign | Cure |
|---|---|---|
| **God Object** | a class of 2000 lines that knows everything: `DeliveryService` from section [“Refactoring Python Code to Patterns: Step-by-Step Example”](../refactoring/smachno_taxi.md) before the refactoring, if it keeps growing | SRP, Facade + services, Repository |
| **Singletonitis** | "it is handy to get it from anywhere" → global state everywhere | Dependency Injection, composition root |
| **Golden Hammer** | "I have just learned Visitor, so now it is everywhere" | the rule "start from the pain", section [“Which Design Pattern to Use: a Table from Problem to Pattern”](how_to_choose.md) |
| **Speculative Generality** | interfaces and factories "for the future" that have one implementation | YAGNI; add the abstraction when a second implementation appears |
| **Anemic Model** | entity classes are only fields, and all the logic is in "managers" | move the rules into the entities (the cure for Feature Envy) |
| **Lasagna** | more layers than content: controller → service → manager → repository → DAO for one `SELECT` | clean architecture "as needed" (section [“Clean Architecture in Python: Example with Ports and Adapters”](../foundations/clean_architecture.md)) |
| **Poltergeist** | a class that lives for a moment and only passes a call on | delete it, call directly |
| **Copy-paste** | identical blocks with small differences | Template Method, Strategy, a function |

<details markdown="1">
<summary>Check yourself</summary>

The "golden hammer" and "speculative generality": when you know many shapes, you want to try them on. The question "what hurts?" stops you.

</details>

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

## Check your understanding

<details markdown="1">
<summary>Two methods have the same three lines. Is it duplication?</summary>

Only if they change for the same reason. If the tax and the tip happen to be calculated in the same way today, a shared function will tie together things that will part tomorrow.

</details>

<details markdown="1">
<summary>Does a smell always mean a mistake?</summary>

No. It is a reason to look. A single `if/elif` in a factory smells the same, but that is where it belongs.

</details>

<details markdown="1">
<summary>Why does the rule "as few classes as possible" come last?</summary>

First the code must work, not repeat itself and be clear. It is not worth removing classes at the price of clarity.

</details>

**Change one requirement.** Take your longest function and find one smell from this chapter in it. What is the smallest change that removes it?

**What comes next.** You have noticed the smell. Which shape helps against it: [how to choose a pattern](how_to_choose.md).

<!-- links -->

## Related pages and links

- **In this book:** [SOLID Principles in Python Explained with Examples](../foundations/solid.md) · [Refactoring Python Code to Patterns: Step-by-Step Example](../refactoring/smachno_taxi.md) · [Which Design Pattern to Use: a Table from Problem to Pattern](how_to_choose.md)
- **Python Fundamentals:** [Testing a pricing rule with pytest](https://nikoriak.dev/python-fundamentals/en/04_program/09_pytest/)
- **Notes Chat App (Django):** [Part VIII. Testing and Quality](https://nikoriak.dev/notes_chat_app/en/08_testing_and_quality/)
- **Python documentation:** [`unittest.mock`](https://docs.python.org/3/library/unittest.mock.html)
