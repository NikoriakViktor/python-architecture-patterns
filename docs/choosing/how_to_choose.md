---
title: "Як обрати патерн проєктування"
description: "Як обрати патерн від проблеми в коді: таблиця «біль, патерн, пітонічна форма» і схема рішення."
---

# Як обрати патерн проєктування

Патерн обирають **від болю**, а не від назви. Спершу сформулюй проблему одним реченням — потім шукай її в лівій колонці.

| Біль у коді | Патерн | Пітонічна форма |
|---|---|---|
| `if/elif` обирає **формулу** чи алгоритм | Strategy | функція як аргумент |
| `if/elif` по **статусу** в кожному методі | State | таблиця переходів, `Enum` |
| `if/elif` обирає, **який клас створити** | Factory Method / проста фабрика | словник-реєстр |
| треба створювати **сумісні набори** об'єктів | Abstract Factory | словник фабрик |
| конструктор з 8+ параметрами, правила цілісності | Builder | `@dataclass` + `__post_init__` |
| потрібна копія складного об'єкта | Prototype | `copy.deepcopy`, `dataclasses.replace` |
| ресурс один на процес | Singleton | модуль, `@cache` |
| чужий інтерфейс не підходить | Adapter | функція-обгортка |
| класи множаться по двох осях | Bridge | композиція |
| дерево «частина — ціле» | Composite | рекурсія |
| додати поведінку, комбінуючи | Decorator | `@decorator` для функцій |
| складна підсистема, кілька клієнтів | Facade | функція сервісного шару |
| мільйони схожих об'єктів | Flyweight | `@cache`, `__slots__` |
| кеш, права, лінивість доступу | Proxy | `@cache`, `cached_property` |
| кілька незалежних перевірок по черзі | Chain of Responsibility | список функцій |
| undo, черга, журнал дій | Command | `partial`, замикання |
| маленька мова правил | Interpreter | дерево виразів, `ast` |
| перебір своєї колекції | Iterator | генератор |
| усі говорять з усіма | Mediator | сценарій, шина |
| відкат стану | Memento | `frozen` dataclass |
| одна подія — багато реакцій | Observer | список callbacks, Message Bus |
| однаковий порядок кроків, різні деталі | Template Method | функція-каркас, `with` |
| багато операцій над стабільною ієрархією | Visitor | `singledispatch`, `match` |
| бізнес-логіка змішана з SQL і HTTP | чиста архітектура | порти й адаптери |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q0{"є реальний біль<br>у коді?"}
    NO["не бери патерн<br>YAGNI"]
    Q1{"проблема<br>у створенні?"}
    Q2{"проблема у<br>складанні об'єктів?"}
    C["породжувальні<br>розділ 4"]
    S["структурні<br>розділ 5"]
    B["поведінкові<br>розділ 6"]
    F{"вистачить<br>функції?"}
    PY["пітонічна форма"]
    CL["класична форма"]
    Q0 -- ні --> NO
    Q0 -- так --> Q1
    Q1 -- так --> C
    Q1 -- ні --> Q2
    Q2 -- так --> S
    Q2 -- ні --> B
    C --> F
    S --> F
    B --> F
    F -- так --> PY
    F -- ні --> CL

    class Q0,Q1,Q2,F decision
    class NO error
    class C,S,B step
    class PY,CL success
```

<!-- links -->

## Далі за темою

- **У цій книзі:** [Порівняння породжувальних патернів](../creational/comparison.md) · [Adapter, Decorator, Proxy, Facade: у чому різниця](../structural/comparison.md) · [Порівняння поведінкових патернів](../behavioral/comparison.md) · [Чистий код: запахи, антипатерни й зайві патерни](clean_code.md)
- **Python Fundamentals:** [🏛️ Класи як архітектурні патерни — зміст](https://nikoriak.dev/python-fundamentals/05_oop/patterns/)
