---
title: "Ітератор (Iterator) як патерн на Python"
description: "Патерн Iterator на Python: обхід своєї колекції через __iter__ і генератор, не розкриваючи її будови."
---

# Ітератор (Iterator) як патерн на Python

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

```text
['Тарас', 'Марія', 'Олексій']
Тарас (Поділ)
Марія (Оболонь)
Олексій (Оболонь)
```

<!-- links -->

## Далі за темою

- **У цій книзі:** [Компонувальник (Composite) на Python](../structural/composite.md) · [Відвідувач (Visitor) на Python і singledispatch](visitor.md)
- **Python Fundamentals:** [Патерн: ітератор — ShiftLog і Peekable](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_iterator/) · [Ітератори й генератори](https://nikoriak.dev/python-fundamentals/03_functions/07_iterators_generators/)
- **Документація Python:** [`collections.abc`](https://docs.python.org/3/library/collections.abc.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/iterator)
