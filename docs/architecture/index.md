---
title: "Архітектурні патерни на Python"
description: "Архітектура застосунку на Python: порти й адаптери, Repository, Service Layer, проєктування бази й класів, вибір технологій, AI-агенти."
---

# Архітектурні патерни на Python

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
| Як перевірити правило без бази даних? | [Патерн Repository на Python: база даних за портом](repository.md) |
| Чому половина змін збереглася, а половина ні? | [Unit of Work на Python: усе або нічого](unit_of_work.md) |
| Чому сайт і бот поводяться по-різному? | [Service Layer на Python: один сценарій для всіх входів](service_layer.md) |
| Чому оплата впала через SMS? | [Події предметної області на Python: шина й outbox](domain_events.md) |
| Чому сторінка зі списком робить сто запитів? | [CQRS на Python: запис окремо від читання](cqrs_and_events.md) |

### База й класи

| Питання | Розділ |
|---|---|
| Клієнтка має в базі два телефони. Як зберігати кожен факт один раз? | [Проєктування бази даних на Python: від фактів до таблиць](schema_design.md) |
| Перевірка є в одній функції, а в другій її забули. Хто відповідає за правило? | [Проєктування класів на Python: від сценарію до правил](class_design.md) |
| Чи мають класи повторювати таблиці? | [Класи і таблиці на Python: Active Record чи Data Mapper](classes_and_tables.md) |
| Як перейменувати стовпець, не зупиняючи застосунок? | [Міграції бази даних на Python: зміна схеми без простою](schema_evolution.md) |

### Технології

| Питання | Розділ |
|---|---|
| Одна база чи чотири: документна, графова, векторна? | [Яку базу даних обрати: SQL, документи, граф, вектори](choose_database.md) |
| Де тримати історію для звітів і чи потрібне озеро даних? | [Дані для звітів: Parquet, DuckDB й озеро даних на Python](analytics_data.md) |
| Які рішення фреймворк ухвалить за мене, а які лишить? | [Django, FastAPI чи Flask: як обрати фреймворк](choose_framework.md) |
| Коли шаблонів уже не досить і потрібен Vue чи React? | [Шаблони Django, HTMX, Vue чи React: як обрати фронтенд](choose_frontend.md) |

### Хмарна архітектура

| Питання | Розділ |
|---|---|
| У мене працює, а на сервері ні. Що саме треба доставити? | [Docker для Python: один образ від ноутбука до сервера](docker_image.md) |
| Звіт рахується хвилину. Це привід для мікросервісів? | [Моноліт із воркерами чи мікросервіси](monolith_workers.md) |
| Чому задача зникла або виконалася двічі? | [Celery і Redis: збої воркерів](worker_failures.md) |
| У звіті одне число, на дашборді інше. Де правда? | [Озеро даних на Python: шари й джерело правди](data_layers.md) |
| Сервер, PaaS, функції чи Kubernetes? | [Де запускати Python-застосунок: VPS, PaaS, функції, Kubernetes](where_to_run.md) |
| Хмара впала. Що ми можемо зробити самі? | [Коли падає хмара: повтори, перевірки стану й резервні копії](cloud_failures.md) |
| Скільки це коштуватиме і чому ми так вирішили? | [Скільки коштує хмара і як записати рішення: розрахунок та ADR](cloud_cost.md) |

### Мовна модель і агенти

| Питання | Розділ |
|---|---|
| Як підключити мовну модель і не залежати від неї в тестах? | [LLM за портом на Python: модель як зовнішня залежність](llm_port.md) |
| Чому бот сказав «зроблено», а нічого не зробив? | [Цикл агента на Python: модель, інструменти й ліміти](agent_loop.md) |
| Як не дати боту повернути гроші сторонньому чи двічі? | [Інструменти агента на Python: вхід, права, ідемпотентність](agent_tools.md) |
| Агент написав робочий код, але зламав шари. Як це зупинити? | [Архітектура для AI-агентів на Python: правила в тестах](agent_codebase.md) |

**Далі.** Почнімо з правил, які не знають ні про базу, ні про фреймворк: [сутність, об'єкт-значення й агрегат](ddd_building_blocks.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Чиста архітектура на Python: шари, порти, адаптери](../foundations/clean_architecture.md) · [DDD на Python: сутність, об'єкт-значення, агрегат](ddd_building_blocks.md) · [Патерн Repository на Python: база даних за портом](repository.md) · [Unit of Work на Python: усе або нічого](unit_of_work.md) · [Service Layer на Python: один сценарій для всіх входів](service_layer.md)
- **Notes Chat App (Django):** [Частина VI. Архітектура застосунку](https://nikoriak.dev/notes_chat_app/06_application_architecture/)
- **News Hub (FastAPI):** [Патерн Repository](https://nikoriak.dev/news_hub/05_databases/repository_pattern/)
- **Додатково:** [Architecture Patterns with Python](https://www.cosmicpython.com/book/preface.html)
