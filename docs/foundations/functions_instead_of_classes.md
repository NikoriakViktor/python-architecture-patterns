---
title: "Функція замість класу: функціональні інтерфейси в Python"
description: "Коли клас з одним методом зайвий: функції, Callable, partial і замикання як патерни проєктування в Python."
---

# Функція замість класу: функціональні інтерфейси в Python

У Java **функціональний інтерфейс** — інтерфейс з одним абстрактним методом: `Runnable.run()`, `Comparator.compare()`, `Command.execute()`. Щоб передати поведінку, там пишуть клас, який його реалізує.

У Python функції — об'єкти першого класу: їх кладуть у змінні, передають, повертають і створюють на льоту. Тому «інтерфейс з одним методом» — це просто **щось, що можна викликати**. Описати такий контракт можна трьома способами:

```python
from typing import Callable, Protocol

PriceRule = Callable[[int], int]                # 1. Callable: «функція int → int»


class Discount(Protocol):                       # 2. Protocol з __call__
    def __call__(self, amount: int) -> int: ...


class Percent:                                  # 3. функтор: об'єкт з __call__
    def __init__(self, percent):
        self.percent = percent                  # має стан, як звичайний об'єкт

    def __call__(self, amount):
        return amount * self.percent // 100


def checkout(amount: int, discount: Discount) -> int:
    return amount - discount(amount)


def student(amount):                            # звичайна функція
    return 30


print(checkout(500, student))                   # функція
print(checkout(500, Percent(10)))               # об'єкт-функтор
print(checkout(500, lambda amount: 0))          # анонімна функція
print(callable(student), callable(Percent(10)), callable(500))
```

```text
470
450
500
True True False
```

`checkout` не цікавить, *що* їй передали — функцію, `lambda` чи об'єкт з `__call__`. Важливо лише, що його можна викликати з одним аргументом. Це той самий duck typing, а `Protocol` чи `Callable` лише записують контракт для mypy й IDE.

Два інструменти, що «вшивають» дані у функцію, — замикання і `functools.partial`:

```python
from functools import partial


def notify(channel, text):
    return f"[{channel}] {text}"


def make_notifier(channel):              # замикання: channel «запам'ятовується»
    def send(text):
        return notify(channel, text)
    return send


sms = make_notifier("sms")
telegram = partial(notify, "telegram")  # те саме одним рядком
print(sms("водій прибув"))
print(telegram("замовлення готове"))
```

```text
[sms] водій прибув
[telegram] замовлення готове
```

Саме тому частина патернів у Python стискається до функцій:

| Патерн | Класична форма (Java, C++) | Функціональний еквівалент у Python | Де в розділі |
|---|---|---|---|
| **Strategy** | інтерфейс + клас на кожну стратегію | функція як аргумент: `Callable`, `key=` у `sorted` | 6.9 |
| **Command** | інтерфейс `Command.execute()` | замикання, `functools.partial`, `lambda` | 6.2 |
| **Decorator** | клас-обгортка з тим самим інтерфейсом | функція вищого порядку і синтаксис `@` | 5.4 |
| **Observer** | інтерфейс `Observer.update()` | список функцій зворотного виклику (callbacks) | 6.7 |
| **Factory Method** | абстрактний `Creator` і підкласи | клас чи функція, передані як фабрика | 4.1 |
| **Template Method** | абстрактний клас з кроками | функція-каркас, що приймає кроки-функції | 6.10 |
| **Dependency Injection** | контейнер залежностей | функція-залежність як параметр, `partial` під час старту | 4.5, 7 |

Класи потрібні, коли в «стратегії» є **стан** і **кілька пов'язаних методів** (наприклад, `pay()` і `refund()` одного провайдера) або коли важливо, щоб контракт перевірявся під час створення (ABC). Одна дія без стану — функція.

<!-- links -->

## Далі за темою

- **У цій книзі:** [Стратегія (Strategy) на Python](../behavioral/strategy.md) · [Команда (Command) на Python: undo і журнал дій](../behavioral/command.md) · [Принципи ООП, на яких стоять патерни](oop_principles.md)
- **Python Fundamentals:** [Функції як об'єкти першого класу](https://nikoriak.dev/python-fundamentals/03_functions/04_function_objects/) · [Патерн 1: Callback (Зворотний виклик)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_callback/) · [Патерн 5: Pure Functions & Immutability (Чисті функції)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_05_pure_functions/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [функціональне програмування](https://docs.python.org/3/howto/functional.html)
