---
title: "Architecture Patterns in Python: Repository, DDD, CQRS and More"
description: "Architecture patterns in Python: ports and adapters, Repository, Unit of Work, Service Layer, CQRS, plus choosing a database, framework and cloud."
---

# Architecture Patterns in Python: Repository, DDD, CQRS and More

Section [“Clean Architecture in Python: Example with Ports and Adapters”](../foundations/clean_architecture.md) drew the circles. This section has the patterns that fill these circles in Python. The main source is *Architecture Patterns with Python* by Harry Percival and Bob Gregory (2020, also known as "Cosmic Python"), which brings the ideas of DDD and clean architecture to Python with Flask, SQLAlchemy and pytest.

Anna opened an empty project.

“I’ll copy the folders from the diagram. But if someone taps Pay twice, which folder stops the second charge?”

> Follow one payment. Where is the decision made, where is it recorded and what must survive a restart?

“Folder names guarantee nothing. I’ll start with our promise to the customer and find who keeps it at each step.”

**In short.** Architecture patterns decide where the rules, the database and the entrances live in an application and who calls whom. Unlike the GoF patterns, they concern the whole program, not a few classes. Start with the table of problems below: most applications need only one or two of them.

But architecture is more than patterns. This part has five blocks; read them in order or start with the one you need now:

1. **Patterns:** the domain model, Repository, Unit of Work, Service Layer, events, CQRS and Composition Root in "Smachno + Taxi", in minimal code that you can run.
2. **[Designing the database and the classes](schema_design.md):** how to get from facts to tables, from a scenario to classes, and how to change the schema of a running application.
3. **[Choosing technologies](choose_database.md):** the database, data for reports, the framework and the frontend. We add each technology when a simpler one no longer answers the question.
4. **[Cloud architecture](docker_image.md):** one Docker image, a monolith with workers or microservices, queue failures, a data lake with layers, where to run it, what to do in an outage and how much it costs.
5. **[The application and AI agents](llm_port.md):** a language model as a dependency, the agent loop, permissions of tools, and rules for an agent that writes code.

The patterns of the first block are divided into five groups:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    A["Architecture patterns in Python"]
    G1["1 · Style and isolation<br>ports and adapters, FCIS"]
    G2["2 · Domain model<br>Entity, Value Object, Aggregate"]
    G3["3 · Data access<br>Repository, Unit of Work"]
    G4["4 · Application layer<br>Service Layer, CQRS"]
    G5["5 · Events<br>Domain Events, Message Bus, Handlers"]
    A --> G1
    A --> G2
    A --> G3
    A --> G4
    A --> G5

    class A warning
    class G1,G2,G3,G4,G5 step
```

Anna and Solomiia review requests at Bread Basket. To experiment with storage, payments and delivery, Anna opens a practice copy of the Smachno service. Here she can stop a till halfway through a write and reproduce the failure. In scenes with Dmytro and Maksym we’ll test the same principle on news corrections.

## Style and isolation

**Ports and adapters** (the hexagonal architecture of Alistair Cockburn, 2005) is the same idea as the clean architecture from section [“Clean Architecture in Python: Example with Ports and Adapters”](../foundations/clean_architecture.md): the core declares **ports** (`abc.ABC` or `typing.Protocol`), and the outside world connects through **adapters** (a SQLAlchemy repository, a FastAPI route, a queue client).

**Functional Core, Imperative Shell** (Gary Bernhardt) is another view of the same boundary: in the center there are **pure functions** and immutable data (no `print`, no database, no clock), and all input and output is in a thin shell around them.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Ride:
    km: float
    hour: int


def fare(ride: Ride) -> int:                    # core: a pure function
    base = 30 + ride.km * 12
    night = ride.hour >= 23 or ride.hour < 6
    return round(base * 1.5 if night else base)


def main(rows):                                 # shell: reads and prints
    for line in rows:                           # (in real life: a file, a database, HTTP)
        km, hour = line.split(";")
        print(f"{line:>8} → {fare(Ride(float(km), int(hour)))} UAH")


main(["5;14", "5;23", "12.5;9"])
assert fare(Ride(5, 14)) == 90                  # the core is tested without any fakes
```

```text
    5;14 → 90 UAH
    5;23 → 135 UAH
  12.5;9 → 180 UAH
```

## Which problem to start with

### Patterns

| Question | Chapter |
|---|---|
| How do I test a rule without a database? | [Repository Pattern in Python: Example with SQLite and Tests](repository.md) |
| Why was one half of the changes saved and the other not? | [Unit of Work Pattern in Python: Example with commit and rollback](unit_of_work.md) |
| Why do the website and the bot behave differently? | [Service Layer Pattern in Python: One Use Case, Many Entrances](service_layer.md) |
| Why did a payment fail because of an SMS? | [Domain Events and the Transactional Outbox Pattern in Python](domain_events.md) |
| Why does a page with a list make a hundred queries? | [CQRS in Python: Example, Read Model and the N+1 Problem](cqrs_and_events.md) |

### The database and the classes

| Question | Chapter |
|---|---|
| A customer has two phones in the database. How do I store each fact once? | [Database Schema Design: Steps, Normalization, Example](schema_design.md) |
| The check is in one function and forgotten in another. Who owns the rule? | [Class Design in Python: Class Card, Value Object, Example](class_design.md) |
| Should classes mirror tables? | [Active Record vs Data Mapper: Django ORM and SQLAlchemy](classes_and_tables.md) |
| How do I rename a column without stopping the application? | [Zero-Downtime Database Migrations: Expand, Migrate, Contract](schema_evolution.md) |

### Technologies

| Question | Chapter |
|---|---|
| One database or four: document, graph, vector? | [Which Database to Choose: SQL vs NoSQL, Graph and Vector](choose_database.md) |
| Where do I keep history for reports, and do I need a data lake? | [DuckDB and Parquet in Python: Where to Keep Data for Reports](analytics_data.md) |
| Which decisions does a framework make for me, and which does it leave? | [Django vs FastAPI vs Flask: Which One to Choose](choose_framework.md) |
| When are templates not enough, and when do I need Vue or React? | [HTMX vs React vs Vue for Django: How to Choose a Frontend](choose_frontend.md) |

### Cloud architecture

| Question | Chapter |
|---|---|
| It works for me but not on the server. What exactly has to be delivered? | [Dockerfile for Python: Image, Layers and Secrets Explained](docker_image.md) |
| A report takes a minute. Is that a reason for microservices? | [Monolith with workers or microservices](monolith_workers.md) |
| Why was a task lost, or why did it run twice? | [Celery and Redis: worker failures](worker_failures.md) |
| The report shows one number and the dashboard another. Where is the truth? | [Data Lake in Python: Bronze, Silver and Gold Layers](data_layers.md) |
| A server, a PaaS, functions or Kubernetes? | [Where to Host a Python App: VPS, PaaS, Functions, Kubernetes](where_to_run.md) |
| The cloud is down. What can we do ourselves? | [Retry, Health Check and Backup in Python: Cloud Failures](cloud_failures.md) |
| How much will it cost, and why did we decide so? | [Cloud Cost Estimate in Python and an ADR Example](cloud_cost.md) |

### A language model and agents

| Question | Chapter |
|---|---|
| How do I plug in a language model and keep the tests independent of it? | [LLM in a Python App: Port, Fake Model, Tests and First Eval](llm_port.md) |
| Why did the bot say "done" and do nothing? | [AI Agent in Python from Scratch: the Agent Loop](agent_loop.md) |
| How do I stop the bot from refunding a stranger, or twice? | [AI Agent Tools in Python: Permissions and an MCP Server](agent_tools.md) |
| An agent wrote working code but broke the layers. How do I stop that? | [AGENTS.md and import-linter: Architecture for AI Agents](agent_codebase.md) |

**What comes next.** Let us start with rules that know nothing about a database or a framework: [the entity, the value object and the aggregate](ddd_building_blocks.md).

**Try another case.** After a restart the charity must contact only communities still waiting for a collection notice. What would you store and where would you check whether the subscription is current?

<!-- links -->

## Related pages and links

- **In this book:** [Clean Architecture in Python: Example with Ports and Adapters](../foundations/clean_architecture.md) · [Domain-Driven Design in Python: Entity, Value Object, Aggregate](ddd_building_blocks.md) · [Repository Pattern in Python: Example with SQLite and Tests](repository.md) · [Unit of Work Pattern in Python: Example with commit and rollback](unit_of_work.md) · [Service Layer Pattern in Python: One Use Case, Many Entrances](service_layer.md)
- **Notes Chat App (Django):** [Part VI. Application architecture](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/)
- **News Hub (FastAPI):** [Патерн Repository](https://nikoriak.dev/news_hub/05_databases/repository_pattern/) (in Ukrainian)
- **Read more:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
