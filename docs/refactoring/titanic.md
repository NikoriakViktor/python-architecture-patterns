---
title: "Рефакторинг до патернів: аналіз «Титаніка»"
description: "Другий приклад рефакторингу на Python: класи пасажирів «Титаніка» і патерни, які спрощують аналіз."
---

# Рефакторинг до патернів: аналіз «Титаніка»

У розділі [ООП на реальних даних: пасажири Титаніка](https://nikoriak.dev/python-fundamentals/05_oop/02_classes_titanic_lab/) клас `Passenger` будувався з рядків таблиці й використовувався для аналізу виживання. Типовий результат першої спроби:

```python
ROWS = """sex,age,pclass,fare,survived
male,22,3,7.25,0
female,38,1,71.28,1
female,26,3,7.92,1
male,35,1,53.10,0
male,,3,8.05,0
female,4,2,16.70,1"""


class Passenger:
    def __init__(self, sex, age, pclass, fare, survived):
        self.sex, self.age, self.pclass = sex, age, pclass
        self.fare, self.survived = fare, survived


passengers = []
for line in ROWS.splitlines()[1:]:                  # розбір, фільтр і звіт змішані
    sex, age, pclass, fare, survived = line.split(",")
    passengers.append(Passenger(sex, float(age) if age else None, int(pclass),
                                float(fare), survived == "1"))

women = [p for p in passengers if p.sex == "female"]
print("жінки:", sum(p.survived for p in women) / len(women))
first = [p for p in passengers if p.pclass == 1]
print("1 клас:", sum(p.survived for p in first) / len(first))
```

```text
жінки: 1.0
1 клас: 0.5
```

Біль: розбір рядка живе поза класом; кожне нове питання («діти до 12 у 3 класі») — ще один копійований блок «відфільтрувати → порахувати частку». Кілька патернів знімають обидва болі:

| Біль | Патерн | Що робимо |
|---|---|---|
| розбір рядка поза класом | **Factory Method** (альтернативний конструктор) | `Passenger.from_row(dict)` — `@classmethod` |
| файл читається повністю в пам'ять | **Iterator** (генератор) | `read_passengers(lines)` віддає по одному |
| копіювання фільтрів | **Specification** (маленький **Interpreter** / Composite) | умови-об'єкти, що складаються через `&`, `\|`, `~` |
| різні метрики | **Strategy** | функція-метрика як параметр звіту |

```python
import csv
from dataclasses import dataclass

ROWS = """sex,age,pclass,fare,survived
male,22,3,7.25,0
female,38,1,71.28,1
female,26,3,7.92,1
male,35,1,53.10,0
male,,3,8.05,0
female,4,2,16.70,1"""


@dataclass(frozen=True)
class Passenger:
    sex: str
    age: float | None
    pclass: int
    fare: float
    survived: bool

    @classmethod
    def from_row(cls, row):                          # Factory Method
        return cls(row["sex"], float(row["age"]) if row["age"] else None,
                   int(row["pclass"]), float(row["fare"]), row["survived"] == "1")


def read_passengers(lines):                          # Iterator: лінивий генератор
    for row in csv.DictReader(lines):
        yield Passenger.from_row(row)


class Spec:                                          # Specification
    def __init__(self, test, name):
        self.test, self.name = test, name

    def __call__(self, p):
        return self.test(p)

    def __and__(self, other):
        return Spec(lambda p: self(p) and other(p), f"{self.name} і {other.name}")

    def __or__(self, other):
        return Spec(lambda p: self(p) or other(p), f"{self.name} або {other.name}")

    def __invert__(self):
        return Spec(lambda p: not self(p), f"не {self.name}")


woman = Spec(lambda p: p.sex == "female", "жінки")
child = Spec(lambda p: p.age is not None and p.age < 12, "діти")
first = Spec(lambda p: p.pclass == 1, "1 клас")


def survival(group):                                 # стратегії-метрики
    return round(sum(p.survived for p in group) / len(group), 2)


def avg_fare(group):
    return round(sum(p.fare for p in group) / len(group), 2)


def report(passengers, spec, metric=survival):
    group = [p for p in passengers if spec(p)]
    return f"{spec.name}: {metric.__name__} = {metric(group)} (n={len(group)})"


people = list(read_passengers(ROWS.splitlines()))
print(report(people, woman))
print(report(people, first))
print(report(people, woman | child))
print(report(people, ~woman & ~first, avg_fare))
```

```text
жінки: survival = 1.0 (n=3)
1 клас: survival = 0.5 (n=2)
жінки або діти: survival = 1.0 (n=3)
не жінки і не 1 клас: avg_fare = 7.65 (n=2)
```

Перші два числа збігаються з вихідним кодом. Нове питання — тепер **одне вираження** зі специфікацій, а не скопійований блок.

```mermaid
classDiagram
    direction LR
    class Passenger {
        <<dataclass frozen>>
        +str sex
        +float age
        +int pclass
        +bool survived
        +from_row(row)$ Passenger
    }
    class Spec {
        +test
        +str name
        +__call__(p) bool
        +__and__(other) Spec
        +__or__(other) Spec
        +__invert__() Spec
    }
    class report {
        <<function>>
    }
    report ..> Spec
    report ..> Passenger
    report ..> metric : Strategy
    Spec o-- Spec : складається
```

<!-- links -->

## Далі за темою

- **У цій книзі:** [Рефакторинг до патернів: сервіс доставки крок за кроком](smachno_taxi.md) · [Рефакторинг до патернів: класи автомобілів](cars.md)
- **Python Fundamentals:** [ООП на реальних даних: пасажири «Титаніка»](https://nikoriak.dev/python-fundamentals/05_oop/02_classes_titanic_lab/) · [UML лабораторної «Титанік»: класи](https://nikoriak.dev/python-fundamentals/05_oop/patterns/titanic_uml_classes/)
