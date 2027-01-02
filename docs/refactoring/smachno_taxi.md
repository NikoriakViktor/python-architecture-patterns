---
title: "Рефакторинг коду на Python: приклад крок за кроком"
description: "Рефакторинг коду на Python крок за кроком: запахи коду, Strategy, Decorator, Factory, State, Repository й Observer в одному проєкті."
---

# Рефакторинг коду на Python: приклад крок за кроком

Анна переписала доставку й заодно виправила ціну. Старий тест упав. — Як зрозуміти, де я свідомо змінила результат, а де випадково зламала?

> Відклади нову ціну. Які відповіді має дати стара програма на тих самих замовленнях?

— Спочатку зафіксую поведінку. Мінятиму будову маленькими кроками. Нову ціну введу окремою зміною з окремою перевіркою.

**Коротко.** Рефакторинг – це зміна будови коду без зміни його поведінки. Роби його малими кроками: знайди запах, виправ одну річ, запусти перевірку, порівняй результат. Тут так проходить увесь сервіс доставки, і кожен патерн з'являється лише там, де є проблема.

Патерни рідко пишуть «з нуля». Зазвичай є робочий код, у якому з'явився біль, — і патерн знімає саме цей біль. **Рефакторинг** — зміна внутрішньої структури коду **без зміни його поведінки**. Тому кожен крок нижче закінчується тією самою перевіркою: вивід до і після збігається.

Порядок роботи завжди однаковий:

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    T["1 · тест фіксує<br>поточну поведінку"] --> S["2 · знайти запах<br>і назвати біль"]
    S --> P["3 · обрати патерн<br>під цей біль"]
    P --> R["4 · маленький крок<br>рефакторингу"]
    R --> C{"тест<br>зелений?"}
    C -- так --> S
    C -- ні --> R

    class T,R step
    class S warning
    class P decision
    class C decision
```

## Вихідний код: «Смачно + Таксі» до рефакторингу

Ось як виглядала система наприкінці розділу [Наслідування і поліморфізм](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) (скорочено): ієрархія доставок, нічний міксин і сервіс з розділу [Класи і простір імен](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/).

```python
class Delivery:
    kind = "Доставка"

    def __init__(self, order_id, district):
        self.order_id, self.district = order_id, district

    def fare(self):
        raise NotImplementedError

    def eta(self):
        return 30

    def describe(self):
        return f"{self.kind} №{self.order_id}: {self.district}, {self.fare()} грн, ~{self.eta()} хв"


class TaxiDelivery(Delivery):
    kind = "Таксі"
    FEES = {"Поділ": 60, "Оболонь": 80, "Печерськ": 90}

    def __init__(self, order_id, district, driver):
        super().__init__(order_id, district)
        self.driver = driver

    def fare(self):
        return self.FEES[self.district]

    def eta(self):
        return 25


class CourierDelivery(Delivery):
    kind = "Кур'єр"

    def __init__(self, order_id, district):
        if district != "Поділ":
            raise ValueError(f"кур'єр не ходить у район {district}")
        super().__init__(order_id, district)

    def fare(self):
        return 40

    def eta(self):
        return 45


class Pickup(Delivery):
    kind = "Самовивіз"

    def fare(self):
        return 0

    def eta(self):
        return 15


class NightMixin:
    def fare(self):
        return round(super().fare() * 1.3)

    def describe(self):
        return super().describe() + " (ніч)"


class NightTaxi(NightMixin, TaxiDelivery):
    pass


class DeliveryService:
    def __init__(self):
        self.deliveries = {}

    def add_delivery(self, kind, order_id, district, driver=None, night=False):
        if order_id in self.deliveries:
            raise ValueError(f"замовлення №{order_id} вже має доставку")
        if kind == "taxi":
            delivery = NightTaxi(order_id, district, driver) if night \
                else TaxiDelivery(order_id, district, driver)
        elif kind == "courier":
            delivery = CourierDelivery(order_id, district)
        elif kind == "pickup":
            delivery = Pickup(order_id, district)
        else:
            raise ValueError(kind)
        self.deliveries[order_id] = delivery
        print(f"SMS: доставку №{order_id} створено")          # сповіщення тут же
        return delivery

    def report(self):
        return sum(d.fare() for d in self.deliveries.values())


service = DeliveryService()
service.add_delivery("taxi", 1, "Оболонь", "D-3")
service.add_delivery("courier", 2, "Поділ")
service.add_delivery("taxi", 5, "Печерськ", "D-2", night=True)
for d in service.deliveries.values():
    print(d.describe())
print("Разом:", service.report(), "грн")
```

```text
SMS: доставку №1 створено
SMS: доставку №2 створено
SMS: доставку №5 створено
Таксі №1: Оболонь, 80 грн, ~25 хв
Кур'єр №2: Поділ, 40 грн, ~45 хв
Таксі №5: Печерськ, 117 грн, ~25 хв (ніч)
Разом: 237 грн
```

Для розділу про наслідування це хороший код — він показував наслідування, `super()` і MRO. Тепер прийшли нові вимоги від бізнесу:

1. промокод −20% на будь-яку доставку, і нічний тариф для кур'єра теж;
2. новий спосіб — дрон;
3. статуси доставки: створено → в дорозі → доставлено, скасувати можна лише до виїзду;
4. сповіщення не лише SMS, а й Telegram, і аналітика;
5. зберігати доставки в базу, а тести — без бази.

## Діагноз: запахи коду

> 🤔 **Як думаєш:** перш ніж читати таблицю, пройди п'ять вимог і познач у коді рядки, які доведеться відкрити для кожної. Який клас зачеплять найчастіше?

| Запах (Clean Code / Fowler) | Де | Біль при новій вимозі | Патерн-ліки |
|---|---|---|---|
| **Вибух класів** через комбінації ознак | `NightMixin` + `NightTaxi` | «нічний кур'єр з промокодом» = ще 3 класи | **Strategy** для ціни + **Decorator** для надбавок |
| **Switch на тип** (Clean Code G23) | `if kind == "taxi" … elif` у `add_delivery` | дрон = правка в сервісі | **Factory** з реєстром |
| **Магічні дані в класі** | `TaxiDelivery.FEES` | новий район = правка класу | дані → у тариф (Strategy з параметрами) |
| **Посилена передумова** (LSP) | `CourierDelivery.__init__` кидає `ValueError` на район, який `Delivery` приймає | клієнт `Delivery` мусить знати про кур'єра | перевірка зони — у тарифі/фабриці, а не в конструкторі нащадка |
| **Статус рядком без правил** | (з'явиться з вимогою 3) | `if status == …` у кожному методі | **State** |
| **Порушення SRP** | `DeliveryService` створює, зберігає, валідує й шле SMS | Telegram = правка сервісу | **Repository**, **Observer** / події, **Service Layer** |
| **Залежність від конкретики** (DIP) | `self.deliveries = {}` і `print` прямо в сервісі | тест без бази неможливий | порти + адаптери (розділ [«Чиста архітектура на Python: шари, порти, адаптери»](../foundations/clean_architecture.md)) |

<details markdown="1">
<summary>Перевір себе</summary>

`DeliveryService`: дрон, сповіщення, база й тести ведуть до нього. Це підказка, що в ньому живе кілька різних справ.

</details>

## Крок 1 — Strategy + Decorator замість міксинів

Перша вимога: «промокод на будь-яку доставку, і ніч для кур'єра». Спробуймо тим самим способом, що й раніше, міксинами:

```python
class PromoMixin:
    def fare(self):
        return round(super().fare() * 0.8)


class NightCourier(NightMixin, CourierDelivery):
    pass


class NightPromoCourier(PromoMixin, NightMixin, CourierDelivery):
    pass


print(NightCourier(6, "Поділ").fare(), NightPromoCourier(6, "Поділ").fare())
ways, surcharges = 3, 2
print("класів для всіх поєднань:", ways * 2 ** surcharges)
```

```text
52 42
класів для всіх поєднань: 12
```

> 🤔 **Як думаєш:** ціни правильні, а класів уже дванадцять, і дрон додасть ще чотири. Що насправді змінює «ніч»: доставку чи лише її ціну?

Ціна — це те, що **змінюється** (розділ [«Принципи ООП у Python: приклади, композиція і наслідування»](../foundations/oop_principles.md)). Виносимо її з ієрархії в **стратегію-функцію**, а надбавки робимо **декораторами** стратегій. Тепер доставка **має** тариф, а не **є** нічним таксі.

```python
from dataclasses import dataclass
from typing import Callable

Tariff = Callable[[str], int]                      # район → ціна


def zones(fees: dict) -> Tariff:                   # стратегія з параметрами
    def tariff(district):
        if district not in fees:
            raise ValueError(f"район {district} поза зоною")
        return fees[district]
    return tariff


def flat(price) -> Tariff:
    return lambda district: price


def night(tariff: Tariff) -> Tariff:               # декоратор стратегії
    return lambda district: round(tariff(district) * 1.3)


def promo(tariff: Tariff, percent=20) -> Tariff:   # ще один — комбінуються вільно
    return lambda district: round(tariff(district) * (100 - percent) / 100)


taxi = zones({"Поділ": 60, "Оболонь": 80, "Печерськ": 90})
courier = zones({"Поділ": 40})


@dataclass
class Delivery:                                    # один клас замість п'яти
    kind: str
    order_id: int
    district: str
    tariff: Tariff
    eta: int
    note: str = ""

    def fare(self):
        return self.tariff(self.district)

    def describe(self):
        return (f"{self.kind} №{self.order_id}: {self.district}, "
                f"{self.fare()} грн, ~{self.eta} хв{self.note}")


print(Delivery("Таксі", 1, "Оболонь", taxi, 25).describe())
print(Delivery("Кур'єр", 2, "Поділ", courier, 45).describe())
print(Delivery("Таксі", 5, "Печерськ", night(taxi), 25, " (ніч)").describe())
print(Delivery("Кур'єр", 6, "Поділ", promo(night(courier)), 45).describe())  # нове
```

```text
Таксі №1: Оболонь, 80 грн, ~25 хв
Кур'єр №2: Поділ, 40 грн, ~45 хв
Таксі №5: Печерськ, 117 грн, ~25 хв (ніч)
Кур'єр №6: Поділ, 42 грн, ~45 хв
```

Перші три рядки — ті самі, що до рефакторингу. Четвертий — нова вимога «нічний кур'єр з промокодом» **без жодного нового класу**. Перевірка зони переїхала з конструктора кур'єра в тариф — порушення LSP зникло: `Delivery` більше не має нащадків, що посилюють передумови.

```mermaid
classDiagram
    direction LR
    class Delivery {
        +str kind
        +int order_id
        +str district
        +Tariff tariff
        +fare() int
        +describe() str
    }
    class Tariff {
        <<Callable district → int>>
    }
    Delivery o-- Tariff : Strategy
    Tariff <|.. zones
    Tariff <|.. flat
    Tariff <|.. night : Decorator
    Tariff <|.. promo : Decorator
    night o-- Tariff : загортає
    promo o-- Tariff : загортає
```

## Крок 2 — Factory з реєстром замість `if kind == …`

Друга вимога: дрон. Чинний сервіс про нього не знає:

```python
try:
    DeliveryService().add_delivery("drone", 9, "Поділ")
except ValueError as error:
    print("ValueError:", error)
```

```text
ValueError: drone
```

> 🤔 **Як думаєш:** щоб він дізнався, треба відкрити метод, який ще й перевіряє номери, зберігає та шле SMS. Чому новий спосіб доставки взагалі має торкатися цього методу?

Створення доставок за назвою переносимо в **фабрику**. Кожен спосіб **сам реєструється** декоратором — новий спосіб (дрон) додається новою функцією, а сервіс не змінюється (O в SOLID).

```python
from dataclasses import dataclass
from typing import Callable


@dataclass
class Delivery:
    kind: str
    order_id: int
    district: str
    tariff: Callable
    eta: int

    def fare(self):
        return self.tariff(self.district)


FACTORIES: dict[str, Callable] = {}


def register(kind):                                # реєстр фабрик
    def decorator(factory):
        FACTORIES[kind] = factory
        return factory
    return decorator


@register("taxi")
def make_taxi(order_id, district):
    return Delivery("Таксі", order_id, district, {"Поділ": 60, "Оболонь": 80}.get, 25)


@register("pickup")
def make_pickup(order_id, district):
    return Delivery("Самовивіз", order_id, district, lambda d: 0, 15)


@register("drone")                                 # нова вимога — новий блок, не правка
def make_drone(order_id, district):
    return Delivery("Дрон", order_id, district, lambda d: 55, 12)


def create_delivery(kind, order_id, district):     # проста фабрика
    try:
        return FACTORIES[kind](order_id, district)
    except KeyError:
        raise ValueError(f"невідомий спосіб: {kind}; є {sorted(FACTORIES)}") from None


for kind in ("taxi", "drone", "pickup"):
    d = create_delivery(kind, 1, "Оболонь")
    print(d.kind, d.fare(), d.eta)
try:
    create_delivery("bike", 2, "Поділ")
except ValueError as error:
    print("ValueError:", error)
```

```text
Таксі 80 25
Дрон 55 12
Самовивіз 0 15
ValueError: невідомий спосіб: bike; є ['drone', 'pickup', 'taxi']
```

## Крок 3 — State для статусів доставки

Третя вимога: статуси. Найпростіше зберегти рядок:

```python
def cancel(trip):
    trip["status"] = "скасовано"


trip = {"id": 1, "status": "в дорозі"}
cancel(trip)
print(trip["status"])
```

```text
скасовано
```

> 🤔 **Як думаєш:** кур'єр уже їде, а доставку скасовано. Програма не помилилася: їй просто ніхто не сказав правила. Де це правило варто записати, щоб його не можна було обійти?

Нова вимога: статуси й правило «скасувати можна лише до виїзду». Замість `if self.status == …` у кожному методі — таблиця переходів (пітонічна форма State з розділу [«Патерн Стан (State) на Python: скінченний автомат»](../behavioral/state.md)), яку малюємо діаграмою станів **до** коду:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> created
    created --> on_the_way : depart
    created --> cancelled : cancel
    on_the_way --> delivered : arrive
    delivered --> [*]
    cancelled --> [*]
```

```python
from enum import Enum


class Status(Enum):
    CREATED = "створено"
    ON_THE_WAY = "в дорозі"
    DELIVERED = "доставлено"
    CANCELLED = "скасовано"


TRANSITIONS = {
    (Status.CREATED, "depart"): Status.ON_THE_WAY,
    (Status.CREATED, "cancel"): Status.CANCELLED,
    (Status.ON_THE_WAY, "arrive"): Status.DELIVERED,
}


class Lifecycle:
    def __init__(self):
        self.status = Status.CREATED

    def apply(self, event):
        key = (self.status, event)
        if key not in TRANSITIONS:
            raise ValueError(f"«{event}» неможливо у стані «{self.status.value}»")
        self.status = TRANSITIONS[key]
        return self.status


trip = Lifecycle()
print(trip.apply("depart").value)
try:
    trip.apply("cancel")
except ValueError as error:
    print("ValueError:", error)
print(trip.apply("arrive").value)
```

```text
в дорозі
ValueError: «cancel» неможливо у стані «в дорозі»
доставлено
```

Дозволені переходи тепер в **одному** місці й збігаються з діаграмою рядок у рядок.

## Крок 4 — розділяємо `DeliveryService`: Repository, Observer, Service Layer

Четверта й п'ята вимоги: Telegram, база і тести без них. Анна показує Соломії перший тест для навчальної копії старого сервісу:

```python
def test_pickup_is_free():
    service = DeliveryService()
    assert service.add_delivery("pickup", 1, "кафе").fare() == 0


test_pickup_is_free()
```

```text
SMS: доставку №1 створено
```

> 🤔 **Як думаєш:** тест пройшов, але що ще сталося? Якби тут був справжній SMS-сервіс, хто отримав би повідомлення?

<details markdown="1">
<summary>Перевір себе</summary>

Олена, про доставку, якої немає. Тест не може перевірити ціну, не надіславши SMS, бо обидві справи в одному методі.

</details>

`DeliveryService` робив чотири речі. Розкладаємо їх за колами чистої архітектури (розділ [«Чиста архітектура на Python: шари, порти, адаптери»](../foundations/clean_architecture.md)):

| Було в `DeliveryService` | Стає | Коло | Патерн |
|---|---|---|---|
| `self.deliveries = {}` | `DeliveryRepository` (порт) + `InMemoryRepository` (адаптер) | порт — сценарії, адаптер — адаптери | Repository |
| `if kind == …` | `create_delivery` з реєстром | збирання | Factory (крок 2) |
| `print("SMS …")` | подія `DeliveryCreated` + підписники | сутності / адаптери | Observer |
| перевірка «вже має доставку» + оркестрація | `AssignDelivery` | сценарії | Service Layer |

```mermaid
classDiagram
    direction LR
    class AssignDelivery {
        -DeliveryRepository repo
        -Events events
        +execute(kind, order_id, district) Delivery
    }
    class DeliveryRepository {
        <<interface>>
        +add(delivery)
        +get(order_id) Delivery
        +all() list
    }
    class InMemoryRepository
    class Events {
        +on(handler)
        +emit(event)
    }
    class Delivery {
        +fare() int
        +lifecycle Lifecycle
    }
    AssignDelivery --> DeliveryRepository
    AssignDelivery --> Events
    AssignDelivery ..> Delivery : create_delivery()
    DeliveryRepository <|.. InMemoryRepository
    Events ..> sms : notify
    Events ..> telegram : notify
    Events ..> analytics : notify
```

## Результат: усе разом

> 🤔 **Як думаєш:** перші сім рядків виводу мають збігтися з початковими. Навіщо рефакторингу така перевірка?

```python
from dataclasses import dataclass, field
from typing import Callable, Protocol


# ── domain ─────────────────────────────────────────────────────────
def zones(fees):
    def tariff(district):
        if district not in fees:
            raise ValueError(f"район {district} поза зоною")
        return fees[district]
    return tariff


def night(tariff):
    return lambda district: round(tariff(district) * 1.3)


TRANSITIONS = {("створено", "depart"): "в дорозі", ("створено", "cancel"): "скасовано",
               ("в дорозі", "arrive"): "доставлено"}


@dataclass
class Delivery:
    kind: str
    order_id: int
    district: str
    tariff: Callable
    eta: int
    status: str = "створено"

    def fare(self):
        return self.tariff(self.district)

    def apply(self, event):
        try:
            self.status = TRANSITIONS[(self.status, event)]
        except KeyError:
            raise ValueError(f"«{event}» неможливо у стані «{self.status}»") from None

    def describe(self):
        return f"{self.kind} №{self.order_id}: {self.district}, {self.fare()} грн, ~{self.eta} хв"


@dataclass(frozen=True)
class DeliveryCreated:
    order_id: int
    kind: str
    fare: int


# ── factory ────────────────────────────────────────────────────────
TAXI = zones({"Поділ": 60, "Оболонь": 80, "Печерськ": 90})
FACTORIES = {
    "taxi": lambda i, d, n: Delivery("Таксі", i, d, night(TAXI) if n else TAXI, 25),
    "courier": lambda i, d, n: Delivery("Кур'єр", i, d, zones({"Поділ": 40}), 45),
    "pickup": lambda i, d, n: Delivery("Самовивіз", i, d, lambda _: 0, 15),
}


def create_delivery(kind, order_id, district, night=False):
    return FACTORIES[kind](order_id, district, night)


# ── application: порт + сценарій ───────────────────────────────────
class DeliveryRepository(Protocol):
    def add(self, delivery: Delivery) -> None: ...
    def get(self, order_id: int) -> Delivery | None: ...
    def all(self) -> list[Delivery]: ...


class Events:
    def __init__(self):
        self.handlers = []

    def on(self, handler):
        self.handlers.append(handler)
        return handler

    def emit(self, event):
        for handler in self.handlers:
            handler(event)


class AssignDelivery:
    def __init__(self, repo: DeliveryRepository, events: Events):
        self.repo, self.events = repo, events

    def execute(self, kind, order_id, district, night=False):
        if self.repo.get(order_id):
            raise ValueError(f"замовлення №{order_id} вже має доставку")
        delivery = create_delivery(kind, order_id, district, night)
        self.repo.add(delivery)
        self.events.emit(DeliveryCreated(order_id, delivery.kind, delivery.fare()))
        return delivery


# ── adapters ───────────────────────────────────────────────────────
class InMemoryRepository:
    def __init__(self):
        self._items = {}

    def add(self, delivery):
        self._items[delivery.order_id] = delivery

    def get(self, order_id):
        return self._items.get(order_id)

    def all(self):
        return list(self._items.values())


# ── composition root ───────────────────────────────────────────────
repo, events = InMemoryRepository(), Events()
events.on(lambda e: print(f"SMS: доставку №{e.order_id} створено"))
assign = AssignDelivery(repo, events)

assign.execute("taxi", 1, "Оболонь")
assign.execute("courier", 2, "Поділ")
assign.execute("taxi", 5, "Печерськ", night=True)
for d in repo.all():
    print(d.describe())
print("Разом:", sum(d.fare() for d in repo.all()), "грн")

# нові вимоги — без змін у коді вище:
events.on(lambda e: print(f"[telegram] {e.kind} №{e.order_id}: {e.fare} грн"))
assign.execute("pickup", 7, "кафе")
repo.get(1).apply("depart")
for attempt in (lambda: repo.get(1).apply("cancel"), lambda: assign.execute("taxi", 1, "Поділ")):
    try:
        attempt()
    except ValueError as error:
        print("ValueError:", error)
```

```text
SMS: доставку №1 створено
SMS: доставку №2 створено
SMS: доставку №5 створено
Таксі №1: Оболонь, 80 грн, ~25 хв
Кур'єр №2: Поділ, 40 грн, ~45 хв
Таксі №5: Печерськ, 117 грн, ~25 хв
Разом: 237 грн
SMS: доставку №7 створено
[telegram] Самовивіз №7: 0 грн
ValueError: «cancel» неможливо у стані «в дорозі»
ValueError: замовлення №1 вже має доставку
```

Перші сім рядків збігаються з виводом вихідного коду (лише позначку «(ніч)» тепер, якщо потрібно, додає опис, а не міксин), — поведінку збережено. Далі — нові вимоги, додані **без змін** у вже написаних класах.

Тест сценарію тепер не потребує ні бази, ні SMS:

```python
# продовження: класи з прикладу вище вже визначені
def test_assign_emits_event():
    sent = []
    events = Events()
    events.on(sent.append)
    AssignDelivery(InMemoryRepository(), events).execute("taxi", 1, "Оболонь")
    assert sent == [DeliveryCreated(1, "Таксі", 80)]
```

## До і після

| | До (класи й наслідування) | Після |
|---|---|---|
| Класів доставки | 5 (+ по класу на кожну комбінацію) | 1 `Delivery` + функції-тарифи |
| Нічний кур'єр з промокодом | +2–3 класи | `promo(night(courier))` |
| Новий спосіб (дрон) | правка `add_delivery` | новий запис у реєстрі фабрик |
| Новий канал сповіщень | правка `add_delivery` | `events.on(...)` у composition root |
| Статуси | — | таблиця переходів = діаграма станів |
| Тест без бази й SMS | неможливий | фейки в портах |
| Патерни | наслідування, міксин | Strategy, Decorator, Factory, State, Observer, Repository, Service Layer |

!!! warning "Не роби всього одразу"

    У реальному проєкті ці кроки розтягнуті в часі: кожен роблять **тоді, коли приходить відповідна вимога**. Якщо дрона й промокодів не буде ніколи — `NightTaxi` з розділу про наслідування цілком нормальний код. Рефакторинг під уявні вимоги — це вже антипатерн (розділ [«Чистий код на Python: запахи коду й антипатерни»](../choosing/clean_code.md), YAGNI).

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому кроки йдуть саме в такому порядку: ціна, створення, статуси, сервіс?</summary>

Кожен наступний простіший після попереднього. Фабрика легша, коли доставка вже один клас. Сервіс ділити легко, коли з нього вже винесли створення.

</details>

<details markdown="1">
<summary>Що робити, якщо після кроку вивід змінився?</summary>

Повернути крок назад. Рефакторинг не змінює поведінки, тож різниця означає помилку. Тому кроки малі й кожен має свій коміт.

</details>

<details markdown="1">
<summary>Прийшла лише одна вимога з п'яти: Telegram. Які кроки робити?</summary>

Лише частину четвертого: подію й підписників. Решта чекає на свою вимогу.

</details>

**Зміни одну вимогу.** Якщо кур'єр не виїхав за годину, доставка скасовується сама. Які з чотирьох кроків допоможуть, і що доведеться додати?

**Далі.** Той самий хід думки на даних, а не на сервісі: [аналіз «Титаніка»](titanic.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Чистий код на Python: запахи коду й антипатерни](../choosing/clean_code.md) · [Який патерн проєктування обрати: таблиця від проблеми](../choosing/how_to_choose.md) · [Патерн Specification на Python: складні фільтри без повторів](titanic.md)
- **Python Fundamentals:** [Класи, простір імен: сервіс доставки тримає свої правила](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/) · [Наслідування, поліморфізм: таксі, кур'єр, самовивіз](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/)
