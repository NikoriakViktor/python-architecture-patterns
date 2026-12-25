---
title: "SOLID на Python: п'ять принципів із прикладами"
description: "Принципи SOLID з кодом на Python: SRP, OCP, LSP, ISP і DIP. Як виглядає порушення, чим воно шкодить і як його виправити."
---

# SOLID на Python: п'ять принципів із прикладами

П'ять принципів Роберта Мартіна. Кожен — короткою фразою і ознакою порушення в коді:

| Принцип | Суть | Ознака порушення | Патерни, що допомагають |
|---|---|---|---|
| **S** — Single Responsibility | у класу одна причина змінюватися | клас `OrderManager` рахує ціну, пише в базу й шле SMS | Facade, Command, Service Layer |
| **O** — Open/Closed | відкритий для розширення, закритий для зміни | новий тариф = новий `elif` у старій функції | Strategy, Decorator, Observer, Template Method |
| **L** — Liskov Substitution | нащадок можна підставити замість батька | нащадок кидає `NotImplementedError` чи змінює зміст методу | правильні ієрархії, композиція |
| **I** — Interface Segregation | багато вузьких інтерфейсів краще за один широкий | клас реалізує 10 методів, з яких потрібні 2 | Adapter, `Protocol` з 1–2 методами |
| **D** — Dependency Inversion | залежи від абстракцій, а не від конкретики | `OrderService` сам створює `PostgresRepository()` | Factory, Dependency Injection, Repository |

Тепер кожен принцип — порушення і виправлення в коді.

#### S — одна причина змінюватися

```python
class OrderManagerBad:                         # ❌ три причини змінюватися
    def place(self, customer, total):
        price = round(total * 1.2)             # 1) бізнес-правило ціни
        saved = f"INSERT {customer} {price}"   # 2) формат збереження
        sms = f"SMS {customer}: {price} грн"   # 3) текст сповіщення
        return price, saved, sms


def night_price(total):                        # ✅ кожна відповідальність окремо
    return round(total * 1.2)


class OrderRepository:
    def save(self, customer, price):
        return f"INSERT {customer} {price}"


class Notifier:
    def text(self, customer, price):
        return f"SMS {customer}: {price} грн"


price = night_price(300)
print(OrderManagerBad().place("Олена", 300) ==
      (price, OrderRepository().save("Олена", price), Notifier().text("Олена", price)))
```

```text
True
```

Поведінка та сама — але зміна тексту SMS більше не зачіпає клас, який рахує гроші.

#### O — розширюй, не змінюючи

```python
def fare_bad(kind, km):                        # ❌ новий спосіб = правка тут
    if kind == "taxi":
        return km * 12
    elif kind == "courier":
        return 40
    raise ValueError(kind)


FARES = {                                      # ✅ новий спосіб = новий рядок
    "taxi": lambda km: km * 12,
    "courier": lambda km: 40,
}
FARES["drone"] = lambda km: 25 + km * 5        # розширили, старий код не чіпали

print(fare_bad("taxi", 5), FARES["taxi"](5), FARES["drone"](5))
```

```text
60 60 50
```

#### L — нащадок має виконувати контракт батька

Барбара Лісков (1987): якщо `S` — підтип `T`, то об'єкт `T` у програмі можна замінити об'єктом `S`, і програма лишиться коректною. Простіше: **код, що працює з батьком, не повинен здогадуватися, що йому підсунули нащадка.**

Чотири правила для методів нащадка:

| Правило | Означає | Порушення в «Смачно + Таксі» |
|---|---|---|
| **Передумови не посилювати** | нащадок не вимагає від клієнта більше, ніж батько | `Delivery(order_id, district)` приймає будь-який район, а `CourierDelivery` — лише Поділ |
| **Післяумови не послаблювати** | нащадок гарантує не менше, ніж батько | батько обіцяє `fare() >= 0`, нащадок повертає `None` |
| **Інваріанти зберігати** | правила цілісності батька діють і в нащадку | нащадок дозволяє від'ємний баланс |
| **Не кидати нових винятків** | лише ті, до яких готовий клієнт батька | `save()` у нащадку кидає `NotImplementedError` |

Класичне порушення — документ «лише для читання», що успадковує документ:

```python
class Receipt:
    def __init__(self, text):
        self.text = text

    def save(self, storage):
        storage.append(self.text)


class ArchivedReceipt(Receipt):                # ❌ «є чеком», але не вміє save
    def save(self, storage):
        raise PermissionError("архівний чек змінювати не можна")


def save_all(receipts, storage):               # клієнт написаний для Receipt
    for receipt in receipts:
        receipt.save(storage)


storage = []
try:
    save_all([Receipt("№1"), ArchivedReceipt("№0")], storage)
except PermissionError as error:
    print("зламалось:", error)
```

```text
зламалось: архівний чек змінювати не можна
```

Клієнту тепер доведеться писати `if not isinstance(r, ArchivedReceipt)` — поліморфізм зламано. Виправлення — **розділити контракт**: «читати» мають усі, «зберігати» — лише ті, хто справді вміє:

```python
class ReadableReceipt:
    def __init__(self, text):
        self.text = text

    def show(self):
        return f"чек {self.text}"


class Receipt(ReadableReceipt):                # ✅ уміє більше, контракт батька цілий
    def save(self, storage):
        storage.append(self.text)


class ArchivedReceipt(ReadableReceipt):        # ✅ не обіцяє save — і не мусить
    pass


def show_all(receipts):                        # для всіх
    return [r.show() for r in receipts]


def save_all(receipts: list[Receipt], storage):  # лише для тих, хто вміє
    for receipt in receipts:
        receipt.save(storage)


storage = []
save_all([Receipt("№1"), Receipt("№2")], storage)
print(show_all([Receipt("№1"), ArchivedReceipt("№0")]), storage)
```

```text
['чек №1', 'чек №0'] ['№1', '№2']
```

Ти вже бачив порушення LSP: `FriendlyPickup` у розділі [Наслідування і поліморфізм](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) («Нащадок, що ламає батька»).

#### LSP на практиці: п'ять правил для Python

Python не перевіряє контракти під час визначення класу, тому порушити LSP тут особливо легко. Ось що саме треба перевіряти в нащадку.

**1. Конструктор не вимагає більше, ніж батько.** Якщо клієнт створює об'єкти через сам клас (фабрика, реєстр, `cls(...)`), нащадок з новим обов'язковим аргументом ламає створення. Це реальний випадок з розділу про наслідування: `TaxiDelivery` додав обов'язковий `driver`.

```python
class Delivery:
    def __init__(self, order_id, district):
        self.order_id, self.district = order_id, district


class Pickup(Delivery):
    pass


class TaxiDelivery(Delivery):                       # ❌ обов'язковий driver
    def __init__(self, order_id, district, driver):
        super().__init__(order_id, district)
        self.driver = driver


class TaxiDeliveryFixed(Delivery):                  # ✅ водія призначать пізніше
    def __init__(self, order_id, district, driver=None):
        super().__init__(order_id, district)
        self.driver = driver


def create_all(classes, order_id, district):        # клієнт знає лише контракт Delivery
    for cls in classes:
        try:
            print(cls.__name__, "→", type(cls(order_id, district)).__name__)
        except TypeError as error:
            print(cls.__name__, "→ TypeError:", error)


create_all([Pickup, TaxiDelivery, TaxiDeliveryFixed], 1, "Оболонь")
```

```text
Pickup → Pickup
TaxiDelivery → TypeError: TaxiDelivery.__init__() missing 1 required positional argument: 'driver'
TaxiDeliveryFixed → TaxiDeliveryFixed
```

Якщо додаткова річ справді обов'язкова — це сигнал, що «є Delivery» тут не підходить: краще композиція (доставка **має** водія, розділ [«Принципи ООП, на яких стоять патерни»](oop_principles.md)) або окремий альтернативний конструктор `@classmethod`.

**2. Аргументи — не вужчі, результат — не ширший.** Метод нащадка може приймати **ширші** типи, ніж батько (контраваріантність аргументів), і повертати **вужчі** (коваріантність результату) — але не навпаки:

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    B["Tariff.cost<br>Order → Money"]
    OK1["✅ object → Money<br>приймає більше"]
    OK2["✅ Order → DiscountMoney<br>повертає підтип"]
    BAD1["❌ NightOrder → Money<br>приймає менше"]
    BAD2["❌ Order → object<br>обіцяє менше"]
    B --> OK1
    B --> OK2
    B --> BAD1
    B --> BAD2

    class B warning
    class OK1,OK2 success
    class BAD1,BAD2 error
```

Логіка проста: клієнт, що працює з `Tariff`, передає будь-яке `Order` — нащадок мусить його прийняти; і чекає `Money` — нащадок мусить її повернути.

```python
class Order:
    def __init__(self, km):
        self.km = km


class NightOrder(Order):
    def __init__(self, km, hour):
        super().__init__(km)
        self.hour = hour


class Money(int):
    pass


class Tariff:
    def cost(self, order: Order) -> Money:
        return Money(order.km * 12)


class NightTariffBad(Tariff):
    def cost(self, order: NightOrder) -> object:        # ❌ вужчий аргумент, ширший результат
        return Money(order.km * 18) if order.hour >= 23 else None


class NightTariff(Tariff):
    def cost(self, order: Order) -> Money:              # ✅ контракт батька
        hour = getattr(order, "hour", 12)               # звичайне замовлення — денне
        return Money(order.km * (18 if hour >= 23 else 12))


def total(tariff: Tariff, orders):                      # клієнт знає лише Tariff
    return sum(tariff.cost(order) for order in orders)


orders = [Order(5), NightOrder(5, 23)]
print(total(NightTariff(), orders))
try:
    total(NightTariffBad(), orders)
except AttributeError as error:
    print("AttributeError:", error)
```

```text
150
AttributeError: 'Order' object has no attribute 'hour'
```

Python запустив `NightTariffBad` без жодного попередження — помилка вилізла лише на звичайному замовленні. Статичний аналізатор знаходить її **до запуску**. Ось що каже `mypy` про клас `NightTariffBad`:

```text
error: Return type "object" of "cost" incompatible with return type "Money" in supertype "Tariff"  [override]
error: Argument 1 of "cost" is incompatible with supertype "Tariff"; supertype defines the argument type as "Order"  [override]
note: This violates the Liskov substitution principle
```

Тому анотації типів і `mypy`/`pyright` у CI — головний практичний захист LSP у Python.

**3. Жодних «обнулених» методів і нових винятків.** Нащадок, що перевизначає робочий метод на `raise NotImplementedError` / `PermissionError` / `pass`, ламає клієнтів — приклад з `ArchivedReceipt` вище. Різниця важлива: `NotImplementedError` у **абстрактному батьку** (як `Delivery.fare()` у розділі [Наслідування, поліморфізм](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/)) — нормальна заглушка «нащадок, визнач мене»; надійніше оформити її через `ABC` і `@abstractmethod`. Порушення — коли **нащадок** відбирає поведінку, яку батько вже обіцяв.

**4. Передумови не посилювати.** Батько працює одразу, а нащадок вимагає «спершу виклич `connect()`» — клієнт, написаний для батька, цього не знає.

**5. Післяумови не послаблювати.** Батько обіцяє «список водіїв, відсортований за відстанню», нащадок повертає `None` для порожнього результату чи несортований список.

Обидва правила найзручніше ловити **контрактним тестом**: одна перевірка контракту батька, яку проганяють для кожної реалізації (у pytest — `@pytest.mark.parametrize` по класах):

```python
class DriverFinder:
    DRIVERS = {"Тарас": 3.1, "Марія": 1.2, "Олексій": 6.0}

    def nearest(self, max_km):
        """Контракт: список імен, відсортований за відстанню; порожній, якщо нікого."""
        found = [(km, name) for name, km in self.DRIVERS.items() if km <= max_km]
        return [name for km, name in sorted(found)]


class CachedFinder(DriverFinder):                   # ❌ посилена передумова
    def __init__(self):
        self.ready = False

    def connect(self):
        self.ready = True

    def nearest(self, max_km):
        if not self.ready:
            raise RuntimeError("спершу викличте connect()")
        return super().nearest(max_km)


class FastFinder(DriverFinder):                     # ❌ послаблена післяумова
    def nearest(self, max_km):
        found = [name for name, km in self.DRIVERS.items() if km <= max_km]
        return found or None                        # несортовано і None замість []


class LazyFinder(DriverFinder):                     # ✅ підключається сам
    def __init__(self):
        self.ready = False

    def nearest(self, max_km):
        self.ready = True                           # передумову виконує сам
        return super().nearest(max_km)


def check_contract(finder):                         # контрактний тест
    try:
        assert finder.nearest(5) == ["Марія", "Тарас"], "не відсортовано"
        assert finder.nearest(0.5) == [], "порожній результат має бути []"
        return "✅ контракт виконано"
    except (AssertionError, RuntimeError) as error:
        return f"❌ {type(error).__name__}: {error}"


for cls in (DriverFinder, CachedFinder, FastFinder, LazyFinder):
    print(f"{cls.__name__:12}", check_contract(cls()))
```

```text
DriverFinder ✅ контракт виконано
CachedFinder ❌ RuntimeError: спершу викличте connect()
FastFinder   ❌ AssertionError: не відсортовано
LazyFinder   ✅ контракт виконано
```

Контрактний тест — те, що перетворює LSP з поради на перевірку: нова реалізація (`PostgresFinder`, `FakeFinder` для тестів) додається до списку класів і автоматично проходить ту саму перевірку. Саме так тестують адаптери портів у чистій архітектурі (розділ [«Чиста архітектура на Python: шари, порти, адаптери»](clean_architecture.md)).

**Чеклист LSP для Python:**

| Перевір | Ознака порушення | Інструмент |
|---|---|---|
| конструктор | новий обов'язковий аргумент у нащадка | значення за замовчуванням, композиція, `@classmethod` |
| типи аргументів і результату | нащадок звужує аргумент або розширює результат | анотації + `mypy`/`pyright` у CI (`[override]`) |
| винятки | нащадок кидає те, чого не кидав батько; `pass` замість дії | розділити інтерфейс (ISP), як `ReadableReceipt` |
| передумови | «спершу виклич X», вужчий діапазон значень | нащадок виконує передумову сам |
| післяумови й інваріанти | `None` замість `[]`, втрачене сортування, від'ємний баланс | контрактний тест для всіх реалізацій |
| клієнтський код | `if isinstance(obj, ChildClass)` у бізнес-логіці | будь-яке з вищезгаданого — шукай, який контракт зламано |
| глибока ієрархія | 3+ рівні наслідування заради повторного використання | `typing.Protocol` — контракт поведінки без ієрархії |

#### I — вузькі інтерфейси

```python
from typing import Protocol


class Payable(Protocol):                       # ✅ кожному клієнту — свій контракт
    def pay(self, amount: int) -> str: ...


class Refundable(Protocol):
    def refund(self, amount: int) -> str: ...


class Card:                                    # уміє обидва
    def pay(self, amount):
        return f"картка −{amount}"

    def refund(self, amount):
        return f"картка +{amount}"


class Cash:                                    # уміє лише платити — і не мусить
    def pay(self, amount):                     # писати порожній refund()
        return f"готівка −{amount}"


def checkout(method: Payable, amount):
    return method.pay(amount)


def cancel(method: Refundable, amount):
    return method.refund(amount)


print(checkout(Cash(), 120), "|", checkout(Card(), 120), "|", cancel(Card(), 120))
```

```text
готівка −120 | картка −120 | картка +120
```

Один «жирний» інтерфейс `PaymentMethod` з `pay`, `refund`, `split`, `installments` змусив би `Cash` реалізувати три заглушки, що кидають винятки, — а це вже порушення L.

#### D — залежи від абстракцій

Модулі високого рівня (правила бізнесу) не залежать від модулів низького рівня (база, SMS). Обидва залежать від абстракції, яку **визначає високий рівень**. Це рівно те, що зроблено в чистій архітектурі (розділ [«Чиста архітектура на Python: шари, порти, адаптери»](clean_architecture.md)): `PlaceOrder` оголошує порт `OrderRepository`, а `SqliteOrderRepository` його реалізує.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph BEFORE ["без інверсії"]
        P1["PlaceOrder"] --> S1["SqliteRepository"]
    end
    subgraph AFTER ["з інверсією"]
        P2["PlaceOrder"] --> I2["OrderRepository<br>порт"]
        S2["SqliteRepository"] --> I2
    end
    BEFORE ~~~ AFTER

    class P1,P2 warning
    class S1 error
    class I2 success
    class S2 step
```

Стрілка від `SqliteRepository` тепер іде **до** абстракції — залежність «інвертовано».

<!-- links -->

## Далі за темою

- **У цій книзі:** [Принципи ООП, на яких стоять патерни](oop_principles.md) · [Чиста архітектура на Python: шари, порти, адаптери](clean_architecture.md) · [Чистий код: запахи, антипатерни й зайві патерни](../choosing/clean_code.md)
- **Python Fundamentals:** [SOLID на класах розділу ООП](https://nikoriak.dev/python-fundamentals/05_oop/patterns/solid_principles/) · [Наслідування, поліморфізм: таксі, кур'єр, самовивіз](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
