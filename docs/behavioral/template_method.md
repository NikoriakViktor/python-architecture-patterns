---
title: "Шаблонний метод (Template Method) на Python"
description: "Патерн Template Method на Python: спільний порядок кроків і різні деталі. Абстрактні класи та функція-каркас."
---

# Шаблонний метод (Template Method) на Python

| Картка | |
|---|---|
| **Намір** | Базовий клас задає **кістяк алгоритму**, а підкласи перевизначають окремі кроки, не змінюючи порядку |
| **Задача в «Смачно + Таксі»** | Щоденні звіти для ресторанів і для водіїв: однаково «завантажити → порахувати → оформити → надіслати», різняться лише дані й формат |
| **Учасники** | `AbstractClass` (шаблонний метод з порядком кроків; абстрактні кроки; необов'язкові «гачки» з поведінкою за замовчуванням); `ConcreteClass` (реалізує кроки) |
| **Коли брати** | кілька алгоритмів з однаковою послідовністю і різними деталями; фреймворки (Django `View.dispatch` → `get`/`post`, `unittest.TestCase` → `setUp`/`test_*`/`tearDown`) |
| **Коли не брати** | кроки різняться сильно — композиція стратегій гнучкіша |
| **Пітонічно** | функція-каркас, що приймає кроки-функції; контекстні менеджери (`with`) — шаблон «підготувати → дія → прибрати» |
| **Шар** | сценарії, фреймворки |

Принцип Голлівуду: **«не дзвоніть нам — ми вам подзвонимо»**. Не підклас викликає базовий клас, а базовий викликає кроки підкласу.

```mermaid
classDiagram
    direction LR
    class DailyReport {
        <<abstract>>
        +run() str
        +load()* list
        +summarize(rows)* str
        +header() str
    }
    class RestaurantReport {
        +load() list
        +summarize(rows) str
    }
    class DriverReport {
        +load() list
        +summarize(rows) str
        +header() str
    }
    DailyReport <|-- RestaurantReport
    DailyReport <|-- DriverReport
```

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    R["run()<br>незмінний порядок"] --> L["load()<br>підклас"]
    L --> S["summarize()<br>підклас"]
    S --> H["header()<br>гачок"]
    H --> OUT["звіт"]

    class R warning
    class L,S step
    class H decision
    class OUT success
```

```python
from abc import ABC, abstractmethod


class DailyReport(ABC):
    def run(self):                               # шаблонний метод — не перевизначають
        rows = self.load()
        return f"{self.header()}\n{self.summarize(rows)}"

    @abstractmethod
    def load(self): ...

    @abstractmethod
    def summarize(self, rows): ...

    def header(self):                            # гачок: є поведінка за замовчуванням
        return "=== Звіт за день ==="


class RestaurantReport(DailyReport):
    def load(self):
        return [("борщ", 14), ("вареники", 9)]

    def summarize(self, rows):
        return ", ".join(f"{dish}: {n}" for dish, n in rows)


class DriverReport(DailyReport):
    def load(self):
        return [("Тарас", 11), ("Марія", 15)]

    def summarize(self, rows):
        best = max(rows, key=lambda r: r[1])
        return f"найбільше поїздок: {best[0]} ({best[1]})"

    def header(self):
        return "=== Водії ==="


print(RestaurantReport().run())
print(DriverReport().run())
```

> 🤔 **Як думаєш:** у `RestaurantReport` немає методу `header`. Який заголовок отримає звіт?

```text
=== Звіт за день ===
борщ: 14, вареники: 9
=== Водії ===
найбільше поїздок: Марія (15)
```

<details markdown="1">
<summary>Перевір себе</summary>

«=== Звіт за день ===» з базового класу. `header` — гачок: його можна змінити, але не обов'язково.

</details>

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Ти забув написати <code>summarize</code>. Коли Python про це скаже?</summary>

Під час створення звіту: `TypeError`, бо абстрактний метод не реалізовано. До `run()` справа не дійде.

</details>

<details markdown="1">
<summary>Як вирішити, крок має бути абстрактним чи гачком?</summary>

Якщо розумного значення за замовчуванням немає, крок абстрактний. Якщо є, це гачок.

</details>

<details markdown="1">
<summary>Одному звіту потрібен інший порядок кроків. Що робити?</summary>

Не перевизначати `run`: тоді від шаблону нічого не лишиться. Склади такий звіт з окремих функцій.

</details>

<!-- links -->

## Далі за темою

- **У цій книзі:** [Стратегія (Strategy) на Python](strategy.md) · [Фабричний метод (Factory Method) на Python](../creational/factory_method.md)
- **Python Fundamentals:** [Патерн: шаблонний метод і поліморфізм — Delivery](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_template_method/) · [Контекстні менеджери: архітектура гарантованого життєвого циклу](https://nikoriak.dev/python-fundamentals/04_program/07_context_managers/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html) · [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/template-method)
