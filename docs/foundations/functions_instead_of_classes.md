---
title: "Функція замість класу в Python: Callable, partial, замикання"
description: "Коли клас з одним методом зайвий: функції як аргументи, Callable, partial і замикання замість класів у патернах проєктування на Python."
---

# Функція замість класу в Python: Callable, partial, замикання

Анна показує Соломії свою першу спробу описати три знижки «Смачно» «як у книжці про патерни»: інтерфейс і клас на кожну.

```python
from abc import ABC, abstractmethod


class Discount(ABC):
    @abstractmethod
    def apply(self, amount): ...


class NoDiscount(Discount):
    def apply(self, amount):
        return 0


class StudentDiscount(Discount):
    def apply(self, amount):
        return 30


def checkout(amount, discount):
    return amount - discount.apply(amount)


print(checkout(500, StudentDiscount()), checkout(500, NoDiscount()))
```

```text
470 500
```

> 🤔 **Як думаєш:** у `StudentDiscount` немає `__init__` і жодного поля. Що він знає такого, чого не знала б звичайна функція?

Анна закрила долонею все, крім рядка з формулою.

— Я хотіла передати знижку як річ. Якщо прибрати об’єкт, що ж я передам до каси?

> Що означає назва функції без дужок? Перевір на двох різних сумах.

— Можу передати саме правило й викликати пізніше. Число знижки було б відповіддю лише для однієї покупки.

**Коротко.** Якщо в класі лише один метод і немає стану, у Python його замінює звичайна функція: її можна передати аргументом і покласти в словник. Налаштування запам'ятає замикання або `functools.partial`. Клас потрібен, коли є стан або кілька пов'язаних дій.

<details markdown="1">
<summary>Перевір себе</summary>

Нічого. Тут працює лише один рядок, решта потрібна, щоб його донести до `checkout`. У Python функцію можна передати й без обгортки.

</details>

## Звідки взялися класи з одним методом

У Java **функціональний інтерфейс** — інтерфейс з одним абстрактним методом: `Runnable.run()`, `Comparator.compare()`, `Command.execute()`. Щоб передати поведінку, там пишуть клас, який його реалізує.

У Python функції — об'єкти першого класу: їх кладуть у змінні, передають, повертають і створюють на льоту. Тому «інтерфейс з одним методом» — це просто **щось, що можна викликати**. Описати такий контракт можна трьома способами:

> 🤔 **Як думаєш:** нижче в той самий `checkout` передають функцію, об'єкт і `lambda`. Чи доведеться міняти `checkout` під кожен випадок?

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

## Функція, яка пам'ятає

Знижка «10 відсотків» знає число 10, тому вище вона стала об'єктом. Чи завжди для пам'яті потрібен клас?

> 🤔 **Як думаєш:** `send` приймає лише текст. Звідки вона знатиме канал, коли `make_notifier` уже завершився?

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

## Які патерни стають функціями

Саме тому частина патернів у Python стискається до функцій:

| Патерн | Класична форма (Java, C++) | Функціональний еквівалент у Python | Розділ |
|---|---|---|---|
| **Strategy** | інтерфейс + клас на кожну стратегію | функція як аргумент: `Callable`, `key=` у `sorted` | [відкрити](../behavioral/strategy.md) |
| **Command** | інтерфейс `Command.execute()` | замикання, `functools.partial`, `lambda` | [відкрити](../behavioral/command.md) |
| **Decorator** | клас-обгортка з тим самим інтерфейсом | функція вищого порядку і синтаксис `@` | [відкрити](../structural/decorator.md) |
| **Observer** | інтерфейс `Observer.update()` | список функцій зворотного виклику (callbacks) | [відкрити](../behavioral/observer.md) |
| **Factory Method** | абстрактний `Creator` і підкласи | клас чи функція, передані як фабрика | [відкрити](../creational/factory_method.md) |
| **Template Method** | абстрактний клас з кроками | функція-каркас, що приймає кроки-функції | [відкрити](../behavioral/template_method.md) |
| **Dependency Injection** | контейнер залежностей | функція-залежність як параметр, `partial` під час старту | [відкрити](../architecture/composition_root.md) |

## Коли клас усе-таки потрібен

> 🤔 **Як думаєш:** оплата вміє списати гроші й повернути їх, і обидві дії мають знати номер транзакції. Дві функції чи один клас?

Класи потрібні, коли в «стратегії» є **стан** і **кілька пов'язаних методів** (наприклад, `pay()` і `refund()` одного провайдера) або коли важливо, щоб контракт перевірявся під час створення (ABC). Одна дія без стану — функція.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чим <code>Percent(10)</code> відрізняється від <code>partial(percent, 10)</code> для функції <code>checkout</code>?</summary>

Для `checkout` нічим: обидва можна викликати з сумою. Для людини різниця є: в об'єкта можна прочитати `percent`, додати методи й перевірити тип.

</details>

<details markdown="1">
<summary>Передали <code>student()</code> замість <code>student</code>. Що станеться?</summary>

Функцію викличуть одразу, без аргументу, і Python скаже `TypeError`. Передавати треба саму функцію, без дужок.

</details>

<details markdown="1">
<summary>Навіщо описувати контракт через <code>Callable</code>, якщо Python його не перевіряє?</summary>

Для читача, IDE і mypy: вони побачать невідповідну функцію до запуску. Під час роботи нічого не змінюється.

</details>

**Зміни одну вимогу.** Знижка має діяти лише до 18:00. Чи вистачить функції? А якщо треба ще й пояснити касирові, чому знижку відхилено?

**Далі.** Основи зібрано. Перша група патернів відповідає на питання, [хто й як створює об'єкти](../creational/index.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Стратегія (Strategy) на Python: приклад замість if/elif](../behavioral/strategy.md) · [Патерн Команда (Command) на Python: undo і журнал дій](../behavioral/command.md) · [Принципи ООП у Python: приклади, композиція і наслідування](oop_principles.md)
- **Python Fundamentals:** [Функції як об'єкти першого класу](https://nikoriak.dev/python-fundamentals/03_functions/04_function_objects/) · [Патерн 1: Callback (Зворотний виклик)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_callback/) · [Патерн 5: Pure Functions & Immutability (Чисті функції)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_05_pure_functions/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [функціональне програмування](https://docs.python.org/3/howto/functional.html)
