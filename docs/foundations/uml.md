---
title: "UML діаграма класів і послідовності: зв'язки і приклади"
description: "Як читати й малювати UML: діаграма класів, шість зв'язків, кратність, діаграми послідовності, станів і активностей у Mermaid із кодом Python."
---

# UML діаграма класів і послідовності: зв'язки і приклади

**Коротко.** Діаграма класів показує, з чого складається програма: класи, їхні поля, методи та зв'язки. Діаграма послідовності показує, хто кого викликає й коли. Тип лінії має значення: зафарбований ромб означає, що частина не живе без цілого, порожній – що живе.

Для вправи з UML Анна вибрала знайомий приклад зі «Смачно». Максим описує його вголос: «Ресторан має кур'єрів, меню має страви, водій має замовлення». Анна пише три однакові класи зі списками. За тиждень вона закриває ресторан у програмі, і разом із ним зникають кур'єри, які працювали ще у двох інших.

> 🤔 **Як думаєш:** Максим тричі сказав «має». Що різного ховається за цим словом? Чи зникне страва без меню? А кур'єр без ресторану?

Слово «має» не розрізняє цих випадків, а лінія на схемі розрізняє. Для цього й потрібна спільна мова.

**UML** (Unified Modeling Language) — стандартна мова діаграм для програмних систем. Версія **UML 2** (2005, поточна — 2.5.1) визначає 14 типів діаграм. Щоденно розробник використовує чотири-п'ять із них, і всі вони є в цьому розділі.

Ми малюємо UML у **Mermaid** — текстовому форматі, який GitHub і MkDocs показують як схему. Схема живе поруч із кодом і змінюється разом із ним.

## Клас на діаграмі

Почнімо з картки класу `Order` з розділу [Класи і простір імен](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/) — і подивімося, як вона стає прямокутником UML:

```python
class Order:
    service_fee = 20                       # атрибут класу (спільний)

    def __init__(self, customer, dishes):
        self.customer = customer           # публічний атрибут
        self._dishes = list(dishes)        # «внутрішній» атрибут
        self.__paid = False                # «приватний» (name mangling)

    def total(self):                       # публічний метод
        return sum(price for _, price in self._dishes) + Order.service_fee

    @classmethod
    def from_names(cls, customer, *names):  # фабричний метод класу
        prices = {"борщ": 120, "вареники": 95, "узвар": 35}
        return cls(customer, [(n, prices[n]) for n in names])


order = Order.from_names("Олена", "борщ", "узвар")
print(order.customer, order.total())
```

```text
Олена 175
```

```mermaid
classDiagram
    class Order {
        +int service_fee$
        +str customer
        #list _dishes
        -bool __paid
        +total() int
        +from_names(customer, names)$ Order
    }
```

Прямокутник має три частини: **назва**, **атрибути**, **операції**. Перед кожним членом — **видимість**:

| Символ UML | Видимість | У Python |
|---|---|---|
| `+` | public — публічний | `customer` |
| `#` | protected — для нащадків | `_dishes` (домовленість: «не чіпай ззовні») |
| `-` | private — лише цей клас | `__paid` (name mangling → `_Order__paid`, див. розділ «Інкапсуляція») |
| `~` | package — у межах пакета | у Python немає; на практиці — модуль з `_` |

Інші позначки:

- **підкреслення** (у Mermaid — `$` після члена) — статичний член: атрибут класу чи `@classmethod`/`@staticmethod`;
- **курсив** (у Mermaid — `*` після методу) — абстрактний метод (`@abstractmethod`);
- `«interface»`, `«abstract»` над назвою — **стереотип**: роль класу;
- `: int` після операції — тип повернення; у Python це анотація `-> int`.

## Шість зв'язків між класами

> 🤔 **Як думаєш:** повернімося до «має». Яка з двох ліній нижче, з порожнім ромбом чи із зафарбованим, пасує кур'єрам, а яка стравам?

Найважливіше на діаграмі класів — **лінії**. Кожна лінія — одне речення про код. Шість видів, від найслабшого до найсильнішого:

```mermaid
classDiagram
    direction LR
    class Courier
    class Bike
    class Order
    class Dish
    class Restaurant
    class Menu
    class Kitchen
    class Driver
    class Payment
    class Mono
    class Tariff

    Courier ..> Tariff : залежність
    Driver --> Order : асоціація
    Restaurant o-- Courier : агрегація
    Menu *-- Dish : композиція
    Bike <|-- Courier : наслідування
    Payment <|.. Mono : реалізація
```

| Зв'язок | Стрілка UML | Mermaid | Речення | Як виглядає в Python |
|---|---|---|---|---|
| **Залежність** (dependency) | пунктир, відкрита стрілка | `A ..> B` | A *використовує* B на мить | B — параметр методу чи локальна змінна |
| **Асоціація** (association) | суцільна лінія, стрілка | `A --> B` | A *знає про* B довго | B збережено в атрибуті: `self.order = order` |
| **Агрегація** (aggregation) | порожній ромб біля цілого | `A o-- B` | A *має* B, але B живе й без A | список об'єктів, створених ззовні |
| **Композиція** (composition) | зафарбований ромб біля цілого | `A *-- B` | A *складається з* B; B без A не існує | A сам створює B у `__init__` |
| **Наслідування** (generalization) | суцільна лінія, порожній трикутник | `A <\|-- B` | B *є* A | `class B(A)` |
| **Реалізація** (realization) | пунктир, порожній трикутник | `A <\|.. B` | B *виконує контракт* A | `class B(A)` для ABC або відповідність `Protocol` |

!!! warning "Стрілка в Mermaid стоїть біля «головного» класу"

    `Bike <|-- Courier` читається «Courier наслідує Bike» — трикутник біля батька. `Menu *-- Dish` — ромб біля цілого, тобто біля меню.

> 🤔 **Як думаєш:** у коді нижче ресторан видаляють рядком `del cafe`. Чи вдасться після цього надрукувати ім'я кур'єра?

Ті самі шість зв'язків у коді — щоб кожну лінію можна було «прочитати» в Python:

```python
from abc import ABC, abstractmethod


class Tariff:                                  # для залежності
    per_km = 12


class Payment(ABC):                            # «interface» для реалізації
    @abstractmethod
    def pay(self, amount): ...


class Mono(Payment):                           # Payment <|.. Mono — реалізація
    def pay(self, amount):
        return f"mono: списано {amount} грн"


class Bike:                                    # Bike <|-- Courier — наслідування
    wheels = 2


class Courier(Bike):
    def __init__(self, name):
        self.name = name

    def price(self, km, tariff):               # Courier ..> Tariff — лише параметр
        return km * tariff.per_km


class Dish:
    def __init__(self, title):
        self.title = title


class Menu:                                    # Menu *-- Dish — композиція
    def __init__(self, *titles):
        self.dishes = [Dish(t) for t in titles]  # меню САМЕ створює страви


class Restaurant:                              # Restaurant o-- Courier — агрегація
    def __init__(self, couriers):
        self.couriers = couriers               # кур'єрів передали ззовні


class Order:
    pass


class Driver:                                  # Driver --> Order — асоціація
    def __init__(self):
        self.current_order = None              # знає про замовлення довго

    def take(self, order):
        self.current_order = order


taras = Courier("Тарас")
cafe = Restaurant([taras])
del cafe                                       # ресторан зник — кур'єр живий
print(taras.name, taras.wheels, taras.price(5, Tariff()))

menu = Menu("борщ", "вареники")
print([d.title for d in menu.dishes])          # страви живуть усередині меню
print(Mono().pay(175))
```

```text
Тарас 2 60
['борщ', 'вареники']
mono: списано 175 грн
```

Кур'єр пережив ресторан, бо його створили **ззовні** й лише передали всередину. Страви створило саме меню, тож без нього до них ніхто не дістанеться. Різниця між ромбами видна в одному рядку коду: хто викликав конструктор.

**Кратність** (multiplicity) пишуть біля кінців лінії: скільки об'єктів з кожного боку.

| Запис | Значення |
|---|---|
| `1` | рівно один |
| `0..1` | нуль або один (у Python — `None` або об'єкт) |
| `*` або `0..*` | скільки завгодно (список, може бути порожній) |
| `1..*` | щонайменше один |

```mermaid
classDiagram
    direction LR
    class Order {
        +str customer
        +total() int
    }
    class OrderItem {
        +str dish
        +int price
        +int qty
    }
    class Driver {
        +str name
    }
    Order "1" *-- "1..*" OrderItem : містить
    Driver "0..1" --> "0..1" Order : везе зараз
```

Читається так: у замовленні — одна чи більше позицій, і кожна позиція належить рівно одному замовленню; водій везе щонайбільше одне замовлення, а замовлення може ще не мати водія.

## Інтерфейси й абстрактні класи

У Python контракт задають двома способами — і UML малює їх однаково, стереотипом:

```python
from abc import ABC, abstractmethod
from typing import Protocol


class Notifier(ABC):                     # явний контракт: наслідуй і реалізуй
    @abstractmethod
    def send(self, text): ...


class Payable(Protocol):                 # структурний контракт: просто май метод
    def pay(self, amount) -> str: ...


class Telegram(Notifier):
    def send(self, text):
        return f"telegram: {text}"


class Cash:                              # ні від чого не наслідує
    def pay(self, amount):
        return f"готівка: {amount} грн"


def checkout(method: Payable, amount):  # приймає будь-що з методом pay
    return method.pay(amount)


print(Telegram().send("Замовлення готове"))
print(checkout(Cash(), 175))
try:
    Notifier()
except TypeError as error:
    print("TypeError:", error)
```

```text
telegram: Замовлення готове
готівка: 175 грн
TypeError: Can't instantiate abstract class Notifier without an implementation for abstract method 'send'
```

```mermaid
classDiagram
    direction LR
    class Notifier {
        <<abstract>>
        +send(text)*
    }
    class Telegram {
        +send(text)
    }
    class Payable {
        <<interface>>
        +pay(amount) str
    }
    class Cash {
        +pay(amount) str
    }
    Notifier <|-- Telegram
    Payable <|.. Cash
```

- **ABC** (`abc.ABC`) — номінальний контракт: клас мусить явно наслідувати й реалізувати всі `@abstractmethod`, інакше об'єкт не створиться. На діаграмі — `«abstract»` і наслідування.
- **`Protocol`** (`typing`) — структурний контракт, «duck typing з перевіркою»: підходить будь-який клас із потрібними методами, наслідувати не треба. Перевіряє його mypy чи IDE, а не Python під час запуску. На діаграмі — `«interface»` і реалізація (пунктир).

У діаграмах патернів нижче «інтерфейс» означає будь-який із цих способів.

## Діаграма послідовності: хто кого викликає

> 🤔 **Як думаєш:** на діаграмі класів є `Payment` і `Dispatcher`. Чи видно з неї, кого викликають першим?

Діаграма класів показує **структуру** — що існує. **Діаграма послідовності** (sequence diagram) показує **поведінку в часі** — хто кого викликає під час однієї операції. Час іде згори вниз.

```mermaid
sequenceDiagram
    actor К as Клієнт
    participant A as Застосунок
    participant P as Payment
    participant D as Диспетчер
    К->>A: оформити замовлення
    activate A
    A->>P: pay(175)
    activate P
    P-->>A: "списано 175 грн"
    deactivate P
    A-)D: нове замовлення (асинхронно)
    A-->>К: номер замовлення
    deactivate A
    Note over D: шукає вільного водія
```

| Елемент | Позначка | Зміст |
|---|---|---|
| **Лінія життя** (lifeline) | прямокутник + вертикальний пунктир | об'єкт чи учасник |
| **Актор** | чоловічок | людина чи зовнішня система |
| **Синхронне повідомлення** | суцільна стрілка `->>` | виклик методу: чекаємо відповіді |
| **Відповідь** | пунктирна стрілка `-->>` | `return` |
| **Асинхронне повідомлення** | стрілка `-)` | надіслали й не чекаємо (черга, подія, `create_task`) |
| **Активація** | вузький прямокутник на лінії | метод зараз виконується |
| **Фрагменти** | рамки `alt` / `opt` / `loop` / `par` | `if/else`, `if`, цикл, паралельно |

## Діаграма станів: життя одного об'єкта

> 🤔 **Як думаєш:** замовлення вже в дорозі, а клієнт тисне «Скасувати». Де в коді записано, чи можна це? Скільки місць доведеться прочитати, щоб відповісти?

Замовлення проходить стани: нове → готується → в дорозі → доставлено, а з перших двох його можна скасувати. **Діаграма станів** (state machine diagram) показує, які переходи дозволені й що їх викликає. Вона знадобиться для патерну State.

```mermaid
stateDiagram-v2
    [*] --> Нове
    Нове --> Готується : ресторан прийняв
    Нове --> Скасоване : клієнт скасував
    Готується --> ВДорозі : водій забрав
    Готується --> Скасоване : ресторан відмовив
    ВДорозі --> Доставлене : клієнт отримав
    Доставлене --> [*]
    Скасоване --> [*]
```

`[*]` — початок і кінець; стрілка з підписом — **перехід** з **подією**, що його викликає. Чого на діаграмі немає (наприклад, `Доставлене → Готується`), того не має дозволяти й код.

## Діаграма активностей: алгоритм процесу

**Діаграма активностей** (activity diagram) — блок-схема процесу з розгалуженнями. Mermaid малює її як `flowchart`; саме такі схеми ти бачив у всіх розділах книги.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    S["нове замовлення"] --> Q1{"страви<br>є в наявності?"}
    Q1 -- ні --> X["скасувати<br>повідомити клієнта"]
    Q1 -- так --> Q2{"оплата<br>пройшла?"}
    Q2 -- ні --> X
    Q2 -- так --> K["передати на кухню"]
    K --> D["знайти водія"]
    D --> OK["замовлення в роботі"]

    class S,K,D step
    class Q1,Q2 decision
    class X error
    class OK success
```

## Усі 14 діаграм UML 2

| Група | Діаграма | Що показує | Mermaid | У цьому розділі |
|---|---|---|---|---|
| Структурні | **Класів** (class) | класи, атрибути, зв'язки | `classDiagram` | так, у кожному патерні |
| Структурні | **Об'єктів** (object) | конкретні об'єкти в момент часу | через `classDiagram` або `flowchart` | Composite, Flyweight |
| Структурні | Компонентів (component) | модулі системи та їхні інтерфейси | через `flowchart` | розділ [«Архітектурні патерни на Python: Repository, DDD, CQRS та інші»](../architecture/index.md) |
| Структурні | Пакетів (package) | групування класів у пакети | через `flowchart` з `subgraph` | розділ [«Архітектурні патерни на Python: Repository, DDD, CQRS та інші»](../architecture/index.md) |
| Структурні | Розгортання (deployment) | сервери, контейнери, вузли | через `flowchart` | — |
| Структурні | Композитної структури | внутрішня будова класу | — | — |
| Структурні | Профілів (profile) | розширення самого UML | — | — |
| Поведінкові | **Послідовності** (sequence) | виклики між об'єктами в часі | `sequenceDiagram` | так, більшість поведінкових |
| Поведінкові | **Станів** (state machine) | стани об'єкта й переходи | `stateDiagram-v2` | State, Memento |
| Поведінкові | **Активностей** (activity) | алгоритм процесу | `flowchart` | Chain, Template Method, розділ [«Який патерн проєктування обрати: таблиця від проблеми»](../choosing/how_to_choose.md) |
| Поведінкові | Варіантів використання (use case) | хто що робить із системою | через `flowchart` | розділ [«Архітектурні патерни на Python: Repository, DDD, CQRS та інші»](../architecture/index.md) |
| Поведінкові | Комунікації (communication) | ті самі виклики, що sequence, але як граф | через `flowchart` | Mediator |
| Поведінкові | Огляду взаємодії (interaction overview) | sequence-фрагменти, з'єднані активністю | — | — |
| Поведінкові | Часова (timing) | зміна стану на шкалі часу | — | — |

Головне правило UML на практиці: **малюй рівно стільки, скільки потрібно, щоб пояснити рішення**. Діаграма, яка повторює кожне поле коду, застаріває за тиждень; діаграма з п'ятьма класами й трьома лініями пояснює архітектуру роками.

## 🧭 Перевір розуміння

<details markdown="1">
<summary><code>Order</code> створює свої <code>OrderItem</code> у конструкторі. Який ромб малювати?</summary>

Зафарбований: позиції створює саме замовлення, і без нього вони не мають змісту. Це композиція.

</details>

<details markdown="1">
<summary>Метод приймає <code>tariff</code> параметром і ніде його не зберігає. Це асоціація?</summary>

Ні, залежність: пунктирна стрілка. Асоціація з'являється, коли об'єкт тримають в атрибуті.

</details>

<details markdown="1">
<summary>На діаграмі станів немає стрілки «В дорозі → Скасоване». Це забули чи так і треба?</summary>

Схема каже, що такого переходу немає, отже, код має його заборонити. Якщо Ірина вважає інакше, помилка видна вже на схемі, до написання коду.

</details>

**Зміни одну вимогу.** Кур'єр може везти до трьох замовлень одночасно. Яка кратність зміниться і що з цього станеться з атрибутом `current_order`?

**Далі.** Тепер ми вміємо малювати класи й зв'язки. Лишилося зрозуміти, які зв'язки варто обирати: [принципи ООП](oop_principles.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерни проєктування: що це простими словами, 23 патерни GoF](what_is_a_pattern.md) · [Принципи ООП у Python: приклади, композиція і наслідування](oop_principles.md) · [Патерн Стан (State) на Python: скінченний автомат](../behavioral/state.md)
- **Python Fundamentals:** [Класи, простір імен: сервіс доставки тримає свої правила](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/) · [Наслідування, поліморфізм: таксі, кур'єр, самовивіз](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/)
