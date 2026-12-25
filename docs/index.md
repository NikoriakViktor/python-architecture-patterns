---
title: "Архітектура і патерни на Python"
description: "Відкрита книга про архітектуру й патерни на Python: чиста архітектура, SOLID, 23 патерни GoF, вибір бази даних, фреймворку й фронтенду, AI-агенти."
---

# Архітектура і патерни на Python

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

- [Що таке патерн проєктування](foundations/what_is_a_pattern.md)
- [Чиста архітектура на Python: шари, порти, адаптери](foundations/clean_architecture.md)
- [UML для програміста: діаграми класів, послідовності, станів](foundations/uml.md)
- [Принципи ООП, на яких стоять патерни](foundations/oop_principles.md)
- [SOLID на Python: п'ять принципів із прикладами](foundations/solid.md)
- [Функція замість класу: функціональні інтерфейси в Python](foundations/functions_instead_of_classes.md)

### Частина II. Породжувальні патерни

- [Породжувальні патерни і проста фабрика](creational/index.md)
- [Фабричний метод (Factory Method) на Python](creational/factory_method.md)
- [Абстрактна фабрика (Abstract Factory) на Python](creational/abstract_factory.md)
- [Будівельник (Builder) на Python](creational/builder.md)
- [Прототип (Prototype) на Python: copy і deepcopy](creational/prototype.md)
- [Одинак (Singleton) на Python: п'ять способів](creational/singleton.md)
- [Порівняння породжувальних патернів](creational/comparison.md)

### Частина III. Структурні патерни

- [Структурні патерни на Python](structural/index.md)
- [Адаптер (Adapter) на Python](structural/adapter.md)
- [Міст (Bridge) на Python](structural/bridge.md)
- [Компонувальник (Composite) на Python](structural/composite.md)
- [Декоратор (Decorator) як патерн на Python](structural/decorator.md)
- [Фасад (Facade) на Python](structural/facade.md)
- [Легковаговик (Flyweight) на Python](structural/flyweight.md)
- [Заступник (Proxy) на Python](structural/proxy.md)
- [Adapter, Decorator, Proxy, Facade: у чому різниця](structural/comparison.md)

### Частина IV. Поведінкові патерни

- [Поведінкові патерни на Python](behavioral/index.md)
- [Ланцюжок обов'язків (Chain of Responsibility) на Python](behavioral/chain_of_responsibility.md)
- [Команда (Command) на Python: undo і журнал дій](behavioral/command.md)
- [Інтерпретатор (Interpreter) на Python](behavioral/interpreter.md)
- [Ітератор (Iterator) як патерн на Python](behavioral/iterator.md)
- [Посередник (Mediator) на Python](behavioral/mediator.md)
- [Знімок (Memento) на Python](behavioral/memento.md)
- [Спостерігач (Observer) на Python: події й підписки](behavioral/observer.md)
- [Стан (State) на Python: скінченний автомат](behavioral/state.md)
- [Стратегія (Strategy) на Python](behavioral/strategy.md)
- [Шаблонний метод (Template Method) на Python](behavioral/template_method.md)
- [Відвідувач (Visitor) на Python і singledispatch](behavioral/visitor.md)
- [Порівняння поведінкових патернів](behavioral/comparison.md)

### Частина V. Архітектура застосунку

**Патерни**

- [Архітектурні патерни на Python](architecture/index.md)
- [DDD на Python: сутність, об'єкт-значення, агрегат](architecture/ddd_building_blocks.md)
- [Патерн Repository на Python: база даних за портом](architecture/repository.md)
- [Unit of Work на Python: усе або нічого](architecture/unit_of_work.md)
- [Service Layer на Python: один сценарій для всіх входів](architecture/service_layer.md)
- [Події предметної області на Python: шина й outbox](architecture/domain_events.md)
- [CQRS на Python: запис окремо від читання](architecture/cqrs_and_events.md)
- [Архітектурні патерни разом: повний приклад на Python](architecture/all_together.md)
- [Composition Root і bootstrap.py на Python](architecture/composition_root.md)

**Проєктування бази даних і класів**

- [Проєктування бази даних на Python: від фактів до таблиць](architecture/schema_design.md)
- [Проєктування класів на Python: від сценарію до правил](architecture/class_design.md)
- [Класи і таблиці на Python: Active Record чи Data Mapper](architecture/classes_and_tables.md)
- [Міграції бази даних на Python: зміна схеми без простою](architecture/schema_evolution.md)

**Вибір технологій**

- [Яку базу даних обрати: SQL, документи, граф, вектори](architecture/choose_database.md)
- [Дані для звітів: Parquet, DuckDB й озеро даних на Python](architecture/analytics_data.md)
- [Django, FastAPI чи Flask: як обрати фреймворк](architecture/choose_framework.md)
- [Шаблони Django, HTMX, Vue чи React: як обрати фронтенд](architecture/choose_frontend.md)

**Застосунок і AI-агенти**

- [LLM за портом на Python: модель як зовнішня залежність](architecture/llm_port.md)
- [Цикл агента на Python: модель, інструменти й ліміти](architecture/agent_loop.md)
- [Інструменти агента на Python: вхід, права, ідемпотентність](architecture/agent_tools.md)
- [Архітектура для AI-агентів на Python: правила в тестах](architecture/agent_codebase.md)

**Кілька сервісів**

- [Патерни розподілених систем, API та інтерфейсу](architecture/distributed_and_ui.md)

### Частина VI. Рефакторинг до патернів

- [Рефакторинг до патернів: сервіс доставки крок за кроком](refactoring/smachno_taxi.md)
- [Рефакторинг до патернів: аналіз «Титаніка»](refactoring/titanic.md)
- [Рефакторинг до патернів: класи автомобілів](refactoring/cars.md)

### Частина VII. Як обирати

- [Як обрати патерн проєктування](choosing/how_to_choose.md)
- [Чистий код: запахи, антипатерни й зайві патерни](choosing/clean_code.md)
- [Патерни у стандартній бібліотеці Python](choosing/standard_library.md)

### Довідник

- [Питання про патерни проєктування з відповідями](reference/self_check.md)
- [Глосарій: архітектура і патерни](reference/glossary.md)
- [Джерела про патерни й архітектуру](reference/sources.md)

## Інші книги

- [Python Fundamentals](https://nikoriak.dev/python-fundamentals/): основи Python, класи й ООП, з яких виростає ця книга.
- [Notes Chat App](https://nikoriak.dev/notes_chat_app/): сервіси й селектори у справжньому Django-застосунку.
- [News Hub](https://nikoriak.dev/news_hub/): репозиторій, залежності й сесія бази на запит у FastAPI.
- [Усі книги](https://nikoriak.dev/books/)
