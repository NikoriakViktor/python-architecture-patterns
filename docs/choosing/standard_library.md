---
title: "Патерни у стандартній бібліотеці Python"
description: "Де патерни проєктування вже є у стандартній бібліотеці Python: приклади, якими ти користуєшся щодня."
---

# Патерни у стандартній бібліотеці Python

Ти вже користуєшся патернами щодня:

| Де | Патерн |
|---|---|
| `sorted(key=...)`, `min/max(key=...)` | Strategy |
| `for`, `iter()`, `next()`, генератори | Iterator |
| `@functools.wraps`, `@property`, `@staticmethod` | Decorator |
| `functools.cache`, `lru_cache`, `cached_property` | Proxy (кешуючий), Flyweight |
| `functools.partial` | Command |
| `functools.singledispatch` | Visitor |
| `copy.copy`, `copy.deepcopy` | Prototype |
| імпорт модуля, `logging.getLogger("name")` | Singleton (один логер на ім'я) |
| `logging.Handler`-и в логера | Observer + Chain (передача батьківським логерам) |
| `with open(...)`, `contextlib.contextmanager` | Template Method («підготувати → дія → прибрати»), Unit of Work |
| `dict.fromkeys`, `datetime.fromtimestamp`, `int.from_bytes` | Factory Method (альтернативні конструктори) |
| `io.TextIOWrapper` над байтовим потоком | Decorator / Adapter |
| `unittest.TestCase` (`setUp` → `test_*` → `tearDown`) | Template Method |
| `ast.NodeVisitor` | Visitor, Interpreter |
| `collections.abc.Mapping` (реалізуй 3 методи — решту отримаєш) | Template Method |
| `threading.Lock` у `with` | Proxy для ресурсу |
| Django signals (`post_save`) | Observer |
| Django middleware, FastAPI middleware | Chain of Responsibility |
| Django class-based views (`dispatch` → `get`/`post`) | Template Method |
| FastAPI `Depends`, `dependency_overrides` | Dependency Injection, composition root |
| SQLAlchemy `Session` | Unit of Work + Identity Map |

<!-- links -->

## Далі за темою

- **У цій книзі:** [Як обрати патерн проєктування](how_to_choose.md) · [Функція замість класу: функціональні інтерфейси в Python](../foundations/functions_instead_of_classes.md)
- **Python Fundamentals:** [Модулі та стандартна бібліотека: кафе розкладає код на файли](https://nikoriak.dev/python-fundamentals/04_program/01_modules_stdlib/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [`collections.abc`](https://docs.python.org/3/library/collections.abc.html)
