---
title: "Патерн Ітератор (Iterator) на Python: генератор і yield"
description: "Патерн Ітератор (Iterator) на Python: обхід власної колекції циклом for через метод __iter__ і генератор з yield. Приклад і UML."
---

# Патерн Ітератор (Iterator) на Python: генератор і yield

**Коротко.** Ітератор дає змогу пройти всі елементи колекції, не знаючи, як вона влаштована. У Python він вбудований у мову: додай класу метод `__iter__` з `yield`, і об'єкт працюватиме в `for`, `list()` та `sum()`.

Вільних водіїв тримали у звичайному списку. Список перебирали в диспетчерській, у звіті й у боті. Потім водіїв розділили за районами, і список став словником.

```python
free = ["Тарас", "Марія", "Олексій"]
print([name for name in free])

free = {"Поділ": ["Тарас"], "Оболонь": ["Марія", "Олексій"]}
# той самий цикл у звіті
print([name for name in free])
```

```text
['Тарас', 'Марія', 'Олексій']
['Поділ', 'Оболонь']
```

> 🤔 **Як думаєш:** помилки немає, але замість водіїв звіт друкує райони. Чому три файли мали знати, як саме зберігають водіїв?

Їм потрібне одне: «дай наступного». Як саме зберігають водіїв, має знати лише сама колекція.

## Колекція, яка сама себе обходить

```python
class DriverIterator:                          # класична форма
    def __init__(self, drivers):
        self.drivers, self.position = drivers, 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.position >= len(self.drivers):
            raise StopIteration
        driver = self.drivers[self.position]
        self.position += 1
        return driver


class DriverPool:
    def __init__(self):
        self.by_district = {"Поділ": ["Тарас"], "Оболонь": ["Марія", "Олексій"]}

    def __iter__(self):
        return DriverIterator([d for ds in self.by_district.values() for d in ds])


class LazyDriverPool(DriverPool):              # пітонічна форма — генератор
    def __iter__(self):
        for district, drivers in self.by_district.items():
            for driver in drivers:
                yield f"{driver} ({district})"


print(list(DriverPool()))
for driver in LazyDriverPool():
    print(driver)
```

> 🤔 **Як думаєш:** що буде, якщо пройти той самий `DriverPool` циклом двічі?

```text
['Тарас', 'Марія', 'Олексій']
Тарас (Поділ)
Марія (Оболонь)
Олексій (Оболонь)
```

<details markdown="1">
<summary>Перевір себе</summary>

Обидва рази отримаєш усіх водіїв: `__iter__` щоразу створює новий ітератор. А сам `DriverIterator` другого разу був би вже порожній.

</details>

Об'єкт, що віддає елементи по одному й пам'ятає, де спинився, зветься **ітератором**. У Python цей патерн вбудовано в мову: цикл `for` викликає `__iter__` і `__next__` за тебе.

## Навіщо видавати по одному

Генератор нічого не робить наперед. Якщо потрібен лише перший водій, решту навіть не шукатимуть:

```python
def search(names):
    for name in names:
        print("питаю базу про", name)
        yield name


first = next(search(["Тарас", "Марія", "Олексій"]))
print("їде", first)
```

```text
питаю базу про Тарас
їде Тарас
```

## Ітератор: ролі й схема

| Картка | |
|---|---|
| **Намір** | Дати послідовний доступ до елементів колекції, не розкриваючи, як вона влаштована всередині |
| **Задача в «Смачно + Таксі»** | Черга водіїв зберігається як словник «район → список». Диспетчерській потрібно просто «перебрати всіх вільних водіїв по черзі» |
| **Учасники** | `Aggregate` (колекція, `__iter__`); `Iterator` (`__next__`, пам'ятає позицію); клієнт (цикл `for`) |
| **Коли брати** | своя колекція зі складною будовою; ліниве читання великих даних (файли, сторінки API) |
| **Коли не брати** | вбудовані `list`, `dict`, `set` уже ітеровані |
| **Пітонічно** | **вбудовано в мову**: `for`, `__iter__`/`__next__`, генератори з `yield` |
| **Шар** | будь-який |

```mermaid
classDiagram
    direction LR
    class Iterable {
        <<interface>>
        +__iter__() Iterator
    }
    class Iterator {
        <<interface>>
        +__next__()
        +__iter__() Iterator
    }
    class DriverPool {
        -dict by_district
        +__iter__() Iterator
    }
    class DriverIterator {
        -list queue
        -int position
        +__next__() str
    }
    Iterable <|.. DriverPool
    Iterator <|.. DriverIterator
    DriverPool ..> DriverIterator : створює
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Навіщо <code>DriverIterator.__iter__</code> повертає <code>self</code>?</summary>

Щоб у `for` можна було передати й сам ітератор, а не лише колекцію.

</details>

<details markdown="1">
<summary>Де генератор зберігає позицію, якщо поля <code>position</code> немає?</summary>

У собі: після `yield` він зупиняється разом зі змінними циклів і продовжує з того самого місця.

</details>

<details markdown="1">
<summary>Посеред циклу додали новий район. Що зробить кожна версія?</summary>

`LazyDriverPool` впаде з `RuntimeError`, бо словник змінився під час обходу. `DriverPool` дійде до кінця за списком, складеним на початку.

</details>

**Зміни одну вимогу.** Диспетчерська хоче бачити спершу найближчий район. Де зміниться порядок: у циклі чи в `__iter__`?

**Далі.** Колекція сама себе обходить. А коли об'єкти говорять між собою всі з усіма: [посередник](mediator.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Компонувальник (Composite) на Python: дерево об'єктів](../structural/composite.md) · [Патерн Відвідувач (Visitor) на Python і singledispatch](visitor.md)
- **Python Fundamentals:** [Патерн: ітератор — ShiftLog і Peekable](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_iterator/) · [Ітератори й генератори](https://nikoriak.dev/python-fundamentals/03_functions/07_iterators_generators/)
- **Документація Python:** [`collections.abc`](https://docs.python.org/3/library/collections.abc.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/iterator)
