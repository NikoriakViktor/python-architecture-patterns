---
title: "Architecture and Patterns in Python"
description: "An open book on architecture and design patterns in Python: clean architecture, SOLID, the 23 GoF patterns, choosing a database and framework, AI agents."
---

# Architecture and Patterns in Python

Anna can write classes, but each one comes out "however it comes out". One day the dispatch office of "Smachno + Taxi" asks for a fourth way to calculate delivery, and that means opening a function with 40 lines of `if/elif` that everyone is afraid to touch. Maksym says: "It is not your mistake. There are known shapes of code for problems like this, and they have names."

This book is about those shapes: how to split a program into layers, which design patterns you really need in Python, and when one function is enough instead of a pattern. It is also about decisions beyond patterns: how to design the database and the classes, which database, framework and frontend to choose, how to plug in a language model. All the examples live in one system: restaurants prepare orders, couriers deliver them, and the dispatch office coordinates everything.

## Who it is for

For people who already write classes in Python and have a project that is getting hard to change. If classes, inheritance or `@property` are still new to you, start with the chapters on [classes](https://nikoriak.dev/python-fundamentals/en/05_oop/01_classes/) and [inheritance](https://nikoriak.dev/python-fundamentals/en/05_oop/03_inheritance_polymorphism/) in Python Fundamentals.

## Where to start

- **Reading in order:** [what a pattern is](foundations/what_is_a_pattern.md), then [clean architecture](foundations/clean_architecture.md) and [SOLID](foundations/solid.md).
- **Something hurts in your code:** the table in [How to choose a design pattern](choosing/how_to_choose.md) leads from the problem to the pattern.
- **You are starting a new application:** [from facts to tables](architecture/schema_design.md), then [choosing a database](architecture/choose_database.md) and a [framework](architecture/choose_framework.md).
- **You are adding a language model or an agent:** [the model behind a port](architecture/llm_port.md).
- **You want to see it all in one project:** [refactoring step by step](refactoring/smachno_taxi.md).
- **Checking yourself:** [questions with answers](reference/self_check.md).

You can copy and run every code example: the output shown under it comes from a real run.

## Contents

### Part I. Foundations: layers, UML, principles

- [What is a design pattern?](foundations/what_is_a_pattern.md)
- [Clean architecture in Python: layers, ports and adapters](foundations/clean_architecture.md)
- [UML for Python developers: class, sequence and state diagrams](foundations/uml.md)
- [OOP principles behind design patterns](foundations/oop_principles.md)
- [SOLID principles in Python with examples](foundations/solid.md)
- [Functions instead of classes in Python patterns](foundations/functions_instead_of_classes.md)

### Part II. Creational patterns

- [Creational patterns and Simple Factory in Python](creational/index.md)
- [Factory Method pattern in Python](creational/factory_method.md)
- [Abstract Factory pattern in Python](creational/abstract_factory.md)
- [Builder pattern in Python](creational/builder.md)
- [Prototype pattern in Python: copy and deepcopy](creational/prototype.md)
- [Singleton in Python: five ways and their problems](creational/singleton.md)
- [Creational patterns compared: which one to choose](creational/comparison.md)

### Part III. Structural patterns

- [Structural patterns in Python](structural/index.md)
- [Adapter pattern in Python](structural/adapter.md)
- [Bridge pattern in Python](structural/bridge.md)
- [Composite pattern in Python](structural/composite.md)
- [Decorator pattern in Python](structural/decorator.md)
- [Facade pattern in Python](structural/facade.md)
- [Flyweight pattern in Python](structural/flyweight.md)
- [Proxy pattern in Python](structural/proxy.md)
- [Adapter vs Decorator vs Proxy vs Facade](structural/comparison.md)

### Part IV. Behavioral patterns

- [Behavioral patterns in Python](behavioral/index.md)
- [Chain of Responsibility pattern in Python](behavioral/chain_of_responsibility.md)
- [Command pattern in Python: undo and history](behavioral/command.md)
- [Interpreter pattern in Python](behavioral/interpreter.md)
- [Iterator pattern in Python](behavioral/iterator.md)
- [Mediator pattern in Python](behavioral/mediator.md)
- [Memento pattern in Python](behavioral/memento.md)
- [Observer pattern in Python: events and subscribers](behavioral/observer.md)
- [State pattern in Python: a finite state machine](behavioral/state.md)
- [Strategy pattern in Python](behavioral/strategy.md)
- [Template Method pattern in Python](behavioral/template_method.md)
- [Visitor pattern in Python and singledispatch](behavioral/visitor.md)
- [Behavioral patterns compared: Strategy vs State and others](behavioral/comparison.md)

### Part V. Application architecture

**Patterns**

- [Architecture patterns in Python](architecture/index.md)
- [DDD in Python: entity, value object and aggregate](architecture/ddd_building_blocks.md)
- [Repository pattern in Python: the database behind a port](architecture/repository.md)
- [Unit of Work in Python: all or nothing](architecture/unit_of_work.md)
- [Service Layer in Python: one use case for every entrance](architecture/service_layer.md)
- [Domain events in Python: a message bus and an outbox](architecture/domain_events.md)
- [CQRS in Python: writing apart from reading](architecture/cqrs_and_events.md)
- [Architecture patterns together: a complete Python example](architecture/all_together.md)
- [Composition Root and bootstrap.py in Python](architecture/composition_root.md)

**Designing the database and the classes**

- [Database design in Python: from facts to tables](architecture/schema_design.md)
- [Class design in Python: from a scenario to rules](architecture/class_design.md)
- [Classes and tables in Python: Active Record or Data Mapper](architecture/classes_and_tables.md)
- [Database migrations in Python: changing a live schema](architecture/schema_evolution.md)

**Choosing technologies**

- [Which database to choose: SQL, documents, graph, vectors](architecture/choose_database.md)
- [Data for reports: Parquet, DuckDB and a data lake in Python](architecture/analytics_data.md)
- [Django, FastAPI or Flask: how to choose a framework](architecture/choose_framework.md)
- [Django templates, HTMX, Vue or React: choosing a frontend](architecture/choose_frontend.md)

**The application and AI agents**

- [LLM behind a port in Python: the model as a dependency](architecture/llm_port.md)
- [The agent loop in Python: a model, tools and limits](architecture/agent_loop.md)
- [Agent tools in Python: login, permissions, idempotency](architecture/agent_tools.md)
- [Architecture for AI agents in Python: rules as tests](architecture/agent_codebase.md)

**Several services**

- [Patterns of distributed systems, APIs and user interfaces](architecture/distributed_and_ui.md)

### Part VI. Refactoring to patterns

- [Refactoring to patterns in Python, step by step](refactoring/smachno_taxi.md)
- [Refactoring to patterns: the Titanic analysis](refactoring/titanic.md)
- [Refactoring to patterns: car classes](refactoring/cars.md)

### Part VII. How to choose

- [How to choose a design pattern](choosing/how_to_choose.md)
- [Clean code in Python: smells, antipatterns and needless patterns](choosing/clean_code.md)
- [Design patterns in the Python standard library](choosing/standard_library.md)

### Reference

- [Design pattern questions and answers](reference/self_check.md)
- [Glossary of architecture and patterns](reference/glossary.md)
- [Sources on patterns and architecture](reference/sources.md)

## Other books

- [Python Fundamentals](https://nikoriak.dev/python-fundamentals/en/): the basics of Python, classes and OOP that this book grows from.
- [Notes Chat App](https://nikoriak.dev/notes_chat_app/en/): services and selectors in a real Django application.
- [News Hub](https://nikoriak.dev/news_hub/en/): the repository, dependencies and a database session per request in FastAPI.
- [All books](https://nikoriak.dev/en/books/)
