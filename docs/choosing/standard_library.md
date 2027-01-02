---
title: "Патерни проєктування у стандартній бібліотеці Python"
description: "Де патерни проєктування вже є у стандартній бібліотеці Python: sorted, lru_cache, singledispatch, logging, partial. Таблиця й приклади."
---

# Патерни проєктування у стандартній бібліотеці Python

Анна вирішила написати клас для сортування за ціною. Соломія передала ключ у sorted й отримала той самий список. — А де в тебе живе весь мій клас?

> Заміни ціну на відстань. Який єдиний фрагмент довелося замінити?

— Функцію ключа. Виходить, я вже вміла підставляти спосіб обчислення. Перевірю, що з цього вже є в min і max.

**Коротко.** Багато патернів у Python уже готові: `sorted(key=...)` – це Strategy, цикл `for` – Iterator, `lru_cache` – Proxy, `singledispatch` – Visitor, `partial` – Command. Перш ніж писати свій клас, перевір, чи немає потрібного у стандартній бібліотеці.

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
| Django signals (`post_save`) | Observer |
| Django middleware, FastAPI middleware | Chain of Responsibility |
| Django class-based views (`dispatch` → `get`/`post`) | Template Method |
| FastAPI `Depends`, `dependency_overrides` | Dependency Injection, composition root |
| SQLAlchemy `Session` | Unit of Work + Identity Map |

## Перевір сам: чотири патерни в чотирьох рядках

```python
import copy
import functools
import logging

menu = [("latte", 75), ("tea", 40), ("croissant", 80)]
print("Strategy: ", sorted(menu, key=lambda dish: dish[1])[0])          # алгоритм порівняння передано ззовні
print("Singleton:", logging.getLogger("cafe") is logging.getLogger("cafe"))
print("Prototype:", copy.copy(menu) == menu, copy.copy(menu) is menu)
print("Command:  ", functools.partial(print, "latte", 75).args)         # виклик збережено, але ще не виконано
```

```text
Strategy:  ('tea', 40)
Singleton: True
Prototype: True False
Command:   ('latte', 75)
```

## `lru_cache` — це Proxy

> 🤔 **Як думаєш:** функцію викликано тричі, двічі з тим самим аргументом. Скільки разів виконається її тіло?

```python
calls = []


@functools.lru_cache
def distance(address):
    calls.append(address)                       # тут міг бути запит до карт
    return len(address)


for address in ("Main 1", "Main 1", "Park 22"):
    distance(address)
print(calls, distance.cache_info().hits)
```

```text
['Main 1', 'Park 22'] 1
```

Двічі. Записано це через `@`, але за змістом це заступник: він вирішує, чи пускати виклик до справжньої функції. Чим Proxy відрізняється від Decorator, пояснює [порівняння обгорток](../structural/comparison.md).

## `singledispatch` — це Visitor без класів

```python
class Dish:
    price = 75


class Discount:
    percent = 10


@functools.singledispatch
def describe(item):
    raise TypeError(type(item).__name__)


@describe.register
def _(item: Dish):
    return f"+{item.price}"


@describe.register
def _(item: Discount):
    return f"-{item.percent}%"


print([describe(item) for item in (Dish(), Discount())])
```

```text
['+75', '-10%']
```

Нову операцію додано, а класи `Dish` і `Discount` про неї не знають. Саме цього добивається [Visitor](../behavioral/visitor.md).

## Що з цього випливає

Перш ніж писати клас `SomethingStrategy` чи `SomethingFactory`, перевір, чи немає готового в мові. Власний клас потрібен тоді, коли в патерна з'являється стан, кілька методів або назва, важлива для предметної області.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому `sorted(key=...)` — це Strategy, хоча класу стратегії немає?</summary>

Патерн описує ролі, а не класи. Алгоритм сортування сталий, а змінну частину передають ззовні. У Python цю роль грає функція.

</details>

<details markdown="1">
<summary>Чому кеш не допоможе функції, яка читає поточний статус замовлення?</summary>

`lru_cache` поверне старий результат, бо аргумент той самий. Заступник доречний, коли відповідь залежить лише від аргументів.

</details>

**Інша ситуація.** У заявок є час і терміновість. Покажи найдавнішу та найтерміновішу через два ключі до однієї функції. Як розв’яжеш нічию?

**Далі у «Хлібному кошику».** [Кому ми обіцяли передзвонити?](../project/intake.md) Анна із Соломією перевірять обидва правила на одній зміні.

<!-- links -->

## Далі за темою

- **У цій книзі:** [Який патерн проєктування обрати: таблиця від проблеми](how_to_choose.md) · [Функція замість класу в Python: Callable, partial, замикання](../foundations/functions_instead_of_classes.md)
- **Python Fundamentals:** [Модулі та стандартна бібліотека: кафе розкладає код на файли](https://nikoriak.dev/python-fundamentals/04_program/01_modules_stdlib/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [`collections.abc`](https://docs.python.org/3/library/collections.abc.html)
