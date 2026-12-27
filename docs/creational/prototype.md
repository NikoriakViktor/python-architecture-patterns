---
title: "Патерн Прототип (Prototype) на Python: copy чи deepcopy"
description: "Патерн Прототип (Prototype) на Python: копія готового об'єкта, різниця між copy і deepcopy, dataclasses.replace, приклад і UML."
---

# Патерн Прототип (Prototype) на Python: copy чи deepcopy

**Коротко.** Прототип створює новий об'єкт копіюванням готового. `copy.copy` копіює лише верхній рівень, тому вкладений список лишається спільним, а `copy.deepcopy` копіює все всередині. Для dataclass зручний `dataclasses.replace`, який міняє одне поле.

Олена тисне «Повторити замовлення». Анна пише найкоротше, що спадає на думку: сьогоднішнє замовлення дорівнює вчорашньому, лише день інший.

```python
class SimpleOrder:
    def __init__(self, customer, items, day, note=""):
        self.customer, self.items = customer, items
        self.day, self.note = day, note


yesterday = SimpleOrder("Олена", ["борщ", "узвар"], "пн", note="алергія на горіхи")
today = yesterday
today.day = "вт"
print("учорашнє замовлення було у", yesterday.day)
```

```text
учорашнє замовлення було у вт
```

Присвоєння не створило другого замовлення, лише друге ім'я для того самого. Історія зіпсована. Друга спроба: створити нове й перенести поля вручну.

```python
today = SimpleOrder(yesterday.customer, yesterday.items, "вт")
print("примітка:", repr(today.note))
```

```text
примітка: ''
```

> 🤔 **Як думаєш:** поле з алергією загубилося, бо його додали пізніше, а про кнопку «Повторити» забули. Хто знає повний список полів замовлення: кнопка чи саме замовлення?

Саме замовлення. Отже, просити копію треба в нього. Такий прийом зветься **прототипом**: новий об'єкт народжується копіюванням готового зразка.

## Замовлення копіює себе саме

Головна пастка прототипу — **поверхнева копія**: вкладений список спільний для оригіналу й копії.

```python
import copy


class Order:
    def __init__(self, customer, items, day):
        self.customer = customer
        self.items = items                 # вкладений список
        self.day = day

    def clone(self):
        return copy.deepcopy(self)         # глибока копія — свої списки


yesterday = Order("Олена", ["борщ", "узвар"], "пн")

shallow = copy.copy(yesterday)             # ❌ поверхнева
shallow.items.append("пампушки")
print("оригінал після shallow:", yesterday.items)

today = yesterday.clone()                  # ✅ глибока
today.day = "вт"
today.items.append("вареники")
print("оригінал:", yesterday.items, yesterday.day)
print("копія:   ", today.items, today.day)
```

> 🤔 **Як думаєш:** ми додаємо пампушки лише в `shallow.items`. Що побачимо в `yesterday.items`?

```text
оригінал після shallow: ['борщ', 'узвар', 'пампушки']
оригінал: ['борщ', 'узвар', 'пампушки'] пн
копія:    ['борщ', 'узвар', 'пампушки', 'вареники'] вт
```

<details markdown="1">
<summary>Перевір себе</summary>

Пампушки з'являться й там. `copy.copy` скопіював замовлення, але список страв у них спільний.

</details>

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph SH ["copy.copy — поверхнева"]
        direction LR
        Y1["yesterday"] --> L1["список страв"]
        S1["shallow"] --> L1
    end
    subgraph DP ["copy.deepcopy — глибока"]
        direction LR
        Y2["yesterday"] --> L2["список страв"]
        T2["today"] --> L3["власний список"]
    end
    SH ~~~ DP

    class Y1,S1 step
    class L1 error
    class Y2,T2,L2 step
    class L3 success
```

## Коротше: dataclasses.replace

Якщо замовлення незмінне, а страви лежать у кортежі, глибока копія взагалі не потрібна. Спільне ніхто не зіпсує:

```python
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class FrozenOrder:
    customer: str
    items: tuple
    day: str
    note: str = ""


monday = FrozenOrder("Олена", ("борщ", "узвар"), "пн", note="алергія на горіхи")
tuesday = replace(monday, day="вт", items=monday.items + ("вареники",))
print(tuesday.day, tuesday.items, "|", tuesday.note)
print(monday.day, monday.items)
```

```text
вт ('борщ', 'узвар', 'вареники') | алергія на горіхи
пн ('борщ', 'узвар')
```

## Прототип: ролі й схема

| Картка | |
|---|---|
| **Намір** | Створювати нові об'єкти **копіюванням** готового зразка, а не з нуля |
| **Задача в «Смачно + Таксі»** | Кнопка «Повторити замовлення»: взяти вчорашнє замовлення, змінити дату й, можливо, одну страву. Збирати заново — довго; копіювати поле за полем вручну — легко забути вкладені списки |
| **Учасники** | `Prototype` (метод `clone()`); `ConcretePrototype` (замовлення); клієнт, що клонує й змінює копію |
| **Коли брати** | об'єкт дорого створювати (запит до бази, складне налаштування), а потрібні схожі копії; набір «шаблонів» замовлень |
| **Коли не брати** | об'єкт простий — простіше викликати конструктор |
| **Пітонічно** | `copy.deepcopy(obj)` або `dataclasses.replace(obj, поле=...)`; власний `__deepcopy__`, якщо щось не можна копіювати |

**Канонічна структура GoF** — ролі, як їх називають у книгах:

```mermaid
classDiagram
    direction LR
    class Client {
        +operation()
    }
    class Prototype {
        <<interface>>
        +clone() Prototype
    }
    Client --> Prototype : clone()
    Prototype <|.. ConcretePrototype1
    Prototype <|.. ConcretePrototype2
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    direction LR
    class Prototype {
        <<interface>>
        +clone() Prototype
    }
    class Order {
        +str customer
        +list items
        +str day
        +clone() Order
    }
    Prototype <|.. Order
    Order ..> Order : clone() створює копію
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Якби ми змінили <code>shallow.day</code>, чи змінився б день в оригіналі?</summary>

Ні. Присвоєння дає копії нове значення поля. Спільним лишається лише те, що змінюють на місці, як список через `append`.

</details>

<details markdown="1">
<summary>Чи робить <code>dataclasses.replace</code> глибоку копію?</summary>

Ні. Поля, які ти не вказав, переходять у новий об'єкт як є, тож вкладений список буде спільним. Кортеж замість списку знімає проблему.

</details>

<details markdown="1">
<summary>Замовлення тримає замок <code>threading.Lock</code>. Що зробить <code>deepcopy</code>?</summary>

Впаде з `TypeError`: замок не можна скопіювати. Тоді пишуть власний `__deepcopy__` або не зберігають такі ресурси в об'єкті.

</details>

**Зміни одну вимогу.** У замовленні з'явився номер оплати. Чи має копія успадкувати і його? Де записати це правило?

**Далі.** Прототип робить другий об'єкт із першого. А якщо другого не має бути взагалі: [одинак](singleton.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Будівельник (Builder) на Python: приклад і UML](builder.md) · [Патерн Знімок (Memento) на Python: undo через копію стану](../behavioral/memento.md) · [Factory Method чи Abstract Factory: порівняння на Python](comparison.md)
- **Python Fundamentals:** [Класи, простір імен: сервіс доставки тримає свої правила](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/)
- **Документація Python:** [`copy`](https://docs.python.org/3/library/copy.html) · [`dataclasses`](https://docs.python.org/3/library/dataclasses.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/prototype)
