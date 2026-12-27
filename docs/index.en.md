---
title: "Architecture and Patterns in Python"
description: "An open book on architecture and design patterns in Python: clean architecture, SOLID, the 23 GoF patterns, choosing a database and framework, AI agents."
---

# Architecture and Patterns in Python

**In short.** The book explains the 23 design patterns and application architecture in Python: when a pattern is really needed and when one function is enough. Each chapter starts with a problem in the code, then come an example, a diagram and a shorter Python version. The book is free and open.

Anna can write classes, but each one comes out "however it comes out". One day the dispatch office of "Smachno + Taxi" asks for a fourth way to calculate delivery, and that means opening a function with 40 lines of `if/elif` that everyone is afraid to touch. Maksym says: "It is not your mistake. There are known shapes of code for problems like this, and they have names."

This book is about those shapes: how to split a program into layers, which design patterns you really need in Python, and when one function is enough instead of a pattern. It is also about decisions beyond patterns: how to design the database and the classes, which database, framework and frontend to choose, how to plug in a language model. All the examples live in one system: restaurants prepare orders, couriers deliver them, and the dispatch office coordinates everything.

## Who it is for

For people who already write classes in Python and have a project that is getting hard to change. If classes, inheritance or `@property` are still new to you, start with the chapters on [classes](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/) and [inheritance](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) in Python Fundamentals.

## Where to start

- **Reading in order:** [what a pattern is](foundations/what_is_a_pattern.md), then [clean architecture](foundations/clean_architecture.md) and [SOLID](foundations/solid.md).
- **Something hurts in your code:** the table in [Which Design Pattern to Use: a Table from Problem to Pattern](choosing/how_to_choose.md) leads from the problem to the pattern.
- **You are starting a new application:** [from facts to tables](architecture/schema_design.md), then [choosing a database](architecture/choose_database.md) and a [framework](architecture/choose_framework.md).
- **You are adding a language model or an agent:** [the model behind a port](architecture/llm_port.md).
- **You want to see it all in one project:** [refactoring step by step](refactoring/smachno_taxi.md).
- **Checking yourself:** [questions with answers](reference/self_check.md).

You can copy and run every code example: the output shown under it comes from a real run.

## Contents

### Part I. Foundations: layers, UML, principles

- [What Is a Design Pattern? The 23 GoF Patterns Explained](foundations/what_is_a_pattern.md)
- [Clean Architecture in Python: Example with Ports and Adapters](foundations/clean_architecture.md)
- [UML Class and Sequence Diagrams with Python Examples](foundations/uml.md)
- [OOP Principles in Python: Examples, Composition or Inheritance](foundations/oop_principles.md)
- [SOLID Principles in Python Explained with Examples](foundations/solid.md)
- [Functions Instead of Classes in Python: Callable and partial](foundations/functions_instead_of_classes.md)

### Part II. Creational patterns

- [Creational Patterns in Python and the Simple Factory](creational/index.md)
- [Factory Method Pattern in Python: Example and UML](creational/factory_method.md)
- [Abstract Factory Pattern in Python: Example and UML](creational/abstract_factory.md)
- [Builder Pattern in Python: Example, UML and dataclass](creational/builder.md)
- [Prototype Pattern in Python: copy vs deepcopy](creational/prototype.md)
- [Singleton Pattern in Python: Five Ways and Their Problems](creational/singleton.md)
- [Factory Method vs Abstract Factory vs Builder in Python](creational/comparison.md)

### Part III. Structural patterns

- [Structural Design Patterns in Python: Which One to Use](structural/index.md)
- [Adapter Pattern in Python: Example and UML](structural/adapter.md)
- [Bridge Pattern in Python: Example and UML Diagram](structural/bridge.md)
- [Composite Pattern in Python: a Tree Example with UML](structural/composite.md)
- [Decorator Pattern in Python: Example and @decorator](structural/decorator.md)
- [Facade Pattern in Python: Example and UML](structural/facade.md)
- [Flyweight Pattern in Python: Example That Saves Memory](structural/flyweight.md)
- [Proxy Pattern in Python: Cache and Access Control Example](structural/proxy.md)
- [Adapter vs Decorator vs Proxy vs Facade in Python](structural/comparison.md)

### Part IV. Behavioral patterns

- [Behavioral Design Patterns in Python: Which One to Use](behavioral/index.md)
- [Chain of Responsibility Pattern in Python: Example and UML](behavioral/chain_of_responsibility.md)
- [Command Pattern in Python: Undo and History Example](behavioral/command.md)
- [Interpreter Pattern in Python: a Small Rule Language](behavioral/interpreter.md)
- [Iterator Pattern in Python: Example with a Generator](behavioral/iterator.md)
- [Mediator Pattern in Python: Example and UML](behavioral/mediator.md)
- [Memento Pattern in Python: Undo with Snapshots](behavioral/memento.md)
- [Observer Pattern in Python: Example with Events](behavioral/observer.md)
- [State Pattern in Python: State Machine Example](behavioral/state.md)
- [Strategy Pattern in Python: Example Instead of if/elif](behavioral/strategy.md)
- [Template Method Pattern in Python: Example and UML](behavioral/template_method.md)
- [Visitor Pattern in Python: Example with singledispatch](behavioral/visitor.md)
- [Strategy vs State Pattern, Observer vs Mediator in Python](behavioral/comparison.md)

### Part V. Application architecture

**Patterns**

- [Architecture Patterns in Python: Repository, DDD, CQRS and More](architecture/index.md)
- [Domain-Driven Design in Python: Entity, Value Object, Aggregate](architecture/ddd_building_blocks.md)
- [Repository Pattern in Python: Example with SQLite and Tests](architecture/repository.md)
- [Unit of Work Pattern in Python: Example with commit and rollback](architecture/unit_of_work.md)
- [Service Layer Pattern in Python: One Use Case, Many Entrances](architecture/service_layer.md)
- [Domain Events and the Transactional Outbox Pattern in Python](architecture/domain_events.md)
- [CQRS in Python: Example, Read Model and the N+1 Problem](architecture/cqrs_and_events.md)
- [Python Architecture Example: All Patterns in One Program](architecture/all_together.md)
- [Dependency Injection in Python: Composition Root Example](architecture/composition_root.md)

**Designing the database and the classes**

- [Database Schema Design: Steps, Normalization, Example](architecture/schema_design.md)
- [Class Design in Python: Class Card, Value Object, Example](architecture/class_design.md)
- [Active Record vs Data Mapper: Django ORM and SQLAlchemy](architecture/classes_and_tables.md)
- [Zero-Downtime Database Migrations: Expand, Migrate, Contract](architecture/schema_evolution.md)

**Choosing technologies**

- [Which Database to Choose: SQL vs NoSQL, Graph and Vector](architecture/choose_database.md)
- [DuckDB and Parquet in Python: Where to Keep Data for Reports](architecture/analytics_data.md)
- [Django vs FastAPI vs Flask: Which One to Choose](architecture/choose_framework.md)
- [HTMX vs React vs Vue for Django: How to Choose a Frontend](architecture/choose_frontend.md)

**The application and AI agents**

- [LLM in a Python App: Port, Fake Model, Tests and First Eval](architecture/llm_port.md)
- [AI Agent in Python from Scratch: the Agent Loop](architecture/agent_loop.md)
- [AI Agent Tools in Python: Permissions and an MCP Server](architecture/agent_tools.md)
- [AGENTS.md and import-linter: Architecture for AI Agents](architecture/agent_codebase.md)

**Several services**

- [Distributed System Patterns: Circuit Breaker, Saga, Retry](architecture/distributed_and_ui.md)

### Part VI. Refactoring to patterns

- [Refactoring Python Code to Patterns: Step-by-Step Example](refactoring/smachno_taxi.md)
- [Specification Pattern in Python: Filters You Can Combine](refactoring/titanic.md)
- [Composition over Inheritance in Python: a Car Example](refactoring/cars.md)

### Part VII. How to choose

- [Which Design Pattern to Use: a Table from Problem to Pattern](choosing/how_to_choose.md)
- [Clean Code in Python: Code Smells and Antipatterns](choosing/clean_code.md)
- [Design Patterns in the Python Standard Library](choosing/standard_library.md)

### Reference

- [Design Patterns Interview Questions and Answers for Python](reference/self_check.md)
- [Software Architecture Glossary: Patterns and Terms](reference/glossary.md)
- [Design Patterns and Software Architecture Books: Sources](reference/sources.md)

## Other books

- [Python Fundamentals](https://nikoriak.dev/python-fundamentals/en/): the basics of Python, classes and OOP that this book grows from.
- [Notes Chat App](https://nikoriak.dev/notes_chat_app/en/): services and selectors in a real Django application.
- [News Hub](https://nikoriak.dev/news_hub/en/): the repository, dependencies and a database session per request in FastAPI.
- [All books](https://nikoriak.dev/en/books/)
