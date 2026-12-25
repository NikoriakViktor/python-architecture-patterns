---
title: "Принципи ООП, на яких стоять патерни"
description: "Чотири стовпи ООП, інкапсуляція змін, програмування на рівні інтерфейсу і композиція замість наслідування з прикладами на Python."
---

# Принципи ООП, на яких стоять патерни

Патерни — не набір окремих фокусів. Майже кожен із них — застосування кількох принципів. Знаючи принципи, патерн можна «вивести» самому.

## Чотири стовпи ООП

Усі патерни побудовані з чотирьох базових ідей ООП (розділи про класи, наслідування, інкапсуляцію, `@property`). Кожну — одним прикладом зі «Смачно + Таксі».

| Стовп | Суть | У «Смачно + Таксі» | Розділ |
|---|---|---|---|
| **Абстракція** | модель тримає лише те, що важливо *в цьому контексті* | для диспетчерської авто — це місткість і район; для СТО те саме авто — пробіг і дата ТО | [Класи](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/) |
| **Інкапсуляція** | об'єкт сам контролює свій стан і **ніколи не стає невалідним**; ззовні — лише публічний інтерфейс | `Money` не може бути від'ємним; змінити суму можна тільки методами | [Інкапсуляція](https://nikoriak.dev/python-fundamentals/05_oop/05_encapsulation/), [`@property`](https://nikoriak.dev/python-fundamentals/05_oop/07_property_dunder/) |
| **Наслідування** | новий клас отримує інтерфейс і реалізацію батька | `TaxiDelivery(Delivery)` | [Наслідування](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) |
| **Поліморфізм** | один виклик — різна поведінка залежно від класу об'єкта | `delivery.fare()` для таксі, кур'єра й самовивозу | [Наслідування і поліморфізм](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) |

Інкапсуляція — це не «геттер і сеттер на кожне поле». Її мета — **інваріант**: правило, яке завжди правдиве для об'єкта.

```python
class Wallet:
    def __init__(self, balance=0):
        self._balance = balance

    @property
    def balance(self):                       # читати можна
        return self._balance

    def pay(self, amount):                   # змінювати — лише через правило
        if amount > self._balance:
            raise ValueError(f"недостатньо коштів: {self._balance} < {amount}")
        self._balance -= amount


wallet = Wallet(100)
wallet.pay(70)
try:
    wallet.pay(70)
except ValueError as error:
    print("ValueError:", error)
try:
    wallet.balance = 10**6                   # обійти правило не вийде
except AttributeError:
    print("AttributeError: баланс не можна присвоїти напряму")
print(wallet.balance)
```

```text
ValueError: недостатньо коштів: 30 < 70
AttributeError: баланс не можна присвоїти напряму
30
```

Наслідування — найсильніший зв'язок між класами: нащадок бачить усі деталі батька і ламається від їхніх змін. Тому наступні принципи частіше радять **композицію**, а поліморфізм отримують через спільний інтерфейс (ABC, `Protocol`, duck typing), а не через довгі ієрархії.

## Інкапсулюй те, що змінюється

Знайди в коді місце, яке змінюється найчастіше (тарифи, способи оплати, канали сповіщень), і відокрем його за стабільним інтерфейсом. Решта коду перестане змінюватися разом із ним. Це суть Strategy, State, Bridge, Factory.

## Програмуй на рівні інтерфейсу, а не реалізації

Код диспетчерської має знати «є щось із методом `send(text)`», а не «є клас `TelegramBot`». Тоді Telegram можна замінити на SMS чи на фейк у тестах ([Тестування з pytest](https://nikoriak.dev/python-fundamentals/04_program/09_pytest/)), не чіпаючи диспетчерську.

## Композиція замість наслідування

Наслідування — найміцніший зв'язок між класами: нащадок залежить від усіх деталей батька, і поведінку не можна змінити під час роботи. Композиція — «має» замість «є» — дає гнучкість.

```python
class Car:
    def move(self):
        return "їде дорогою"


class Bike:
    def move(self):
        return "їде велодоріжкою"


class Courier:                       # має транспорт, а не є транспортом
    def __init__(self, name, transport):
        self.name = name
        self.transport = transport

    def deliver(self):
        return f"{self.name} {self.transport.move()}"


maria = Courier("Марія", Bike())
print(maria.deliver())
maria.transport = Car()              # пересіла на авто — без нового класу
print(maria.deliver())
```

```text
Марія їде велодоріжкою
Марія їде дорогою
```

З наслідуванням знадобилися б класи `BikeCourier`, `CarCourier`, а пересісти з одного на інший об'єкт не зміг би.

```mermaid
classDiagram
    direction LR
    class Courier {
        +str name
        +deliver() str
    }
    class Transport {
        <<interface>>
        +move() str
    }
    Courier o-- Transport
    Transport <|.. Car
    Transport <|.. Bike
```

## Що в Python «з коробки»

| Можливість Python | Розділ книги | Який патерн вона спрощує |
|---|---|---|
| функції — об'єкти, замикання | [Функції першого класу](https://nikoriak.dev/python-fundamentals/03_functions/04_function_objects/) | Strategy, Command, Observer, Factory |
| декоратори `@` | [Декоратори](https://nikoriak.dev/python-fundamentals/03_functions/05_decorators/) | Decorator, Proxy |
| генератори, `__iter__` / `__next__` | [Ітератори і генератори](https://nikoriak.dev/python-fundamentals/03_functions/07_iterators_generators/), [Ітератори: поглиблено](https://nikoriak.dev/python-fundamentals/03_functions/09_iterators_advanced/) | Iterator |
| модулі (імпортуються один раз) | [Модулі і стандартна бібліотека](https://nikoriak.dev/python-fundamentals/04_program/01_modules_stdlib/) | Singleton |
| `copy.copy` / `copy.deepcopy` | [Наслідування](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) | Prototype |
| `abc.ABC`, `typing.Protocol`, duck typing | [Наслідування](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) | усі патерни з «інтерфейсом» |
| `@dataclass`, аргументи за замовчуванням | [`@property`, dunder](https://nikoriak.dev/python-fundamentals/05_oop/07_property_dunder/) | Builder |
| `functools.singledispatch`, `match` | — | Visitor |
| контекстні менеджери `with` | [Контекстні менеджери](https://nikoriak.dev/python-fundamentals/04_program/07_context_managers/) | Template Method, Unit of Work |

<!-- links -->

## Далі за темою

- **У цій книзі:** [SOLID на Python: п'ять принципів із прикладами](solid.md) · [Функція замість класу: функціональні інтерфейси в Python](functions_instead_of_classes.md) · [Стратегія (Strategy) на Python](../behavioral/strategy.md)
- **Python Fundamentals:** [Патерн: композиція замість успадкування — ComposedDelivery](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_composition/) · [Інкапсуляція, область видимості: замовлення, яке себе захищає](https://nikoriak.dev/python-fundamentals/05_oop/05_encapsulation/) · [Наслідування, поліморфізм: таксі, кур'єр, самовивіз](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html)
