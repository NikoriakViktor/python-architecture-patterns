---
title: "Патерн Посередник (Mediator) на Python: приклад і UML"
description: "Патерн Посередник (Mediator) на Python: об'єкти спілкуються через один центр, а не кожен з кожним. Приклад, UML і межі патерну."
---

# Патерн Посередник (Mediator) на Python: приклад і UML

**Коротко.** Посередник збирає спілкування між об'єктами в одному місці. Ресторан, водій і клієнт не знають одне про одного, вони звертаються до диспетчерської, а порядок дій знає лише вона. Якщо посередник розростається, перейди на події.

Ресторан готує, водій везе, клієнт чекає. Спершу їх просто познайомили одне з одним: кожен тримає посилання на того, кому дзвонити.

```python
class SimpleDriver:
    def pick_up(self):
        print("водій: їду")


class SimpleRestaurant:
    def __init__(self, driver, customer=None):
        self.driver, self.customer = driver, customer

    def ready(self):
        self.driver.pick_up()
        # дописали пізніше
        self.customer.tell("страва готова")


try:
    SimpleRestaurant(SimpleDriver()).ready()
except AttributeError as error:
    print("AttributeError:", error)

for people in (3, 4, 6):
    print("учасників:", people, "| зв'язків:", people * (people - 1))
```

```text
водій: їду
AttributeError: 'NoneType' object has no attribute 'tell'
учасників: 3 | зв'язків: 6
учасників: 4 | зв'язків: 12
учасників: 6 | зв'язків: 30
```

> 🤔 **Як думаєш:** водій уже виїхав, а ресторан упав, бо не знав клієнта. Чи справді ресторан має знати, кому і що сказати далі?

Йому досить сказати: «готово». Хто на це реагує, вирішує хтось один посередині. У справжньому таксі так і є: водії не дзвонять один одному, вони дзвонять диспетчеру.

## Усі говорять через диспетчерську

```python
class Dispatch:                                   # Mediator
    def __init__(self):
        self.parties = {}

    def register(self, party):
        self.parties[party.role] = party
        party.dispatch = self

    def notify(self, sender, event):              # уся логіка зв'язків — тут
        if event == "замовлення":
            self.parties["ресторан"].receive("готувати")
        elif event == "готово":
            self.parties["водій"].receive("забрати з ресторану")
        elif event == "доставлено":
            self.parties["клієнт"].receive("оцініть поїздку")


class Party:                                      # Colleague
    def __init__(self, role):
        self.role, self.dispatch = role, None

    def send(self, event):
        print(f"{self.role} → диспетчерська: {event}")
        self.dispatch.notify(self, event)

    def receive(self, event):
        print(f"   диспетчерська → {self.role}: {event}")


dispatch = Dispatch()
customer, restaurant, driver = Party("клієнт"), Party("ресторан"), Party("водій")
for party in (customer, restaurant, driver):
    dispatch.register(party)

customer.send("замовлення")
restaurant.send("готово")
driver.send("доставлено")
```

> 🤔 **Як думаєш:** ресторан каже «готово». Звідки він знає, якого водія покликати?

```text
клієнт → диспетчерська: замовлення
   диспетчерська → ресторан: готувати
ресторан → диспетчерська: готово
   диспетчерська → водій: забрати з ресторану
водій → диспетчерська: доставлено
   диспетчерська → клієнт: оцініть поїздку
```

<details markdown="1">
<summary>Перевір себе</summary>

Нізвідки. Він повідомляє диспетчерську, а кому передати, вирішує `Dispatch.notify`.

</details>

Учасники не знають один про одного — лише про диспетчерську. Новий учасник (служба підтримки) змінює тільки `Dispatch`.

Диспетчерська в цій ролі зветься **посередником**.

## Посередник: ролі й схема

| Картка | |
|---|---|
| **Намір** | Замість того щоб об'єкти кликали один одного напряму («кожен з кожним»), вони спілкуються через одного координатора |
| **Задача в «Смачно + Таксі»** | Клієнт, ресторан, водій і служба підтримки мають реагувати на дії одне одного. Якщо кожен знає кожного — 4 учасники дають 12 зв'язків, і новий учасник ламає всіх |
| **Учасники** | `Mediator` (диспетчерська: знає всіх, вирішує, кому що передати); `Colleague` (учасник: знає лише посередника) |
| **Коли брати** | багато об'єктів зі заплутаними взаємними викликами: форма з полями, що залежать одне від одного; чат-кімната; диспетчерська |
| **Коли не брати** | посередник розростається в «божественний об'єкт» — розбий його або перейди на події (Observer, Message Bus) |
| **Пітонічно** | так само; часто посередник — це сценарій використання чи шина повідомлень |
| **Шар** | сценарії |

Діаграма **комунікації** (UML communication diagram) показує, як зменшується кількість зв'язків:

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph BEFORE ["без посередника"]
        K1["Клієнт"] <--> R1["Ресторан"]
        K1 <--> D1["Водій"]
        R1 <--> D1
        K1 <--> S1["Підтримка"]
        R1 <--> S1
        D1 <--> S1
    end
    subgraph AFTER ["з посередником"]
        M["Диспетчерська"]
        K2["Клієнт"] <--> M
        R2["Ресторан"] <--> M
        D2["Водій"] <--> M
        S2["Підтримка"] <--> M
    end
    BEFORE ~~~ AFTER

    class K1,R1,D1,S1 error
    class M warning
    class K2,R2,D2,S2 success
```

```mermaid
classDiagram
    direction LR
    class Dispatch {
        +register(participant)
        +notify(sender, event)
    }
    class Participant {
        +str name
        -Dispatch dispatch
        +receive(event)
    }
    Dispatch o-- "1..*" Participant
    Participant --> Dispatch
    Participant <|-- Restaurant
    Participant <|-- Driver
    Participant <|-- Customer
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Скільки напрямлених зв'язків матимуть 6 учасників, якщо кожен знає кожного? А з посередником?</summary>

6 × 5 = 30. З посередником кожен знає лише диспетчерську: 6 посилань.

</details>

<details markdown="1">
<summary>Водія забули зареєструвати, а ресторан надіслав «готово». Що станеться?</summary>

`KeyError` усередині `notify`: такої ролі немає в `parties`. Зате шукати помилку треба в одному місці.

</details>

<details markdown="1">
<summary>Коли краще перейти на події?</summary>

Коли в `notify` розростається довгий `if/elif`, а реакції не залежать одна від одної. Тоді кожен підписується на потрібну подію сам.

</details>

**Зміни одну вимогу.** Якщо страва готується довше за пів години, клієнтові треба зателефонувати. Чиє це правило: ресторану, водія чи диспетчерської?

**Далі.** Посередник керує розмовою. А якщо треба повернути все, як було: [знімок](memento.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Спостерігач (Observer) на Python: події і підписки](observer.md) · [Патерн Фасад (Facade) на Python: приклад і UML](../structural/facade.md) · [Domain Events і Outbox на Python: події без втрат](../architecture/domain_events.md)
- **Python Fundamentals:** [Патерн: сервіс і агрегат — DeliveryService](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_service_aggregate/)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/mediator)
