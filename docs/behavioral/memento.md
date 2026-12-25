---
title: "Знімок (Memento) на Python"
description: "Патерн Memento на Python: зберегти стан об'єкта й повернутися до нього, frozen dataclass як знімок."
---

# Знімок (Memento) на Python

| Картка | |
|---|---|
| **Намір** | Зберегти стан об'єкта, щоб пізніше відновити його, не розкриваючи внутрішніх полів назовні |
| **Задача в «Смачно + Таксі»** | Клієнт збирає кошик, потім «натискає назад» — кошик має повернутися до попереднього вигляду. Код історії не повинен знати, як влаштований кошик |
| **Учасники** | `Originator` (кошик: створює знімок і відновлюється з нього); `Memento` (незмінний знімок стану); `Caretaker` (історія: зберігає знімки, але не заглядає всередину) |
| **Коли брати** | undo без команд; «чернетки»; відкат при помилці (транзакція в пам'яті); точки збереження |
| **Коли не брати** | стан величезний — зберігай зміни (Command), а не повні копії |
| **Пітонічно** | знімок — `@dataclass(frozen=True)` чи кортеж; `copy.deepcopy` для складного стану |
| **Шар** | сутності |

```mermaid
classDiagram
    direction LR
    class Cart {
        -list _items
        +add(dish)
        +save() Snapshot
        +restore(snapshot)
    }
    class Snapshot {
        <<frozen>>
        +tuple items
    }
    class CartHistory {
        -list~Snapshot~ stack
        +backup()
        +undo()
    }
    Cart ..> Snapshot : створює
    CartHistory o-- Snapshot : зберігає, не читає
    CartHistory --> Cart
```

```mermaid
stateDiagram-v2
    direction LR
    s0: [] порожній
    s1: [борщ]
    s2: [борщ, узвар]
    s0 --> s1 : backup, add борщ
    s1 --> s2 : backup, add узвар
    s2 --> s1 : undo
    s1 --> s0 : undo
```

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Snapshot:                              # Memento — незмінний
    items: tuple


class Cart:                                  # Originator
    def __init__(self):
        self._items = []

    def add(self, dish):
        self._items.append(dish)

    def save(self):
        return Snapshot(tuple(self._items))

    def restore(self, snapshot):
        self._items = list(snapshot.items)

    def __str__(self):
        return str(self._items)


class CartHistory:                           # Caretaker — не знає, що в знімку
    def __init__(self, cart):
        self.cart, self.stack = cart, []

    def backup(self):
        self.stack.append(self.cart.save())

    def undo(self):
        if self.stack:
            self.cart.restore(self.stack.pop())


cart = Cart()
history = CartHistory(cart)
for dish in ("борщ", "узвар", "пампушки"):
    history.backup()
    cart.add(dish)
print(cart)
history.undo()
history.undo()
print(cart)
```

> 🤔 **Як думаєш:** перед кожною з трьох страв зберігали знімок, потім двічі натиснули «назад». Що в кошику?

```text
['борщ', 'узвар', 'пампушки']
['борщ']
```

<details markdown="1">
<summary>Перевір себе</summary>

Лише борщ. Останній знімок зроблено перед пампушками, попередній перед узваром.

</details>

**Command чи Memento для undo?** Command пам'ятає *дію* і вміє її відмінити — економно, але кожна команда мусить знати свій `undo`. Memento пам'ятає *весь стан* — просто й надійно, але дорожче за пам'яттю.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому знімок зберігає кортеж, хоча клас і так <code>frozen</code>?</summary>

`frozen` забороняє замінити поле, але не змінити список усередині нього. Зі списком наступний `add` зіпсував би старий знімок.

</details>

<details markdown="1">
<summary>Що буде, якщо натиснути «назад» ще двічі?</summary>

Після третього разу кошик порожній. Четвертий нічого не змінить: знімків більше немає, і `if self.stack` це перевіряє.

</details>

<details markdown="1">
<summary>Чого бракує для кнопки «повторити»?</summary>

Другого стека: перед поверненням назад туди кладуть поточний стан.

</details>

<!-- links -->

## Далі за темою

- **У цій книзі:** [Команда (Command) на Python: undo і журнал дій](command.md) · [Прототип (Prototype) на Python: copy і deepcopy](../creational/prototype.md)
- **Python Fundamentals:** [Патерн: об'єкт-значення — Money](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_value_object/)
- **Документація Python:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html) · [`copy`](https://docs.python.org/3/library/copy.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/memento)
