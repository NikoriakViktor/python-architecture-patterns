---
title: "Архітектурні патерни на Python: Repository, DDD, CQRS та інші"
description: "Архітектурні патерни на Python: порти й адаптери, Repository, Unit of Work, Service Layer, CQRS, а також вибір бази, фреймворку, хмари та AI-агентів."
---

# Архітектурні патерни на Python: Repository, DDD, CQRS та інші

**Коротко.** Архітектурні патерни вирішують, де в застосунку живуть правила, база даних і входи та хто кого викликає. На відміну від патернів GoF, вони стосуються всієї програми, а не кількох класів. Почни з таблиці проблем нижче: більшості застосунків потрібні лише один-два з них.

Розділ [«Чиста архітектура на Python: шари, порти, адаптери»](../foundations/clean_architecture.md) намалював кола. Тут — патерни, якими ці кола заповнюють у Python. Головне джерело — книга Гаррі Персіваля та Боба Грегорі *Architecture Patterns with Python* (2020, відома як «Cosmic Python»), що переносить ідеї DDD і чистої архітектури в Python з Flask, SQLAlchemy і pytest.

Але архітектура — це не лише патерни. Частина має п'ять блоків, і читати їх можна підряд або з того, який потрібен зараз:

1. **Патерни:** модель предметної області, Repository, Unit of Work, Service Layer, події, CQRS і Composition Root на «Смачно + Таксі», у мінімальному коді, який можна запустити.
2. **[Проєктування бази й класів](schema_design.md):** як від фактів дійти до таблиць, від сценарію до класів і як змінювати схему, коли застосунок працює.
3. **[Вибір технологій](choose_database.md):** база, дані для звітів, фреймворк і фронтенд. Кожну технологію додаємо тоді, коли простіша вже не відповідає на питання.
4. **[Хмарна архітектура](docker_image.md):** один образ Docker, моноліт із воркерами чи мікросервіси, збої черги, озеро даних із шарами, де запускати, що робити під час збою і скільки це коштує.
5. **[Застосунок і AI-агенти](llm_port.md):** мовна модель як залежність, цикл агента, права інструментів і правила для агента, який пише код.

Патерни першого блоку поділено на п'ять груп:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    A["Архітектурні патерни Python"]
    G1["1 · Стиль та ізоляція<br>порти й адаптери, FCIS"]
    G2["2 · Модель предметної області<br>Entity, Value Object, Aggregate"]
    G3["3 · Доступ до даних<br>Repository, Unit of Work"]
    G4["4 · Рівень застосунку<br>Service Layer, CQRS"]
    G5["5 · Події<br>Domain Events, Message Bus, Handlers"]
    A --> G1
    A --> G2
    A --> G3
    A --> G4
    A --> G5

    class A warning
    class G1,G2,G3,G4,G5 step
```

У «Хлібному кошику» Анна й Соломія перевіряють заявки громад. Для дослідів із базою, оплатою й доставкою Анна відкриває навчальну копію сервісу «Смачно». Тут можна зупинити касу посеред запису й повторити збій. У сценах із Дмитром і Максимом той самий принцип перевіримо на виправленнях новин.

## Стиль та ізоляція

**Порти й адаптери** (гексагональна архітектура Алістера Кокберна, 2005) — те саме, що чиста архітектура з розділу [«Чиста архітектура на Python: шари, порти, адаптери»](../foundations/clean_architecture.md): ядро оголошує **порти** (`abc.ABC` або `typing.Protocol`), зовнішній світ підключається **адаптерами** (репозиторій SQLAlchemy, маршрут FastAPI, клієнт черги).

**Функціональне ядро, імперативна оболонка** (Functional Core, Imperative Shell — Гері Бернгардт) — інший погляд на ту саму межу: у центрі **чисті функції** й незмінні дані (без `print`, без бази, без часу), а все введення-виведення — у тонкій оболонці навколо.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Ride:
    km: float
    hour: int


def fare(ride: Ride) -> int:                    # ядро: чиста функція
    base = 30 + ride.km * 12
    night = ride.hour >= 23 or ride.hour < 6
    return round(base * 1.5 if night else base)


def main(rows):                                 # оболонка: читає, друкує
    for line in rows:                           # (у житті — файл, база, HTTP)
        km, hour = line.split(";")
        print(f"{line:>8} → {fare(Ride(float(km), int(hour)))} грн")


main(["5;14", "5;23", "12.5;9"])
assert fare(Ride(5, 14)) == 90                  # ядро тестується без жодних фейків
```

```text
    5;14 → 90 грн
    5;23 → 135 грн
  12.5;9 → 180 грн
```

## З якої проблеми почати

### Патерни

| Питання | Розділ |
|---|---|
| Як перевірити правило без бази даних? | [Патерн Repository на Python: приклад із SQLite і тестами](repository.md) |
| Чому половина змін збереглася, а половина ні? | [Патерн Unit of Work на Python: commit, rollback, приклад](unit_of_work.md) |
| Чому сайт і бот поводяться по-різному? | [Service Layer на Python: сервісний шар із прикладом](service_layer.md) |
| Чому оплата впала через SMS? | [Domain Events і Outbox на Python: події без втрат](domain_events.md) |
| Чому сторінка зі списком робить сто запитів? | [CQRS на Python: що це, приклад і проблема N+1](cqrs_and_events.md) |

### База й класи

| Питання | Розділ |
|---|---|
| Клієнтка має в базі два телефони. Як зберігати кожен факт один раз? | [Проєктування бази даних: етапи, нормалізація, приклад](schema_design.md) |
| Перевірка є в одній функції, а в другій її забули. Хто відповідає за правило? | [Проєктування класів на Python: картка класу і приклад](class_design.md) |
| Чи мають класи повторювати таблиці? | [Active Record чи Data Mapper: Django ORM і SQLAlchemy](classes_and_tables.md) |
| Як перейменувати стовпець, не зупиняючи застосунок? | [Міграції бази даних без простою: приклад на Python](schema_evolution.md) |

### Технології

| Питання | Розділ |
|---|---|
| Одна база чи чотири: документна, графова, векторна? | [SQL чи NoSQL: яку базу даних обрати для застосунку](choose_database.md) |
| Де тримати історію для звітів і чи потрібне озеро даних? | [Parquet і DuckDB на Python: де тримати дані для звітів](analytics_data.md) |
| Які рішення фреймворк ухвалить за мене, а які лишить? | [Django, FastAPI чи Flask: що обрати і в чому різниця](choose_framework.md) |
| Коли шаблонів уже не досить і потрібен Vue чи React? | [HTMX, Vue чи React для Django: як обрати фронтенд](choose_frontend.md) |

### Хмарна архітектура

| Питання | Розділ |
|---|---|
| У мене працює, а на сервері ні. Що саме треба доставити? | [Docker для Python: Dockerfile, образ і контейнер](docker_image.md) |
| Звіт рахується хвилину. Це привід для мікросервісів? | [Моноліт із воркерами чи мікросервіси](monolith_workers.md) |
| Чому задача зникла або виконалася двічі? | [Celery і Redis: збої воркерів](worker_failures.md) |
| У звіті одне число, на дашборді інше. Де правда? | [Озеро даних (data lake): bronze, silver, gold на Python](data_layers.md) |
| Сервер, PaaS, функції чи Kubernetes? | [Де розмістити Python-застосунок: VPS, PaaS чи Kubernetes](where_to_run.md) |
| Хмара впала. Що ми можемо зробити самі? | [Retry, health check і резервні копії: якщо впала хмара](cloud_failures.md) |
| Скільки це коштуватиме і чому ми так вирішили? | [Скільки коштує хмара: розрахунок на Python і приклад ADR](cloud_cost.md) |

### Мовна модель і агенти

| Питання | Розділ |
|---|---|
| Як підключити мовну модель і не залежати від неї в тестах? | [LLM у застосунку на Python: порт, тести, перевірка відповіді](llm_port.md) |
| Чому бот сказав «зроблено», а нічого не зробив? | [Як створити AI-агента на Python без фреймворка](agent_loop.md) |
| Як не дати боту повернути гроші сторонньому чи двічі? | [Інструменти AI-агента на Python: права доступу і MCP-сервер](agent_tools.md) |
| Агент написав робочий код, але зламав шари. Як це зупинити? | [AGENTS.md і import-linter: архітектура для AI-агентів](agent_codebase.md) |

**Далі.** Почнімо з правил, які не знають ні про базу, ні про фреймворк: [сутність, об'єкт-значення й агрегат](ddd_building_blocks.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Чиста архітектура на Python: шари, порти, адаптери](../foundations/clean_architecture.md) · [DDD на Python: що це, сутність, об'єкт-значення, агрегат](ddd_building_blocks.md) · [Патерн Repository на Python: приклад із SQLite і тестами](repository.md) · [Патерн Unit of Work на Python: commit, rollback, приклад](unit_of_work.md) · [Service Layer на Python: сервісний шар із прикладом](service_layer.md)
- **Notes Chat App (Django):** [Частина VI. Архітектура застосунку](https://nikoriak.dev/notes_chat_app/06_application_architecture/)
- **News Hub (FastAPI):** [Патерн Repository](https://nikoriak.dev/news_hub/05_databases/repository_pattern/)
- **Додатково:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
