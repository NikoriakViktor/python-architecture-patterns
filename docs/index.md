---
title: "Архітектура і патерни на Python"
description: "Відкрита книга про архітектуру й патерни на Python: чиста архітектура, SOLID, 23 патерни GoF, вибір бази даних, фреймворку й фронтенду, AI-агенти."
---

# Архітектура і патерни на Python

**Коротко.** Книга пояснює 23 патерни проєктування й архітектуру застосунку на Python: коли патерн справді потрібен, а коли досить однієї функції. Кожен розділ починається з проблеми в коді, далі йдуть приклад, схема й коротша версія для Python. Книга безкоштовна й відкрита.

Анна вміє писати класи, але вони народжуються «як вийшло». Одного дня диспетчерська «Смачно + Таксі» просить четвертий спосіб рахувати доставку, і для цього доводиться відкрити функцію на 40 рядків `if/elif`, яку всі бояться чіпати. Максим каже: «Це не твоя помилка. Для таких задач уже є відомі форми коду, і в них є назви».

Ця книга про ці форми: як розкласти програму на шари, які патерни проєктування справді потрібні в Python і коли замість патерну вистачить однієї функції. А ще про рішення поза патернами: як спроєктувати базу й класи, яку базу, фреймворк і фронтенд обрати, як підключити мовну модель. Усі приклади живуть в одній системі: ресторани готують замовлення, кур'єри їх возять, диспетчерська все координує.

## Для кого

Для тих, хто вже пише класи на Python і має проєкт, який стає важко змінювати. Якщо класи, наслідування чи `@property` ще нові, почни з розділів про [класи](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/) і [наслідування](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) у книзі Python Fundamentals.

## З чого почати

- **Читаєш підряд:** [що таке патерн](foundations/what_is_a_pattern.md), далі [чиста архітектура](foundations/clean_architecture.md) і [SOLID](foundations/solid.md).
- **Є біль у коді:** таблиця [«Як обрати патерн»](choosing/how_to_choose.md) веде від проблеми до патерну.
- **Починаєш новий застосунок:** [від фактів до таблиць](architecture/schema_design.md), далі [вибір бази](architecture/choose_database.md) і [фреймворку](architecture/choose_framework.md).
- **Додаєш мовну модель чи агента:** [модель за портом](architecture/llm_port.md).
- **Хочеш побачити все на одному проєкті:** [рефакторинг крок за кроком](refactoring/smachno_taxi.md).
- **Перевіряєш себе:** [питання з відповідями](reference/self_check.md).

Кожен приклад коду можна скопіювати й запустити: вивід під ним отримано справжнім запуском.

## Зміст

### Частина I. Основа: шари, UML, принципи

- [Патерни проєктування: що це простими словами, 23 патерни GoF](foundations/what_is_a_pattern.md)
- [Чиста архітектура на Python: шари, порти, адаптери](foundations/clean_architecture.md)
- [UML діаграма класів і послідовності: зв'язки і приклади](foundations/uml.md)
- [Принципи ООП у Python: приклади, композиція і наслідування](foundations/oop_principles.md)
- [SOLID принципи на Python простими словами, з прикладами](foundations/solid.md)
- [Функція замість класу в Python: Callable, partial, замикання](foundations/functions_instead_of_classes.md)

### Частина II. Породжувальні патерни

- [Породжувальні патерни на Python і проста фабрика](creational/index.md)
- [Патерн Фабричний метод (Factory Method) на Python: приклад](creational/factory_method.md)
- [Патерн Абстрактна фабрика (Abstract Factory) на Python](creational/abstract_factory.md)
- [Патерн Будівельник (Builder) на Python: приклад і UML](creational/builder.md)
- [Патерн Прототип (Prototype) на Python: copy чи deepcopy](creational/prototype.md)
- [Патерн Одинак (Singleton) на Python: п'ять способів](creational/singleton.md)
- [Factory Method чи Abstract Factory: порівняння на Python](creational/comparison.md)

### Частина III. Структурні патерни

- [Структурні патерни на Python: сім патернів і коли який](structural/index.md)
- [Патерн Адаптер (Adapter) на Python: приклад і UML](structural/adapter.md)
- [Патерн Міст (Bridge) на Python: дві осі без зайвих класів](structural/bridge.md)
- [Патерн Компонувальник (Composite) на Python: дерево об'єктів](structural/composite.md)
- [Патерн Декоратор на Python: обгортки і різниця з @decorator](structural/decorator.md)
- [Патерн Фасад (Facade) на Python: приклад і UML](structural/facade.md)
- [Патерн Легковаговик (Flyweight) на Python: економія пам'яті](structural/flyweight.md)
- [Патерн Проксі (Proxy, Заступник) на Python: кеш і доступ](structural/proxy.md)
- [Adapter, Decorator, Proxy, Facade: у чому різниця](structural/comparison.md)

### Частина IV. Поведінкові патерни

- [Поведінкові патерни на Python: одинадцять і коли який](behavioral/index.md)
- [Патерн Ланцюжок обов'язків (Chain of Responsibility) на Python](behavioral/chain_of_responsibility.md)
- [Патерн Команда (Command) на Python: undo і журнал дій](behavioral/command.md)
- [Патерн Інтерпретатор (Interpreter) на Python: мова правил](behavioral/interpreter.md)
- [Патерн Ітератор (Iterator) на Python: генератор і yield](behavioral/iterator.md)
- [Патерн Посередник (Mediator) на Python: приклад і UML](behavioral/mediator.md)
- [Патерн Знімок (Memento) на Python: undo через копію стану](behavioral/memento.md)
- [Патерн Спостерігач (Observer) на Python: події і підписки](behavioral/observer.md)
- [Патерн Стан (State) на Python: скінченний автомат](behavioral/state.md)
- [Патерн Стратегія (Strategy) на Python: приклад замість if/elif](behavioral/strategy.md)
- [Патерн Шаблонний метод (Template Method) на Python: приклад](behavioral/template_method.md)
- [Патерн Відвідувач (Visitor) на Python і singledispatch](behavioral/visitor.md)
- [Strategy чи State, Observer чи Mediator: порівняння патернів](behavioral/comparison.md)

### Частина V. Архітектура застосунку

**Патерни**

- [Архітектурні патерни на Python: Repository, DDD, CQRS та інші](architecture/index.md)
- [DDD на Python: що це, сутність, об'єкт-значення, агрегат](architecture/ddd_building_blocks.md)
- [Патерн Repository на Python: приклад із SQLite і тестами](architecture/repository.md)
- [Патерн Unit of Work на Python: commit, rollback, приклад](architecture/unit_of_work.md)
- [Service Layer на Python: сервісний шар із прикладом](architecture/service_layer.md)
- [Domain Events і Outbox на Python: події без втрат](architecture/domain_events.md)
- [CQRS на Python: що це, приклад і проблема N+1](architecture/cqrs_and_events.md)
- [Приклад архітектури на Python: усі патерни в одній програмі](architecture/all_together.md)
- [Dependency Injection на Python: Composition Root, приклад](architecture/composition_root.md)

**Проєктування бази даних і класів**

- [Проєктування бази даних: етапи, нормалізація, приклад](architecture/schema_design.md)
- [Проєктування класів на Python: картка класу і приклад](architecture/class_design.md)
- [Active Record чи Data Mapper: Django ORM і SQLAlchemy](architecture/classes_and_tables.md)
- [Міграції бази даних без простою: приклад на Python](architecture/schema_evolution.md)

**Вибір технологій**

- [SQL чи NoSQL: яку базу даних обрати для застосунку](architecture/choose_database.md)
- [Parquet і DuckDB на Python: де тримати дані для звітів](architecture/analytics_data.md)
- [Django, FastAPI чи Flask: що обрати і в чому різниця](architecture/choose_framework.md)
- [HTMX, Vue чи React для Django: як обрати фронтенд](architecture/choose_frontend.md)

**Застосунок і AI-агенти**

- [LLM у застосунку на Python: порт, тести, перевірка відповіді](architecture/llm_port.md)
- [Як створити AI-агента на Python без фреймворка](architecture/agent_loop.md)
- [Інструменти AI-агента на Python: права доступу і MCP-сервер](architecture/agent_tools.md)
- [AGENTS.md і import-linter: архітектура для AI-агентів](architecture/agent_codebase.md)

**Кілька сервісів**

- [Патерни мікросервісів: Circuit Breaker, Saga, Retry, Outbox](architecture/distributed_and_ui.md)

### Частина VI. Рефакторинг до патернів

- [Рефакторинг коду на Python: приклад крок за кроком](refactoring/smachno_taxi.md)
- [Патерн Specification на Python: складні фільтри без повторів](refactoring/titanic.md)
- [Композиція замість наслідування на Python: приклад із Car](refactoring/cars.md)

### Частина VII. Як обирати

- [Який патерн проєктування обрати: таблиця від проблеми](choosing/how_to_choose.md)
- [Чистий код на Python: запахи коду й антипатерни](choosing/clean_code.md)
- [Патерни проєктування у стандартній бібліотеці Python](choosing/standard_library.md)

### Довідник

- [Патерни проєктування: питання з відповідями до співбесіди](reference/self_check.md)
- [Глосарій термінів: архітектура програм і патерни](reference/glossary.md)
- [Книги про патерни проєктування й архітектуру: джерела](reference/sources.md)

## Інші книги

- [Python Fundamentals](https://nikoriak.dev/python-fundamentals/): основи Python, класи й ООП, з яких виростає ця книга.
- [Notes Chat App](https://nikoriak.dev/notes_chat_app/): сервіси й селектори у справжньому Django-застосунку.
- [News Hub](https://nikoriak.dev/news_hub/): репозиторій, залежності й сесія бази на запит у FastAPI.
- [Усі книги](https://nikoriak.dev/books/)
