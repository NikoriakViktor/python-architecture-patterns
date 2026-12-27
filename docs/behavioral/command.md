---
title: "Патерн Команда (Command) на Python: undo і журнал дій"
description: "Патерн Команда (Command) на Python: дія як об'єкт, скасування, історія і черга. Приклад, UML, класична й коротка версії."
---

# Патерн Команда (Command) на Python: undo і журнал дій

**Коротко.** Команда перетворює дію на об'єкт, тому її можна зберегти, поставити в чергу, записати в журнал і скасувати. Для undo команда має два методи: виконати й повернути назад. Якщо скасовувати не треба, у Python вистачить функції або `functools.partial`.

Диспетчер додав узвар не в те замовлення й просить кнопку «Скасувати». Анна зберігає в журналі, що сталося, звичайним текстом.

```python
items = ["борщ"]
log = []


def add_dish(dish):
    items.append(dish)
    log.append(f"додано {dish}")


def undo_text():
    last = log.pop()
    if last.startswith("додано "):
        items.remove(last.removeprefix("додано "))
    else:
        print("не вмію скасувати:", last)


add_dish("узвар")
# нова дія, вчора дописали
log.append("адреса → Оболонська, 12")
undo_text()
print(items)
```

```text
не вмію скасувати: адреса → Оболонська, 12
['борщ', 'узвар']
```

> 🤔 **Як думаєш:** у журналі написано, яка адреса стала. Чого там бракує, щоб повернути попередню? І хто найкраще знає, як скасувати саме цю дію?

Бракує старої адреси. А знає її той, хто змінював. Отже, у журнал треба класти не текст про дію, а **саму дію**: разом із даними й умінням себе відмінити.

## Дія, яка вміє себе скасувати

```python
class Order:                                       # Receiver
    def __init__(self):
        self.items, self.address = ["борщ"], "Хорива, 5"


class AddDish:
    def __init__(self, order, dish):
        self.order, self.dish = order, dish

    def execute(self):
        self.order.items.append(self.dish)

    def undo(self):
        self.order.items.remove(self.dish)

    def __str__(self):
        return f"додати {self.dish}"


class ChangeAddress:
    def __init__(self, order, address):
        self.order, self.address, self.old = order, address, None

    def execute(self):
        self.old, self.order.address = self.order.address, self.address

    def undo(self):
        self.order.address = self.old

    def __str__(self):
        return f"адреса → {self.address}"


class History:                                     # Invoker
    def __init__(self):
        self.done = []

    def run(self, command):
        command.execute()
        self.done.append(command)
        print("журнал:", command)

    def undo_last(self):
        command = self.done.pop()
        command.undo()
        print("скасовано:", command)


order, history = Order(), History()
history.run(AddDish(order, "узвар"))
history.run(ChangeAddress(order, "Оболонська, 12"))
print(order.items, order.address)
history.undo_last()
history.undo_last()
print(order.items, order.address)
```

> 🤔 **Як думаєш:** диспетчер двічі натиснув «Скасувати». Яким стане замовлення?

```text
журнал: додати узвар
журнал: адреса → Оболонська, 12
['борщ', 'узвар'] Оболонська, 12
скасовано: адреса → Оболонська, 12
скасовано: додати узвар
['борщ'] Хорива, 5
```

<details markdown="1">
<summary>Перевір себе</summary>

Таким, як на початку: борщ, Хорива, 5. Спершу повертається адреса, потім зникає узвар, у зворотному порядку.

</details>

Дія, перетворена на об'єкт, зветься **командою**. `History` не знає, що саме скасовує: він просить команду, і та робить усе сама.

## Коли скасовувати не треба

**Пітонічно** — команда без undo це просто об'єкт, який можна викликати. Черга задач зберігає «відкладені дії»:

```python
from functools import partial


def notify(customer, text):
    print(f"{customer}: {text}")


queue = [partial(notify, "Олена", "кур'єр виїхав"),
         lambda: notify("Тарас", "нове замовлення")]
for command in queue:                     # виконавець не знає, що всередині
    command()
```

```text
Олена: кур'єр виїхав
Тарас: нове замовлення
```

## Команда: ролі й схема

| Картка | |
|---|---|
| **Намір** | Перетворити дію на об'єкт: її можна зберегти, поставити в чергу, записати в журнал, скасувати |
| **Задача в «Смачно + Таксі»** | Диспетчер змінює замовлення (додати страву, змінити адресу) і хоче кнопку «Скасувати останню дію»; всі дії мають потрапити в журнал |
| **Учасники** | `Command` (`execute()`, `undo()`); `ConcreteCommand` (знає одержувача й параметри); `Receiver` (замовлення — той, хто справді змінюється); `Invoker` (історія: виконує й пам'ятає команди) |
| **Коли брати** | undo/redo; черги задач (Celery-задача — це команда); журнал операцій; макроси; кнопки й пункти меню з однаковою дією |
| **Коли не брати** | дію просто викликають одразу й ніде не зберігають |
| **Пітонічно** | `functools.partial` чи замикання — це вже команда без `undo`; для undo — клас чи пара функцій |
| **Шар** | сценарії (команда = «що хоче користувач»), черги в адаптерах |

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Command {
        <<interface>>
        +execute()
        +undo()
    }
    class ConcreteCommand {
        -Receiver receiver
        -params
        +execute()
        +undo()
    }
    class Invoker {
        -list history
        +run(command)
        +undo_last()
    }
    Client ..> ConcreteCommand : створює
    Invoker o-- Command
    Command <|.. ConcreteCommand
    ConcreteCommand --> Receiver
```

**У «Смачно + Таксі»:**

```mermaid
sequenceDiagram
    actor Д as Диспетчер
    participant H as History
    participant C as AddDish
    participant O as Order
    Д->>H: run(AddDish(order, "узвар"))
    H->>C: execute()
    C->>O: items.append("узвар")
    H->>H: history.append(command)
    Д->>H: undo_last()
    H->>C: undo()
    C->>O: items.remove("узвар")
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому стара адреса запам'ятовується в <code>execute</code>, а не в <code>__init__</code>?</summary>

Між створенням команди і виконанням адреса могла змінитися. Повертати треба ту, що була безпосередньо перед дією.

</details>

<details markdown="1">
<summary>У замовленні вже є борщ, і ти додаєш ще один. Чи точно <code>undo</code> поверне все як було?</summary>

Не завжди. `remove` видаляє перший борщ, тож порядок страв може змінитися. Надійніше запам'ятати позицію.

</details>

<details markdown="1">
<summary>Що станеться, якщо натиснути «Скасувати» з порожнім журналом?</summary>

`IndexError` від `pop`. Перевір, чи є що скасовувати, або вимкни кнопку.

</details>

**Зміни одну вимогу.** Диспетчер просить ще й «Повторити». Що робити зі скасованою командою замість того, щоб забути її?

**Далі.** Команда виконує одну дію. А якщо користувач сам пише правила: [інтерпретатор](interpreter.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Знімок (Memento) на Python: undo через копію стану](memento.md) · [Патерн Стратегія (Strategy) на Python: приклад замість if/elif](strategy.md) · [Події предметної області на Python: шина й outbox](../architecture/domain_events.md)
- **Python Fundamentals:** [Патерн: об'єкт-функція — Surge](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_04_callable_object/)
- **Notes Chat App (Django):** [Django Tasks — Celery та Асинхронні Задачі](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_tasks_full/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/command)
