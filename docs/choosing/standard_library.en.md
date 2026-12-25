---
title: "Design patterns in the Python standard library"
description: "Where design patterns already live in the Python standard library: examples you use every day."
---

# Design patterns in the Python standard library

You already use patterns every day:

| Where | Pattern |
|---|---|
| `sorted(key=...)`, `min/max(key=...)` | Strategy |
| `for`, `iter()`, `next()`, generators | Iterator |
| `@functools.wraps`, `@property`, `@staticmethod` | Decorator |
| `functools.cache`, `lru_cache`, `cached_property` | Proxy (caching), Flyweight |
| `functools.partial` | Command |
| `functools.singledispatch` | Visitor |
| `copy.copy`, `copy.deepcopy` | Prototype |
| importing a module, `logging.getLogger("name")` | Singleton (one logger per name) |
| the `logging.Handler` objects of a logger | Observer + Chain (records are passed to the parent loggers) |
| `with open(...)`, `contextlib.contextmanager` | Template Method ("prepare → act → clean up"), Unit of Work |
| `dict.fromkeys`, `datetime.fromtimestamp`, `int.from_bytes` | Factory Method (alternative constructors) |
| `io.TextIOWrapper` over a byte stream | Decorator / Adapter |
| `unittest.TestCase` (`setUp` → `test_*` → `tearDown`) | Template Method |
| `ast.NodeVisitor` | Visitor, Interpreter |
| `collections.abc.Mapping` (implement 3 methods and get the rest) | Template Method |
| `threading.Lock` in `with` | Proxy for a resource |
| Django signals (`post_save`) | Observer |
| Django middleware, FastAPI middleware | Chain of Responsibility |
| Django class-based views (`dispatch` → `get`/`post`) | Template Method |
| FastAPI `Depends`, `dependency_overrides` | Dependency Injection, composition root |
| SQLAlchemy `Session` | Unit of Work + Identity Map |

<!-- links -->

## Related pages and links

- **In this book:** [How to choose a design pattern](how_to_choose.md) · [Functions instead of classes in Python patterns](../foundations/functions_instead_of_classes.md)
- **Python Fundamentals:** [Modules and the Python standard library](https://nikoriak.dev/python-fundamentals/en/04_program/01_modules_stdlib/)
- **Python documentation:** [`functools`](https://docs.python.org/3/library/functools.html) · [`collections.abc`](https://docs.python.org/3/library/collections.abc.html)
