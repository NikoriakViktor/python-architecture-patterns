---
title: "Factory Method чи Abstract Factory: порівняння на Python"
description: "Чим Factory Method відрізняється від Abstract Factory, Builder, Prototype і Singleton: один приклад на Python, що росте разом із вимогами."
---

# Factory Method чи Abstract Factory: порівняння на Python

**Коротко.** Фабричний метод створює один об'єкт, і вибір робить підклас. Абстрактна фабрика створює родину сумісних об'єктів, і її передають готовою. Будівельник складає один об'єкт частинами, прототип копіює, одинак не дає створити другий. Якщо треба лише «назва → клас», досить словника.

Анна прочитала п'ять розділів і питає: «Мені треба створити транспорт для доставки. Який патерн брати?» Максим відповідає питанням: «А що саме завтра зміниться?» Без неї будь-який вибір навмання.

## Один приклад, що росте: від функції до Abstract Factory

«Смачно» створює транспорт для доставки, і вимоги з'являються по одній.

**Вимога 1: створити транспорт за назвою.** Досить словника, це проста фабрика.

```python
class Bike:
    speed = 15


class Car:
    speed = 40


TRANSPORT = {"bike": Bike, "car": Car}


def create_transport(kind):
    return TRANSPORT[kind]()


print(create_transport("bike").speed)
```

```text
15
```

**Вимога 2: план доставки однаковий, а транспорт різний.** Алгоритм живе в базовому класі, створення перевизначає нащадок. Це Factory Method.

```python
class Delivery:
    def create_transport(self):
        raise NotImplementedError

    def plan(self, km):
        return round(km / self.create_transport().speed * 60)       # спільний алгоритм


class BikeDelivery(Delivery):
    def create_transport(self):
        return Bike()


class CarDelivery(Delivery):
    def create_transport(self):
        return Car()


print(BikeDelivery().plan(5), CarDelivery().plan(5))
```

```text
20 8
```

> 🤔 **Як думаєш:** тепер до кожного транспорту потрібна ще й сумка: на велосипед рюкзак, у машину короб. Що зламається, якщо створювати їх двома окремими функціями?

**Вимога 3: продукти мусять пасувати один одному.** Дві окремі функції дозволять узяти велосипед і короб. Одна фабрика на родину цього не дозволить: це Abstract Factory.

```python
class BikeKit:
    def transport(self):
        return Bike()

    def bag(self):
        return "рюкзак"


class CarKit:
    def transport(self):
        return Car()

    def bag(self):
        return "короб"


def equip(kit):                                 # клієнт отримує готову фабрику
    return type(kit.transport()).__name__, kit.bag()


print(equip(BikeKit()), equip(CarKit()))
```

```text
('Bike', 'рюкзак') ('Car', 'короб')
```

## Чим вони різняться

Тепер таблиця коротко повторює те, що щойно сталося в коді, і додає решту патернів:

| | Що створює | Хто вирішує, який клас | Коли повертає результат |
|---|---|---|---|
| **Проста фабрика** | один продукт | одна функція за параметром | одразу |
| **Factory Method** | один продукт | підклас творця | одразу, всередині алгоритму творця |
| **Abstract Factory** | родину сумісних продуктів | обрана фабрика | одразу, кожен продукт окремим методом |
| **Builder** | один складний продукт | клієнт покроково | **лише в кінці** — `build()` |
| **Prototype** | копію зразка | зразок сам себе копіює | одразу |
| **Singleton** | той самий єдиний об'єкт | сам клас | одразу, завжди той самий |

## Factory Method чи Abstract Factory?

Найчастіше плутають саме ці два. Різниця — у фокусі й механізмі:

| Критерій | Factory Method | Abstract Factory |
|---|---|---|
| **Що створює** | **один** продукт | **родину** сумісних продуктів |
| **Механізм** | **наслідування**: підклас творця перевизначає метод | **композиція**: об'єкт-фабрику передають клієнту |
| **Класифікація GoF** | патерн рівня **класів** | патерн рівня **об'єктів** |
| **Інтерфейс фабрики** | один метод створення | по методу на кожен вид продукту |
| **Де ще живе логіка** | творець містить бізнес-алгоритм (`plan()`), що використовує продукт | фабрика лише створює; логіка — у клієнті (`checkout()`) |
| **Легко додати** | новий продукт — новий підклас творця | нову **родину** — нову фабрику |
| **Важко додати** | — | новий **вид** продукту: змінюються інтерфейс і всі фабрики |

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph FM ["Factory Method — наслідування"]
        direction TB
        D["Delivery.plan()"] -- "self.create_transport()" --> BD["BikeDelivery<br>перевизначив метод"]
    end
    subgraph AF ["Abstract Factory — композиція"]
        direction TB
        CH["checkout(factory)"] -- "factory.create_payment()<br>factory.create_receipt()" --> MF["MonoFactory<br>переданий об'єкт"]
    end
    FM ~~~ AF

    class D,CH step
    class BD,MF success
```

Патерни не виключають один одного: методи абстрактної фабрики найчастіше **і є** фабричними методами в її підкласах (рідше — клонують прототипи).

Еволюція в реальних проєктах часто така: **проста фабрика → Factory Method** (коли з'являється спільний алгоритм) **→ Abstract Factory** (коли продуктів стає кілька й вони мусять пасувати один одному). Abstract Factory часто реалізують через фабричні методи, а самі фабрики — як одинаки.

## Коли в Python патерн не потрібен

Класи в Python самі є об'єктами, які можна передати як аргумент. Тому Factory Method часто стискається до параметра:

```python
def plan(km, transport):                        # передаємо сам клас
    return round(km / transport().speed * 60)


print(plan(5, Bike), plan(5, Car))
```

```text
20 8
```

| Патерн | Чим часто замінюють у Python | Коли патерн усе ж потрібен |
|---|---|---|
| Factory Method | клас або функція як параметр | базовий клас уже є і його розширюють інші |
| Abstract Factory | словник або модуль із функціями | родин кілька і змішувати їх не можна |
| Builder | `dataclass` з іменованими аргументами | об'єкт складають поступово, а цілим він стає лише наприкінці |
| Prototype | `copy.deepcopy`, `dataclasses.replace` | копіювання має власні правила |
| Singleton | модуль або один об'єкт, створений на старті | майже ніколи |

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чим Abstract Factory відрізняється від кількох фабричних функцій поруч?</summary>

Вона гарантує сумісність. Обравши фабрику, клієнт отримує всю родину й не може взяти велосипед із коробом.

</details>

<details markdown="1">
<summary>Продукт один, а спільного алгоритму немає. Який патерн узяти?</summary>

Проста фабрика: словник або функція. Factory Method окупається тоді, коли є спільний алгоритм, у який вставляють створення.

</details>

<details markdown="1">
<summary>Об'єкт складають п'ять хвилин, поки клієнт обирає. Чому тут не допоможе фабрика?</summary>

Фабрика віддає результат одразу. Поки частини збираються, потрібен хтось, хто їх тримає й перевіряє наприкінці, тобто будівельник.

</details>

**Зміни одну вимогу.** До велосипеда й авто додали дрон, якому сумка не потрібна. Яка з трьох версій прийме його без зайвого коду?

**Далі.** Об'єкти створено. Тепер з'єднаємо їх так, щоб вони пасували один одному: [структурні патерни](../structural/index.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Фабричний метод (Factory Method) на Python: приклад](factory_method.md) · [Патерн Будівельник (Builder) на Python: приклад і UML](builder.md) · [Який патерн проєктування обрати: таблиця від проблеми](../choosing/how_to_choose.md)
- **Python Fundamentals:** [🏛️ Класи як архітектурні патерни — зміст](https://nikoriak.dev/python-fundamentals/05_oop/patterns/)
