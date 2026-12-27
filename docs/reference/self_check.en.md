---
title: "Design Patterns Interview Questions and Answers for Python"
description: "Questions on design patterns, SOLID, UML and clean architecture with short answers: preparation for an interview and practical tasks in Python."
---

# Design Patterns Interview Questions and Answers for Python

**In short.** Here are 16 questions on patterns, SOLID, UML and clean architecture with short answers. Answer yourself first, then open “Answers”. People most often confuse these pairs: State and Strategy, Factory Method and Abstract Factory, Decorator and Proxy.

## Short questions

1. What is the difference between a class diagram and a sequence diagram? Which of them will you draw to explain Observer?
2. How do you show in Mermaid: "a `Menu` is made of `Dish` objects, and a dish does not exist without a menu"? And "a restaurant has couriers, but a courier also lives without the restaurant"?
3. State the dependency rule of clean architecture. Why should `domain/order.py` not import `sqlite3`?
4. What are a port and an adapter? Give a pair from "Smachno + Taxi".
5. How does Factory Method differ from Abstract Factory in its mechanism (inheritance or composition)?
6. Name two traps of the classic singleton through `__new__` and two Pythonic ways to avoid them.
7. Adapter, Decorator and Proxy look the same. What makes each one different?
8. State or Strategy: who changes the current behavior object in each of them?
9. How does the push model of Observer differ from the pull model? What is `weakref.WeakSet` for?
10. Give an example that breaks the Liskov principle and explain how to fix it by splitting the contract.
11. What is a Unit of Work, and why is it convenient to make it a context manager in Python?
12. What is the smell "Feature Envy" (G14)? Which refactoring cures it?
13. What does the rule "one switch" (G23) mean? Which refactoring step in section [“Refactoring Python Code to Patterns: Step-by-Step Example”](../refactoring/smachno_taxi.md) applies it?
14. What does F.I.R.S.T. stand for? How does `FakeRepository` help with two of these letters?
15. Name Kent Beck's four rules of simple design. Which of them holds back "patterns for the sake of patterns"?
16. Which four conditions must hold at the same time for a deadlock? (hint: [Introduction to concurrency](https://nikoriak.dev/python-fundamentals/en/07_concurrency/01_concurrency_intro/))

<details markdown="1">
<summary>Answers</summary>

1. A class diagram shows **structure** (who knows whom); a sequence diagram shows **behavior over time** (who calls whom). Observer needs both: the class diagram to show `Subject o-- Observer`, the sequence diagram to show the loop `notify → update`.
2. `Menu *-- Dish` (composition, a filled diamond) and `Restaurant o-- Courier` (aggregation, an empty diamond).
3. Dependencies in the code point only inward. If the domain imports `sqlite3`, any change of the database touches the business rules, and a test of the rules needs a database.
4. A port is an interface that the inner circle declares (`OrderRepository` with `add`); an adapter is an implementation in the outer circle (`SqliteOrderRepository`, `FakeRepo`).
5. Factory Method uses inheritance: a subclass of the creator overrides a method. Abstract Factory uses composition: a factory object is passed to the client, and it creates a whole family.
6. `__init__` is called on every `Settings()` and overwrites the state; a subclass inherits the parent's `_instance`. To avoid this: a module or a `@cache` function (and also a metaclass with a separate instance for each class).
7. Adapter **changes** the interface; Decorator has the same interface + **new behavior**; Proxy has the same interface + **access control** (cache, permissions, laziness).
8. In Strategy the **client** chooses the strategy and puts it in; in State the **state itself** decides which state is next (`order.state = Cooking()`).
9. Push: the publisher passes all the data as arguments; pull: it passes itself, and the subscriber reads what it needs. A `WeakSet` does not keep subscribers alive when the rest of the program has forgotten them, so there is no memory leak.
10. `ArchivedReceipt(Receipt)` raises an exception in `save()`. The fix: a base `ReadableReceipt` (only `show`), with `Receipt` and `ArchivedReceipt` as separate classes; `save_all` accepts only `Receipt`.
11. An atomic group of changes: either `commit` or `rollback`. `__exit__` is always called, even when there is an exception, so it is impossible to "forget the rollback".
12. A method works with the data of another object more than with its own. The cure is to move the method into the class whose data it uses (Move Method).
13. For each kind of choice, no more than one `switch`/`if-elif`, which creates polymorphic objects. In section [“Refactoring Python Code to Patterns: Step-by-Step Example”](../refactoring/smachno_taxi.md) this is step 2, the factory with a registry.
14. Fast, Independent, Repeatable, Self-validating, Timely. A fake makes tests fast (F) and repeatable (R): no database and no network.
15. Passes the tests; no duplication; expresses intent; as few classes and methods as possible. The fourth one holds back unnecessary abstractions.
16. Mutual exclusion; hold and wait; no preemption; circular wait. It is enough to break one of them, for example by always taking the locks in the same order.

</details>

## Practical tasks

1. **UML.** Draw a class diagram for `DeliveryService`, `Order` and `Delivery` from the chapter "Classes and instances", with multiplicities. Which relationships are composition, and which are association?
2. **Strategy.** Add a "weekend" tariff (−10%, a decorator) to section [“Refactoring Python Code to Patterns: Step-by-Step Example”](../refactoring/smachno_taxi.md) and check that `promo(weekend(night(taxi)))` is calculated correctly.
3. **State.** Add the state "returned" after "delivered" (the event `return`) to the transition table in section [“Refactoring Python Code to Patterns: Step-by-Step Example”](../refactoring/smachno_taxi.md). Update the state diagram so that it matches the code again.
4. **Observer.** Rewrite `Events` from section [“Refactoring Python Code to Patterns: Step-by-Step Example”](../refactoring/smachno_taxi.md) so that the subscribers are stored in a `weakref.WeakSet` (hint: lambda functions will then disappear at once. Why? How can you get around it?).
5. **Clean architecture.** Split the code from section [“Clean Architecture in Python: Example with Ports and Adapters”](../foundations/clean_architecture.md) into the packages `domain/`, `application/`, `adapters/` and `main.py`, and check with a search that there is no `import sqlite3` in `domain/`.
6. **Titanic.** Add a specification `Spec.between(attr, low, high)` and compute the survival of class 3 passengers aged from 18 to 40.

## Questions to think over

1. **Quality debt.** How does neglecting code quality for the sake of fast releases make a team less productive? Describe the mechanism using `DeliveryService` from section [“Refactoring Python Code to Patterns: Step-by-Step Example”](../refactoring/smachno_taxi.md): what will happen to it after ten new requirements without refactoring?
2. **Objects or data structures.** Using the antisymmetry (10.2), describe a situation in "Smachno + Taxi" where the procedural approach (dataclass + functions) is better than a class hierarchy, and the other way around.
3. **Tests as the freedom to change.** Argue for the claim "code without tests cannot be clean". How do the ports and fakes from section [“Clean Architecture in Python: Example with Ports and Adapters”](../foundations/clean_architecture.md) make the refactoring from section [“Refactoring Python Code to Patterns: Step-by-Step Example”](../refactoring/smachno_taxi.md) safe?
4. **Concurrency.** Why is clean concurrent code harder to write? How are the thread-safe [singleton](../creational/singleton.md) and the readers–writers problem connected with the chapter on concurrency?
5. **Creation separate from use.** How do the [composition root](../architecture/composition_root.md) and Dependency Injection let you avoid designing everything in advance (BDUF) and grow the architecture step by step?

<!-- links -->

## Related pages and links

- **In this book:** [Software Architecture Glossary: Patterns and Terms](glossary.md) · [Which Design Pattern to Use: a Table from Problem to Pattern](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Practice — Design patterns](https://nikoriak.dev/python-fundamentals/en/practice/05_oop/07_patterns/)
