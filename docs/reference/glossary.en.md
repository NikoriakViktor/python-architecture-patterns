---
title: "Glossary of architecture and patterns"
description: "Short definitions of architecture and pattern terms: aggregate, port, adapter, dependency inversion and others."
---

# Glossary of architecture and patterns

| Term | Meaning |
|---|---|
| **Aggregate** | a cluster of objects around a root entity that changes as a whole in one transaction |
| **Adapter** (in architecture) | an implementation of a port in the outer circle: a database repository, an API client, an HTTP route |
| **Antisymmetry of data and objects** | objects hide data and show operations (a type is easy to add); data structures show data (an operation is easy to add) |
| **AOP** (aspect-oriented programming) | separating cross-cutting concerns (logging, transactions) from business logic; in Python, mostly decorators |
| **BDUF** (Big Design Up Front) | detailed design of the whole architecture before any code is written; the opposite of evolutionary architecture |
| **Deadlock** | threads wait forever for resources held by each other |
| **Dependency Injection** (DI) | an object receives its dependencies from outside (as parameters) and does not create them itself |
| **Law of Demeter** | a method talks only to its "friends": itself, its parameters, its own attributes and the objects it created |
| **Code smell** | a sign in the code that points to a deeper problem in its structure |
| **Cohesion** | how much the methods of a class work with the same fields; high is good |
| **Coupling** | how much modules depend on each other; low is good |
| **Invariant** | a rule that is always true for an object (balance ≥ 0) |
| **Encapsulation** | hiding state and details behind an interface, so that an object cannot become invalid |
| **Composition Root** | the only place (`main.py`, `bootstrap.py`) where concrete adapters are put into the ports |
| **CQS / CQRS** | separating commands (they change) from queries (they read): at the level of a method / at the level of architecture |
| **DDD** | Domain-Driven Design: the code models the domain in the domain's own language |
| **Value Object** | an immutable object whose identity is the values of all its attributes (`Money(120)`) |
| **Entity** | an object with an identifier and a life cycle (`Order("A-1")`) |
| **F.I.R.S.T.** | requirements for tests: Fast, Independent, Repeatable, Self-validating, Timely |
| **Feature Envy** (G14) | a method uses the data of another class more often than its own |
| **Functional interface** | a contract with one operation; in Python, `Callable` or a `Protocol` with `__call__` |
| **Message Bus** | a dispatcher that delivers commands and events to the registered handlers |
| **Design pattern** | a named typical solution to a repeated design problem, with known consequences |
| **Port** | an interface that the inner circle declares to reach the outside world |
| **Dependency rule** | in clean architecture, dependencies in the code point only inward |
| **Protocol** (`typing.Protocol`) | a structural contract: any class with the required methods fits, without inheritance |
| **Refactoring** | a change to the internal structure of code without a change in its external behavior |
| **Repository** | an abstraction of storage as a collection in memory: `add`, `get` |
| **Service layer** | use cases that orchestrate the model, the repositories and the UoW |
| **SOLID** | five principles of object-oriented design: SRP, OCP, LSP, ISP, DIP |
| **Temporal coupling** | functions must be called in a certain order, but the code does not express it |
| **Unit of Work** | an atomic group of changes: `commit` everything or `rollback` everything |
| **UML 2** | a standard language of software diagrams: 14 types; the everyday ones are class, sequence, state and activity diagrams |
| **YAGNI / KISS / DRY** | do not do what is not needed / keep it simple / one piece of knowledge in one place |

<!-- links -->

## Related pages and links

- **In this book:** [Design pattern questions and answers](self_check.md) · [What is a design pattern?](../foundations/what_is_a_pattern.md)
