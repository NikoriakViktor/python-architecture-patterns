---
title: "Патерн Будівельник (Builder) на Python: приклад і UML"
description: "Патерн Будівельник (Builder) на Python: складний об'єкт крок за кроком, перевірка цілісності, UML і випадки, коли досить dataclass."
---

# Патерн Будівельник (Builder) на Python: приклад і UML

## П’ятниця. Котрий аркуш у Тараса? { #route }

Зранку Анна знайшла під клавіатурою дві скріпки. На одній досі висів клаптик паперу з [учорашнім «7/12»](abstract_factory.md#b7).

— Позичиш? — спитала Соломія. — Хочу, щоб він нарешті перестав забирати в мене зі столу все підряд.

— Тарас?

— Протяг. А Тарас он сидить.

Тарас сидів біля вікна з олівцем за вухом. Марта Петрівна попросила їх перед виїздом перевірити на папері, як укладати маршрут, коли пункти видачі телефонують по черзі. Для вправи взяли шість наборів і два пункти, А і Б.

— Чотири в А, — сказала вона. — У Б поки не беруть слухавки.

Анна записала перший рядок. Агент запропонував одразу перевіряти, чи розподілено всі шість. Анна погодилась. У вікні засвітилося «Бракує двох». Зберегти рядок не вдалося.

— То я можу передзвонити в А й попросити, щоб вони повторили, скільки їм треба, коли нарешті додзвонимося в Б, — запропонувала Соломія.

— Дуже смішно.

Анна зняла перевірку. Тепер рядок зберігся. Тарас витягнув з-під її руки аркуш і склав удвоє.

— Ти куди?

— В А. А далі, я так розумію, додому.

— Почекай, у тебе ще два набори в машині!

— То покажи, де в мене це написано.

Анна забрала аркуш. Повернула перевірку. Знову не могла записати чотири.

— Соломіє, я тобі зараз скажу дурницю. Мені треба, щоб оцей рядок можна було зберегти і щоб його в такому вигляді в жодному разі не можна було зберегти. І я вже хвилин п’ять переставляю одну й ту саму перевірку.

> Анна й Тарас кажуть «зберегти маршрут». Що кожен з них хоче мати в руках після цього? Яку помилку можна помітити вже під час першого дзвінка?

Соломія вийняла з теки складений учетверо аркуш із дрібними записами на берегах.

— Пам’ятаєш мій захист? Ти тоді попросила показати, як я дійшла до висновку.

— А ти принесла оце. Там ще на звороті було пів таблиці.

— Що з того я показала на екрані?

Анна розгорнула аркуш. Угорі було три варіанти одного заголовка.

— Один. А решту ти собі лишила.

Вона провела риску посеред чистої сторінки. Ліворуч написала «Соломії до наступного дзвінка». Праворуч — «Тарасові в дорогу».

— У тебе може бути чотири з шести. У нього — тільки шість із шести. А от мінус чотири я б тобі й ліворуч записати не дала.

— У Б відповіли, — нагадала про себе Марта Петрівна. — Беруть два.

Анна дописала двійку ліворуч, переписала обидва рядки праворуч і відірвала праву половину для Тараса.

— Зміна, — сказала Марта Петрівна. — Обидва пункти просять по три.

Анна виправила четвірку на трійку. Підвела голову.

— Тарасе, а в тебе що тепер?

Він розгорнув свою половину.

— Чотири й два. Я вже й олівець сховав.

— Добре, — сказала Анна. — Тепер я хоча б знаю, що саме тобі дала. Можу зробити другий аркуш і попросити тебе замінити перший.

### Коли з’явився маршрут?

Анна відклала скріпки.

— Учора ми з’ясовували, які дві речі пасують одна одній. А тут я від ранку складаю один маршрут. Мені потрібне місце, де можна помилятися, виправляти й чекати дзвінка. І окрема дія, якою я з усього цього зроблю готовий аркуш.

Це **Будівельник (Builder)**. Він накопичує частини майбутнього об’єкта. У цій вправі `assign` перевіряє один запис, а `build` перевіряє весь розподіл і створює незалежний маршрут. Повторний запис для того самого пункту замінює кількість. У коді пункти позначені латинськими `A` та `B`.

**Спочатку передбач.** Після невдалої спроби де залишаться перші чотири набори? Коли змінимо розподіл на три й три, що покаже `first.stops`?

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Route:
    stops: tuple[tuple[str, int], ...]


class RouteBuilder:
    def __init__(self, total):
        if type(total) is not int or total <= 0:
            raise ValueError("invalid total")
        self._total = total
        self._stops = {}

    def assign(self, point, count):
        point = point.strip()
        if not point or type(count) is not int or count <= 0:
            raise ValueError("invalid stop")
        self._stops[point] = count
        return self

    def build(self):
        if sum(self._stops.values()) != self._total:
            raise ValueError("check total")
        return Route(tuple(self._stops.items()))


draft = RouteBuilder(6).assign("A", 4)
try:
    draft.build()
except ValueError as error:
    print(error)

first = draft.assign("B", 2).build()
draft.assign("A", 3).assign("B", 3)
second = draft.build()
print(first.stops)
print(second.stops)
assert first.stops == (("A", 4), ("B", 2))
assert second.stops == (("A", 3), ("B", 3))
```

```text
check total
(('A', 4), ('B', 2))
(('A', 3), ('B', 3))
```

**Спробуй зламати рішення.** Після першого успішного `build()` зміни тільки B на три й знову виклич `build()`. Що станеться з першим маршрутом? Тепер зміни A на три. Чи довелось починати з порожнього аркуша?

<details markdown="1">
<summary>Звір відповідь</summary>

Чотири плюс три дають сім. Помилка зупинить створення нового маршруту. Якщо перехопити її, чернетку можна виправити. Перший маршрут зберіг власний кортеж пар із рядків і чисел. Він не посилається на змінний словник чернетки. У прикладі чернетка живе лише в пам’яті. Запис на диск і підтвердження заміни аркуша водієм потребують окремих дій.

</details>

### Де ще потрібна чернетка?

- **Карта для звіту.** Спочатку обираєш територію, потім додаєш шари. Один шар не має дати спостереження. За умовою звіту дата обов’язкова для кожного шару перед експортом. Чи дозволиш зберегти роботу до уточнення дати? Що станеться з уже виданим PDF після виправлення?
- **Фотокнига.** Після третьої сторінки фотограф просить пробний перегляд. Друкарня приймає лише парну кількість сторінок. Чи має правило друкарні забороняти третю сторінку в редакторі?
- **Квиток у кіно.** Фільм, сеанс і місце вже відомі. Що дасть окремий будівельник, якщо всі дані можна одразу передати в конструктор?

Анна глянула на останній приклад. На телефоні саме з’явилося повідомлення від Максима.

*Я цього разу вибрав короткометражки. Якщо після першої захочемо піти, то хоч знатимемо, чим закінчилось.*

*А якщо захочемо лишитися?*

*Тоді там іще чотири.*

Анна всміхнулася й написала, що піде.

## Зі старого зошита Анни. Куди їде кур’єр?

У вправі зі «Смачно» Анна додавала до замовлення страви, адресу, промокод і коментар. Подивися, яку помилку виправлять іменовані аргументи, а яка залишиться. Перші два блоки запускай разом.

```python
class SimpleOrder:
    def __init__(self, restaurant, items, address=None, promo=None, comment=None):
        self.restaurant, self.items = restaurant, items
        self.address, self.promo, self.comment = address, promo, comment


order = SimpleOrder("Піца Поділ", [("Маргарита", 210)], "SMACHNO50", "Хорива, 5")
print("кур'єр їде за адресою:", order.address)
```

```text
кур'єр їде за адресою: SMACHNO50
```

Два рядки переплутано місцями, і кур'єр шукає вулицю SMACHNO50. Перша думка: називати аргументи. Це справді лікує плутанину:

```python
order = SimpleOrder("Піца Поділ", items=[], promo="SMACHNO50")
print("страв:", len(order.items), "| адреса:", order.address)
```

```text
страв: 0 | адреса: None
```

> 🤔 **Як думаєш:** імена аргументів тепер правильні, а замовлення без страв і без адреси все одно існує. Клієнт справді обирає страви поступово. Коли саме можна перевірити, що замовлення повне?

Окрему ціну можна перевірити вже під час додавання страви. А от повноту замовлення перевіримо під час оформлення. Нижче показано перевірку обов’язкових полів.

## Чернетка окремо, замовлення окремо

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    restaurant: str
    items: tuple
    address: str
    discount: int = 0

    def total(self):
        return sum(price for _, price in self.items) - self.discount


class OrderBuilder:
    PROMOS = {"SMACHNO50": 50}

    def __init__(self):
        self._restaurant = None
        self._items = []
        self._address = None
        self._promo = None

    def from_restaurant(self, name):
        self._restaurant = name
        return self                       # повертаємо self → ланцюжок викликів

    def add(self, dish, price):
        self._items.append((dish, price))
        return self

    def deliver_to(self, address):
        self._address = address
        return self

    def with_promo(self, code):
        self._promo = code
        return self

    def build(self):
        missing = [name for name, value in [("ресторан", self._restaurant),
                   ("страви", self._items), ("адреса", self._address)] if not value]
        if missing:
            raise ValueError("бракує: " + ", ".join(missing))
        discount = self.PROMOS.get(self._promo, 0)
        return Order(self._restaurant, tuple(self._items), self._address, discount)


order = (OrderBuilder()
         .from_restaurant("Піца Поділ")
         .add("Маргарита", 210)
         .add("Лимонад", 60)
         .deliver_to("Хорива, 5")
         .with_promo("SMACHNO50")
         .build())
print(order.restaurant, order.total())

def repeat_yesterday(builder):            # Director: готовий рецепт кроків
    return (builder.from_restaurant("Борщ і Ко")
            .add("Борщ", 120).add("Узвар", 35)
            .deliver_to("Січових Стрільців, 12")
            .build())


print(repeat_yesterday(OrderBuilder()).total())

try:
    OrderBuilder().add("Борщ", 120).build()
except ValueError as error:
    print("ValueError:", error)
```

> 🤔 **Як думаєш:** останній виклик додає лише борщ і одразу просить `build()`. Що надрукує програма?

```text
Піца Поділ 220
155
ValueError: бракує: ресторан, адреса
```

<details markdown="1">
<summary>Перевір себе</summary>

`ValueError` з переліком того, чого бракує: ресторану й адреси. Неповного замовлення програма не створила.

</details>

Цей `build()` не поверне замовлення без обов’язкових полів. Прямий виклик `Order(...)` обходить перевірку. Якщо правило обов’язкове для всіх шляхів створення, перевір його і в самому `Order`. `repeat_yesterday` — роль **Director**: він знає *порядок* кроків, але не знає, як будівельник їх виконує. Метод `build()` тут — це `get_result()` з канонічної схеми.

Об'єкт, що збирає інший об'єкт крок за кроком і віддає його лише готовим, зветься **будівельником**.

## Коли досить dataclass

Якщо всі частини відомі одразу, чернетка не потрібна. Перевірку можна поставити в `__post_init__`, а поля назвати під час виклику:

```python
from dataclasses import dataclass


# лише іменовані аргументи
@dataclass(frozen=True, kw_only=True)
class QuickOrder:
    restaurant: str
    items: tuple
    address: str

    def __post_init__(self):
        if not self.items:
            raise ValueError("бракує: страви")


try:
    QuickOrder(restaurant="Піца Поділ", items=(), address="Хорива, 5")
except ValueError as error:
    print("ValueError:", error)
```

```text
ValueError: бракує: страви
```

## Будівельник: ролі й схема

| Картка | |
|---|---|
| **Намір** | Будувати складний об'єкт **покроково** і отримати його лише в кінці, коли він цілісний |
| **Задача в «Смачно + Таксі»** | Замовлення: ресторан, страви (від однієї до багатьох), адреса, необов'язкові промокод, коментар, «без контакту». Конструктор з 9 параметрами нечитабельний, а замовлення без адреси не має з'явитися взагалі |
| **Учасники** | `Builder` (методи-кроки, що повертають `self`, і `build()`); `Product` (готове незмінне замовлення); `Director` (необов'язково: готовий рецепт кроків, наприклад «повторити вчорашнє») |
| **Коли брати** | багато необов'язкових частин; правила цілісності, які можна перевірити лише в кінці; кілька представлень з одного процесу (замовлення → JSON, → чек) |
| **Коли не брати** | усі дані відомі одразу й правила прості: `@dataclass` з аргументами за замовчуванням і keyword-аргументами вже читабельний |
| **Пітонічно** | `@dataclass(frozen=True)` + `__post_init__` для перевірок; Builder — коли кроки справді покрокові |

**Канонічна структура GoF** — ролі, як їх називають у книгах:

```mermaid
classDiagram
    direction LR
    class Director {
        -Builder builder
        +construct()
    }
    class Builder {
        <<interface>>
        +reset()
        +build_part_a()
        +build_part_b()
    }
    class ConcreteBuilder {
        +build_part_a()
        +build_part_b()
        +get_result() Product
    }
    Director o-- Builder : керує кроками
    Builder <|.. ConcreteBuilder
    ConcreteBuilder ..> Product : конструює
    Client ..> Director
    Client ..> ConcreteBuilder : get_result()
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    direction LR
    class OrderBuilder {
        -str _restaurant
        -list _items
        -str _address
        -str _promo
        +from_restaurant(name) OrderBuilder
        +add(dish, price) OrderBuilder
        +deliver_to(address) OrderBuilder
        +with_promo(code) OrderBuilder
        +build() Order
    }
    class Order {
        <<dataclass frozen>>
        +str restaurant
        +tuple items
        +str address
        +int discount
        +total() int
    }
    OrderBuilder ..> Order : build()
```

```mermaid
sequenceDiagram
    participant C as Клієнт
    participant B as OrderBuilder
    participant O as Order
    C->>B: from_restaurant("Піца Поділ")
    B-->>C: self
    C->>B: add("Маргарита", 210)
    B-->>C: self
    C->>B: deliver_to("Хорива, 5")
    B-->>C: self
    C->>B: build()
    activate B
    B->>B: перевірити цілісність
    B->>O: Order(...)
    O-->>B: замовлення
    B-->>C: готове замовлення
    deactivate B
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Навіщо кожен крок повертає <code>self</code>?</summary>

Щоб наступний крок можна було викликати одразу: `.add(...).add(...).build()`. Без `return self` другий виклик ішов би вже до `None`.

</details>

<details markdown="1">
<summary>Чому <code>build()</code> робить з <code>_items</code> кортеж?</summary>

Інакше готове замовлення ділило б список із будівельником, і наступний `add` змінив би вже оформлене замовлення.

</details>

<details markdown="1">
<summary>Клієнт помилився в промокоді. Що зробить цей код?</summary>

Мовчки порахує без знижки: `PROMOS.get(self._promo, 0)` поверне 0. Для клієнта краще сказати про помилку в `build()`.

</details>

**Зміни одну вимогу.** Мінімальна сума замовлення тепер 150 грн. У який метод поставити перевірку, щоб клієнт не бачив помилки після першої ж страви?

**Далі.** Олена щовівторка замовляє те саме. Навіщо збирати замовлення знову, якщо минулотижневе вже є: [прототип](prototype.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Абстрактна фабрика (Abstract Factory) на Python](abstract_factory.md) · [Патерн Прототип (Prototype) на Python: copy чи deepcopy](prototype.md) · [Factory Method чи Abstract Factory: порівняння на Python](comparison.md)
- **Python Fundamentals:** [@property, декоратори класів, dunder](https://nikoriak.dev/python-fundamentals/05_oop/07_property_dunder/)
- **Документація Python:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/builder)
