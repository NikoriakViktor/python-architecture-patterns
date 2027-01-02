---
title: "Принципи ООП у Python: приклади, композиція і наслідування"
description: "Чотири принципи ООП на прикладах Python: інкапсуляція, абстракція, наслідування й поліморфізм, а також композиція замість наслідування."
---

# Принципи ООП у Python: приклади, композиція і наслідування

У старій вправі Анни на рахунку Олени у «Смачно» 100 грн. Анна зберігає його найпростішим способом, у словнику:

```python
wallet = {"balance": 100}

# обід
wallet["balance"] -= 70
# вечеря, в іншому файлі проєкту
wallet["balance"] -= 70
print(wallet["balance"])
```

```text
-40
```

> 🤔 **Як думаєш:** Python не помилився, а гаманець мав би відмовити ще на вечері. Де поставити перевірку: перед першим рядком, перед другим чи десь іще? Скільки таких місць буде за рік?

Анна відрахувала сімдесят гривень і спробувала зробити це вдруге.

— Дві покупки по сімдесят. Кожну окремо я дозволила б. Хто бачить ті тридцять, які залишилися після першої?

> Уяви третє списання в новому файлі. Які дані воно мусить змінити?

— Той самий залишок. Нехай гаманець сам порівнює суму із залишком перед кожним списанням. За відмови на рахунку й далі має бути тридцять.

**Коротко.** Принципів ООП чотири: інкапсуляція, абстракція, наслідування й поліморфізм. На них стоять три поради, з яких виростають патерни: сховай те, що змінюється; спирайся на інтерфейс, а не на реалізацію; обирай композицію частіше за наслідування.

## Об'єкт, який себе береже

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

> 🤔 **Як думаєш:** другу оплату відхилено, і присвоїти баланс напряму теж не вийшло. Хто тепер відповідає за правило «баланс не від'ємний»?

Патерни — не набір окремих фокусів. Майже кожен із них — застосування кількох принципів. Знаючи принципи, патерн можна «вивести» самому.

## Чотири стовпи ООП

Усі патерни побудовані з чотирьох базових ідей ООП (розділи про класи, наслідування, інкапсуляцію, `@property`). Кожну — одним прикладом зі «Смачно + Таксі».

| Стовп | Суть | У «Смачно + Таксі» | Розділ |
|---|---|---|---|
| **Абстракція** | модель тримає лише те, що важливо *в цьому контексті* | для диспетчерської авто — це місткість і район; для СТО те саме авто — пробіг і дата ТО | [Класи](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/) |
| **Інкапсуляція** | об'єкт сам контролює свій стан і **ніколи не стає невалідним**; ззовні — лише публічний інтерфейс | `Money` не може бути від'ємним; змінити суму можна тільки методами | [Інкапсуляція](https://nikoriak.dev/python-fundamentals/05_oop/05_encapsulation/), [`@property`](https://nikoriak.dev/python-fundamentals/05_oop/07_property_dunder/) |
| **Наслідування** | новий клас отримує інтерфейс і реалізацію батька | `TaxiDelivery(Delivery)` | [Наслідування](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) |
| **Поліморфізм** | один виклик — різна поведінка залежно від класу об'єкта | `delivery.fare()` для таксі, кур'єра й самовивозу | [Наслідування і поліморфізм](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) |

Наслідування — найсильніший зв'язок між класами: нащадок бачить усі деталі батька і ламається від їхніх змін. Тому наступні принципи частіше радять **композицію**, а поліморфізм отримують через спільний інтерфейс (ABC, `Protocol`, duck typing), а не через довгі ієрархії.

## Інкапсулюй те, що змінюється

Знайди в коді місце, яке змінюється найчастіше (тарифи, способи оплати, канали сповіщень), і відокрем його за стабільним інтерфейсом. Решта коду перестане змінюватися разом із ним. Це суть Strategy, State, Bridge, Factory.

> 🤔 **Як думаєш:** у «Смачно» за рік тричі міняли тарифи, двічі канал сповіщень і жодного разу спосіб рахувати суму замовлення. Що з цього варто винести, а що чіпати не треба?

<details markdown="1">
<summary>Перевір себе</summary>

Тарифи й сповіщення. Суму замовлення лиши як є: шар навколо того, що не змінюється, лише додає читання.

</details>

## Програмуй на рівні інтерфейсу, а не реалізації

Код диспетчерської має знати «є щось із методом `send(text)`», а не «є клас `TelegramBot`». Тоді Telegram можна замінити на SMS чи на фейк у тестах ([Тестування з pytest](https://nikoriak.dev/python-fundamentals/04_program/09_pytest/)), не чіпаючи диспетчерську.

```python
class Telegram:
    def send(self, text):
        return f"telegram: {text}"


class Fake:                                     # для тестів, без мережі
    def send(self, text):
        return f"записано: {text}"


def notify_driver(channel, order_id):           # знає лише про метод send
    return channel.send(f"замовлення {order_id}")


print(notify_driver(Telegram(), 7), "|", notify_driver(Fake(), 7))
```

```text
telegram: замовлення 7 | записано: замовлення 7
```

## Композиція замість наслідування

Марія працює кур'єркою на велосипеді. Перша думка: `class BikeCourier(Courier)`. Для авто `CarCourier`, для пішого `WalkingCourier`.

> 🤔 **Як думаєш:** пішов дощ, і Марія пересіла на авто посеред зміни. Як об'єкт `BikeCourier` стане `CarCourier`? А скільки класів буде, якщо кур'єри ще й бувають «свої» та «партнерські»?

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

Другу частину питання теж видно: три види транспорту на два види кур'єрів дали б шість класів-нащадків. З композицією їх п'ять незалежних, і новий транспорт додає один, а не два.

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

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Клас має <code>get_balance()</code> і <code>set_balance()</code> без жодної перевірки. Чи є тут інкапсуляція?</summary>

Лише на вигляд. Правила ніхто не береже: `set_balance(-40)` спрацює. Інкапсуляція починається з інваріанта, а не з методів доступу.

</details>

<details markdown="1">
<summary>Коли наслідування все ж доречне?</summary>

Коли нащадок справді є батьком у кожній ситуації й виконує всі його обіцянки. Точну перевірку дає принцип Лісков у [розділі про SOLID](solid.md).

</details>

<details markdown="1">
<summary>Чому <code>Fake</code> працює без спільного батьківського класу з <code>Telegram</code>?</summary>

Функції потрібен лише метод `send`. У Python цього досить: важливо, що об'єкт уміє, а не від кого походить.

</details>

**Зміни одну вимогу.** Гаманець може піти в мінус до 50 грн, але лише для постійних клієнтів. Куди записати це правило, щоб жоден інший файл про нього не знав?

**Далі.** Ці ідеї Роберт Мартін зібрав у п'ять перевірок. Подивимося, як код [ламається без кожної з них](solid.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [SOLID принципи на Python простими словами, з прикладами](solid.md) · [Функція замість класу в Python: Callable, partial, замикання](functions_instead_of_classes.md) · [Патерн Стратегія (Strategy) на Python: приклад замість if/elif](../behavioral/strategy.md)
- **Python Fundamentals:** [Патерн: композиція замість успадкування — ComposedDelivery](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_composition/) · [Інкапсуляція, область видимості: замовлення, яке себе захищає](https://nikoriak.dev/python-fundamentals/05_oop/05_encapsulation/) · [Наслідування, поліморфізм: таксі, кур'єр, самовивіз](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html)
