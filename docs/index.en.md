---
title: "Architecture and Patterns in Python"
description: "An open book on architecture and design patterns in Python: clean architecture, SOLID, the 23 GoF patterns, choosing a database and framework, AI agents."
---

# Architecture and Patterns in Python

**In short.** The book explains the 23 design patterns and application architecture in Python: when a pattern is really needed and when one function is enough. Each chapter starts with a problem in the code, then come an example, a diagram and a shorter Python version. The book is free and open.

## Table seven

“Anna, don’t tell him I told you. He’s on his second breakfast.”

Iryna stepped away from the door and Anna saw Maksym.

In the few days since he’d come home wounded from the front, Anna had pictured their reunion three times. In every version she walked across the café to meet him. Now she stood in the doorway, blocking a waiter carrying two plates of syrnyky.

Maksym stood up.

“Can I hug you?” she asked.

“Yes. Just let me put my tea down.”

He held her for a long time with one arm. The cup stayed in his other hand.

“Maksym, weren’t you going to put your tea down?”

“Yeah.”

At table seven he slid along the bench. This time he was the one making room beside him.

“We did say ten, didn’t we?” Anna asked.

“Ten.”

“When did you get here?”

“Iryna was unlocking the door.”

He broke off a piece of syrnyk.

“Last night I made a list for today. Pharmacy, pick up a parcel, meet you. The pharmacy’s open round the clock. I picked up the parcel yesterday because I was passing anyway. And there I was at half past six this morning, standing in the hall with my shoes on and my keys in my hand.”

Anna waited.

“I wanted to come home so badly, Anna. Now every day I have to think of somewhere to go just to get out of the house.”

She very nearly told him they could use somebody at the charity. She even knew which desk she’d give him. It embarrassed her how quickly she’d planned his morning for him.

“What if I hadn’t turned up today?”

“I’d have ordered a third breakfast.”

“Then slide the second one over here. I haven’t eaten.”

He handed her the plate and took one syrnyk for himself.

While they ate, his phone buzzed three times. Maksym glanced at the screen, scrolled through a few messages and put it down. A minute later he picked it up again.

“Six times they’ve sent me the same story. And I keep checking in case something’s changed.”

Below the headlines Anna spotted three unplayed voice messages from Dmytro.

“The Dmytro from university? The two of you handed in one term paper between you?”

“Two term papers. One disc. He still says I never gave him the disc back.”

Maksym played the last message.

“Max, I’m taking a shelf over to Mum’s on Saturday. She wants to know if you still like her cabbage buns. I said I’d ask, but she’s already made the dough.”

“We’ve been friends since our first year,” Maksym said. “I’ve been meaning to call him all week. I know he’ll ask how I am. What do I say then?”

“Well, do you still like them?”

Maksym smiled. He pressed record.

“Dima, six. And I’ve got your disc.”

The reply came while Anna was wiping sour cream off her sleeve.

“Mum wants to know how many for Anna.”

“Two,” she said straight into his phone.

“Funny,” Maksym said. “I used to help his mum set up her email. Now she reads the news once a day and I can’t put my phone down. Dima built her something with FastAPI. I’d like to see how it works.”

“Will you show me too?”

“What, have you finished telling me about your spreadsheets? You only got as far as the five hundred loaves that time.”

Anna turned all the way round to face him.

“You remember where you interrupted me?”

“I still don’t know if you had enough money.”

“Listen. If we bought them individually we’d have three hryvnias left. But we hadn’t even asked…”

“Hang on. Who agreed to sell you five hundred at the retail price?”

Anna laughed.

“There you are.”

She told him about Solomiia’s notebook. Then about Saturday and why she’d opened the same drawer twice. By the time Iryna came to clear the plates, both cups of tea had long gone cold.

On the way out Maksym paused at the door.

“Anna, what time do you have breakfast tomorrow?”

“Eight. I can make it earlier.”

“Eight’s good. I’ll try to get here at eight.”

[That evening Maksym called Dmytro. Read their conversation in News Hub](https://nikoriak.dev/news_hub/en/tutorials/15_cloud/checkpoint/#six-and-two)

## What the test counted

[At breakfast the next morning Maksym showed Anna News Hub. Try spotting the missing correction before she does.](https://nikoriak.dev/news_hub/en/tutorials/15_cloud/checkpoint/#correction)

On their way out Anna slipped the receipt into her pocket.

“Can I have that?” Maksym asked.

“I thought you wanted to keep the news down to one copy.”

“I want the bit in your handwriting.”

She gave him the receipt. He took a photo of the back and handed it back.

On the tram Anna opened the photo he’d sent her. There were two lines about bread, a bus number and an arrow between two times. Something still bothered her.

*What exactly did the agent’s first test check?* she wrote.

*That I got one message.*

*Would it have passed if the message had been blank?*

Three dots appeared, vanished, then appeared again.

*Just tried it. Yes.*

Anna opened her notebook. Beside “one message” she wrote “Can I still catch the bus?”

**Before you look at the next change**, decide what evidence you’d ask the agent for. Who can tell you whether the result is right?

## Two bags by the door

[On Saturday Olena tried switching off an alert while the message was still in the queue.](https://nikoriak.dev/news_hub/en/tutorials/15_cloud/checkpoint/#saturday)

By the time the shelf was level, Dmytro had drawn three boxes on the back of the instructions. The first held the timetable. The second held Olena’s choices. The third was the queue.

“Where does the decision go?” he asked.

Anna started to draw a fourth box.

“Another service?” Maksym asked.

“I was going to say yes.” She put the cap back on the pen. “What would I need to answer your mum if the internet went down right now?”

Dmytro covered the drawing with his hand.

“The job. Her current subscription. The latest version of the timetable,” Anna said. “Give me those three things on paper and I can tell you whether to send it.”

“Then what’s the fourth box for?”

Anna wrote `decide(job, active, timetable)` inside it.

“One function. The worker gets the current facts, asks the function and hands the message over only if the answer is yes. Now I can check the rule without sending your mum anything.”

**Change one fact.** Olena still wants her alert. While the job waits, the operator moves the departure again. Which part knows the new time? Which part should reject the old job? What would have to happen for the new time to reach Olena?

At the door Maksym picked up both bags.

“You could drop mine off tomorrow,” Anna said.

He put her bag down.

“Are you asking me to come over tomorrow?”

“Yes.”

“Good. I was running out of excuses to walk past your place.”

He picked up the bag again.

“And now?” she asked.

“Now I’m walking you home.”

## The fourth tariff

A few days later Iryna asked Anna to look at the Smachno + Taxi dispatch software. The drivers were already delivering in the rain, but the receipts showed no price for a rainy-day delivery. An AI agent added another `if` branch in a minute. Anna wrote “How much will the driver get?” in her notebook. She opened the courier app. It still showed the old amounts.

How many places would she have to find next time? How would she know she’d found them all?

In this book Anna works out how to split a program into layers, which design patterns you really need in Python, and when one function is enough instead of a pattern. It is also about decisions beyond patterns: how to design the database and the classes, which database, framework and frontend to choose, how to plug in a language model. All the examples live in one system: restaurants prepare orders, couriers deliver them, and the dispatch office coordinates everything.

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
