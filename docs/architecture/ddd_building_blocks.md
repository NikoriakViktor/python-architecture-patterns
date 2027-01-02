---
title: "DDD на Python: що це, сутність, об'єкт-значення, агрегат"
description: "DDD на Python простими словами: Entity, Value Object і Aggregate. Рівність, незмінність, межі агрегату й приклад замовлення, який можна запустити."
---

# DDD на Python: що це, сутність, об'єкт-значення, агрегат

У навчальному звіті «Смачно» за п’ятницю бракує одного замовлення, а в іншому сума від'ємна. Анна шукає помилку в SQL і не знаходить: база зберегла рівно те, що їй дали. «Програма зробила, що їй сказали», каже Максим. «То хто мав сказати "ні"?»

Анна вже дописала умову до запиту, коли згадала про імпорт.

— Якщо заборонити мінус у звіті, я просто сховаю помилку. Якщо в формі, її обійде імпорт. Де в нас узагалі виникає замовлення?

> Склади одне речення, яке має бути правдою і для бота, і для сайту, і для імпорту.

— Замовлення з від’ємною сумою не має з’явитися в жодному з них. Зроблю це умовою створення самого замовлення.

**Коротко.** DDD (Domain-Driven Design) – це підхід, у якому код говорить мовою бізнесу, а правила живуть в об'єктах предметної області. Сутність упізнають за номером, об'єкт-значення – за вмістом. Агрегат об'єднує об'єкти, які змінюються разом, і пускає зміни лише через корінь.

**DDD** (Domain-Driven Design, Ерік Еванс, 2003) — підхід, у якому код говорить мовою бізнесу. Три базові блоки:

| Блок | Тотожність визначає | Змінність | У Python | У «Смачно + Таксі» |
|---|---|---|---|---|
| **Entity** (сутність) | **ідентифікатор**: два замовлення з однаковими стравами різні | змінюється протягом життя | клас з `id`; `__eq__` за `id` | `Order`, `Driver` |
| **Value Object** (об'єкт-значення) | **усі атрибути**: дві суми «120 грн» однакові | незмінний; «зміна» = новий об'єкт | `@dataclass(frozen=True)` | `Money`, `Address`, `Item` |
| **Aggregate** (агрегат) | корінь-сутність | змінюється лише через корінь | клас-корінь, що тримає внутрішні об'єкти | `Order` з позиціями: додати позицію можна лише через `order.add(...)` |

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу.

## Наївна спроба: клас як мішок полів

```python
from dataclasses import dataclass, field


@dataclass
class Order:
    customer: str
    items: list = field(default_factory=list)       # (страва, ціна)
    status: str = "new"


a = Order("Олена", [("борщ", 120)])
b = Order("Олена", [("борщ", 120)])    # Олена замовила ще раз
unique = []
for order in (a, b):                            # прибираємо дублікати
    if order not in unique:
        unique.append(order)
print(a == b, len(unique))

a.status = "paid"
a.items.append(("торт", -500))
print(a.status, sum(price for _, price in a.items))
```

```text
True 1
paid -380
```

Три помилки, і Python не заперечив проти жодної:

1. Два різні замовлення «однакові», тож код, що прибирає дублікати, лишив одне.
2. Ціна від'ємна.
3. Оплачене замовлення змінили.

> 🤔 **Як думаєш:** кожну з трьох помилок мав зупинити якийсь об'єкт. Який саме: ціна, замовлення чи список?

## Об'єкт-значення: гроші, які не бувають від'ємними

Ціна — це не просто число. У неї є правило (не менша за нуль) і валюта. Об'єкт-значення перевіряє правило один раз, під час створення, і більше не змінюється.

```python
@dataclass(frozen=True)
class Money:
    amount: int
    currency: str = "UAH"

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("сума не може бути від'ємною")

    def __add__(self, other):
        if other.currency != self.currency:
            raise ValueError(f"не можна додати {self.currency} і {other.currency}")
        return Money(self.amount + other.amount, self.currency)


print(Money(120) + Money(35))
print(Money(120) == Money(120), len({Money(120), Money(120)}))

attempts = {
    "від'ємна ціна": lambda: Money(-500),
    "гривні + долари": lambda: Money(120) + Money(3, "USD"),
    "змінити суму": lambda: setattr(Money(120), "amount", 0),
}
for name, attempt in attempts.items():
    try:
        attempt()
    except Exception as error:
        print(f"{name}: {type(error).__name__}: {error}")
```

```text
Money(amount=155, currency='UAH')
True 1
від'ємна ціна: ValueError: сума не може бути від'ємною
гривні + долари: ValueError: не можна додати UAH і USD
змінити суму: FrozenInstanceError: cannot assign to field 'amount'
```

Дві суми по 120 грн рівні й займають одне місце в множині: значення не має «особистості». А помилка тепер виникає там, де з'явилося погане число, а не у звіті через тиждень.

## Сутність: те саме замовлення, навіть коли воно змінилося

Із замовленням навпаки. Воно змінюється (нове, оплачене, доставлене) і лишається собою. Його тотожність — номер.

```mermaid
classDiagram
    direction LR
    class Order {
        <<aggregate root>>
        +str ref
        +int customer_id
        +str status
        -list~Item~ _items
        +add(item)
        +pay()
        +total() Money
    }
    class Item {
        <<value object>>
        +str dish
        +Money price
    }
    class Money {
        <<value object>>
        +int amount
        +str currency
        Money + Money = Money
    }
    Order "1" *-- "0..20" Item
    Item --> Money
```

```python
@dataclass(frozen=True)
class Item:                                     # Value Object
    dish: str
    price: Money


@dataclass(eq=False)
class Order:                                    # Entity і корінь агрегату
    ref: str
    customer_id: int
    status: str = "new"
    _items: list = field(default_factory=list)

    MAX_ITEMS = 20

    @property
    def items(self):
        return tuple(self._items)               # назовні лише копія для читання

    def add(self, item):
        if self.status != "new":
            raise ValueError("оплачене замовлення не змінюють")
        if len(self._items) >= self.MAX_ITEMS:
            raise ValueError("забагато позицій")
        self._items.append(item)

    def pay(self):
        if not self._items:
            raise ValueError("порожнє замовлення не оплачують")
        self.status = "paid"

    def total(self):
        return sum((item.price for item in self._items), Money(0))

    def __eq__(self, other):                    # тотожність за ref
        return isinstance(other, Order) and self.ref == other.ref

    def __hash__(self):
        return hash(self.ref)


morning = Order("A-1", customer_id=7)
evening = Order("A-1", customer_id=7, status="paid")    # те саме замовлення, прочитане пізніше
other = Order("A-2", customer_id=7)
print(morning == evening, morning == other, len({morning, evening, other}))
```

```text
True False 2
```

Два замовлення Олени з однаковим борщем тепер різні, бо в них різні номери. А одне замовлення, прочитане двічі, лишається одним.

## Агрегат: зміни лише через корінь

**Агрегат** — межа узгодженості: усе всередині змінюється разом, в одній транзакції, а правила перевіряє корінь. Ззовні агрегат дістають і зберігають **цілим** через [репозиторій](repository.md).

> 🤔 **Як думаєш:** у наївній версії оплачене замовлення зіпсував рядок `order.items.append(...)`. Що він зробить тепер?

```python
order = Order("A-3", customer_id=7)
attempts = {
    "оплатити порожнє": lambda: order.pay(),
    "додати в обхід кореня": lambda: order.items.append(Item("торт", Money(70))),
}
for name, attempt in attempts.items():
    try:
        attempt()
    except Exception as error:
        print(f"{name}: {type(error).__name__}: {error}")

order.add(Item("борщ", Money(120)))
order.add(Item("узвар", Money(35)))
order.pay()
print(order.status, order.total())
try:
    order.add(Item("пампушки", Money(40)))
except ValueError as error:
    print("ValueError:", error)
```

```text
оплатити порожнє: ValueError: порожнє замовлення не оплачують
додати в обхід кореня: AttributeError: 'tuple' object has no attribute 'append'
paid Money(amount=155, currency='UAH')
ValueError: оплачене замовлення не змінюють
```

Правило «порожнє не оплачують» бачить і статус, і позиції одразу. Жоден із двох об'єктів окремо його не перевірив би, тому воно живе в корені.

## Де проходить межа агрегату

Зауваж: у замовленні лежить `customer_id`, а не об'єкт `Customer`.

| Об'єкт | Усередині `Order`? | Чому |
|---|---|---|
| позиція (`Item`) | так | без замовлення не існує; правило про кількість стосується їх разом |
| клієнт | ні, лише `customer_id` | живе довше за замовлення й змінюється окремо |
| кур'єр | ні, лише ідентифікатор | одночасно везе кілька замовлень |
| ціна в меню | ні; у позицію копіюється значення | завтра меню зміниться, а вчорашнє замовлення ні |

Практичне правило: одна транзакція змінює один агрегат. Якщо правило зачіпає два (замовлення й готівку кур'єра), їх зводить сценарій у [Unit of Work](unit_of_work.md) або [подія](domain_events.md). Що більший агрегат, то більше даних він тягне з бази заради кожної дрібної зміни.

## У справжніх проєктах

- **Django.** Модель уже є сутністю: `Model.__eq__` порівнює [первинні ключі](https://docs.djangoproject.com/en/stable/ref/models/instances/#eq), а не поля. Правила агрегату зазвичай живуть у методах моделі та в [сервісах](https://nikoriak.dev/notes_chat_app/06_application_architecture/services_selectors/).
- **SQLAlchemy.** Об'єкт-значення з кількох стовпців описує [`composite()`](https://docs.sqlalchemy.org/en/20/orm/composites.html): у таблиці `amount` і `currency`, у коді один `Money`.
- **Pydantic.** Модель із `frozen=True` зручна як об'єкт-значення на межі застосунку, де дані ще треба перевірити.

## Коли це зайве

- Застосунок лише зберігає й показує рядки, а правил немає. Тоді вистачить моделі ORM.
- Об'єкт-значення для кожного рядка тексту. `Money` виправданий, бо має правило й валюту. `CustomerName` без жодного правила лише додає коду.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>Order</code> оголошено з <code>eq=False</code>?</summary>

Інакше dataclass порівнював би всі поля, і замовлення після оплати «перестало б бути собою». До того ж об'єкт зі згенерованим `__eq__` не можна покласти в множину.

</details>

<details markdown="1">
<summary>Адреса доставки — сутність чи об'єкт-значення?</summary>

У замовленні це значення: дві однакові адреси взаємозамінні, а адресу вже відправленого замовлення не «редагують». У довіднику адрес клієнта, де її можна перейменувати на «Дім», це вже сутність. Відповідь залежить від задачі.

</details>

<details markdown="1">
<summary>Чому <code>items</code> повертає кортеж, а не сам список?</summary>

Список можна змінити в обхід `add`, і правила кореня не спрацюють. Кортеж дає читати й не дає додавати.

</details>

**Зміни одну вимогу.** Ірина вводить мінімальну суму замовлення: 100 грн. Який об'єкт перевірятиме це правило і в якому методі?

**Далі.** Агрегат береже правила, але живе, доки працює програма. Хто його збереже, не впустивши SQL усередину: [репозиторій](repository.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Repository: база за портом](repository.md) · [Unit of Work: усе або нічого](unit_of_work.md) · [Будівельник (Builder)](../creational/builder.md)
- **Python Fundamentals:** [Об'єкт-значення: Money](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_value_object/) · [Сервіс і агрегат](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_service_aggregate/)
- **Документація Python:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Додатково:** [Architecture Patterns with Python: Domain Modeling](https://www.cosmicpython.com/book/chapter_01_domain_model.html) · [Aggregates and Consistency Boundaries](https://www.cosmicpython.com/book/chapter_07_aggregate.html)
