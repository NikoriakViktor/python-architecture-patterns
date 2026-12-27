---
title: "Патерн Відвідувач (Visitor) на Python і singledispatch"
description: "Патерн Відвідувач (Visitor) на Python: нові операції без зміни класів, подвійна диспетчеризація, singledispatch, match і UML."
---

# Патерн Відвідувач (Visitor) на Python і singledispatch

**Коротко.** Відвідувач виносить нову операцію з класів в окремий об'єкт, тому податок, етикетку чи звіт додають, не чіпаючи самих класів. У Python коротше працюють `functools.singledispatch` або `match`. Якщо часто з'являються нові види об'єктів, цей патерн незручний.

Страва й напій знають свою ціну. Бухгалтерія просить податок, і Анна дописує метод. Кухня просить час, аналітика калорії, ресторан етикетку. Класи меню ростуть щотижня.

```python
class PlainDish:
    def __init__(self, price):
        self.price = price

    def tax(self): return round(self.price * 0.2)
    def cook_minutes(self): return 15
    def calories(self): return 300


class PlainDrink:
    def __init__(self, price):
        self.price = price

    def tax(self): return round(self.price * 0.2)
    def cook_minutes(self): return 2


order = [PlainDish(120), PlainDrink(35)]
print("податок:", sum(item.tax() for item in order))
try:
    print("калорії:", sum(item.calories() for item in order))
except AttributeError as error:
    print("AttributeError:", error)
```

```text
податок: 31
AttributeError: 'PlainDrink' object has no attribute 'calories'
```

> 🤔 **Як думаєш:** видів позицій лише два, і вони не міняються. Міняються дії. Що буде, якщо зібрати в одному класі все про податок, а не все про страву?

Тоді податкові ставки лежатимуть поруч, і для калорій з'явиться новий клас, а страва лишиться просто стравою. Треба лише навчити страву сказати: «я страва, порахуй мене відповідно».

## Дія окремо, меню окремо

```python
from dataclasses import dataclass
from functools import singledispatch


@dataclass
class Dish:
    name: str
    price: int

    def accept(self, visitor):
        return visitor.visit_dish(self)


@dataclass
class Drink:
    name: str
    price: int
    alcohol: bool = False

    def accept(self, visitor):
        return visitor.visit_drink(self)


class TaxVisitor:                              # операція 1 — окремий клас
    def visit_dish(self, dish):
        return round(dish.price * 0.2)

    def visit_drink(self, drink):
        return round(drink.price * (0.5 if drink.alcohol else 0.2))


class CookTimeVisitor:                         # операція 2 — без змін у Dish/Drink
    def visit_dish(self, dish):
        return 15

    def visit_drink(self, drink):
        return 2


items = [Dish("борщ", 120), Drink("узвар", 35), Drink("пиво", 80, alcohol=True)]
print("податок:", sum(i.accept(TaxVisitor()) for i in items))
print("кухня, хв:", max(i.accept(CookTimeVisitor()) for i in items))


@singledispatch                                # пітонічно: операція-функція
def label(item):
    raise TypeError(type(item).__name__)


@label.register
def _(item: Dish):
    return f"🍲 {item.name}"


@label.register
def _(item: Drink):
    return f"{'🍺' if item.alcohol else '🥤'} {item.name}"


print([label(i) for i in items])
```

> 🤔 **Як думаєш:** борщ 120 грн, узвар 35, пиво 80. Податок 20 %, на алкоголь 50 %. Скільки вийде разом?

```text
податок: 71
кухня, хв: 15
['🍲 борщ', '🥤 узвар', '🍺 пиво']
```

<details markdown="1">
<summary>Перевір себе</summary>

71: 24 + 7 + 40. Ставку вибирає відвідувач, страви й напої про податок не знають.

</details>

Клас із однією дією для всіх видів зветься **відвідувачем**. У Python те саме робить `singledispatch`, і метод `accept` тоді не потрібен.

## Відвідувач: ролі й схема

| Картка | |
|---|---|
| **Намір** | Додавати нові **операції** над структурою об'єктів, не змінюючи класів цих об'єктів |
| **Задача в «Смачно + Таксі»** | Позиції замовлення бувають трьох видів: страва, напій, доставка. Бухгалтерії потрібен податок, кухні — час приготування, аналітиці — калорії. Кожна нова операція — новий метод у всіх трьох класах |
| **Учасники** | `Visitor` (метод на кожен вид елемента: `visit_dish`, `visit_drink`…); `ConcreteVisitor` (одна операція); `Element` (`accept(visitor)` → викликає «свій» метод відвідувача — **подвійна диспетчеризація**) |
| **Коли брати** | ієрархія елементів стабільна, а операцій над нею багато й вони додаються: компілятори (обхід AST), експорт у різні формати, звіти |
| **Коли не брати** | нові види елементів з'являються часто — кожен змусить змінити всіх відвідувачів (це обернена сторона Visitor) |
| **Пітонічно** | `functools.singledispatch` або `match`/`case` за типом — без `accept` у класах |
| **Шар** | сутності, адаптери (експорт) |

```mermaid
classDiagram
    direction LR
    class Visitor {
        <<interface>>
        +visit_dish(dish)
        +visit_drink(drink)
    }
    class Element {
        <<interface>>
        +accept(visitor)
    }
    Visitor <|.. TaxVisitor
    Visitor <|.. CookTimeVisitor
    Element <|.. Dish
    Element <|.. Drink
    Dish ..> Visitor : visitor.visit_dish(self)
    Drink ..> Visitor : visitor.visit_drink(self)
```

```mermaid
sequenceDiagram
    participant C as Клієнт
    participant D as Dish
    participant V as TaxVisitor
    C->>D: accept(tax)
    D->>V: visit_dish(self)
    V-->>D: 24
    D-->>C: 24
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Аналітиці потрібні калорії. Які класи зміняться?</summary>

Жоден з наявних. З'явиться `CaloriesVisitor` з двома методами.

</details>

<details markdown="1">
<summary>У меню з'явився новий вид позицій: набір. Що тепер?</summary>

Кожен відвідувач потребує `visit_set`. Тому патерн підходить там, де видів мало й вони сталі, а операцій багато.

</details>

<details markdown="1">
<summary>Що зробить <code>label</code> для типу, який не зареєстрували?</summary>

Викличе базову функцію, і вона кине `TypeError` з назвою типу. Помилка явна, а не мовчазна.

</details>

**Зміни одну вимогу.** Нові позиції в меню з'являються щомісяця, а дія лише одна, ціна. Чи досі потрібен відвідувач?

**Далі.** Одинадцять патернів, і багато з них схожі. Як їх розрізнити: [порівняння](comparison.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Компонувальник (Composite) на Python: дерево об'єктів](../structural/composite.md) · [Патерн Інтерпретатор (Interpreter) на Python: мова правил](interpreter.md)
- **Python Fundamentals:** [Наслідування, поліморфізм: таксі, кур'єр, самовивіз](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [інструкція match](https://docs.python.org/3/reference/compound_stmts.html#the-match-statement)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/visitor)
