---
title: "Патерн Specification на Python: складні фільтри без повторів"
description: "Патерн Specification на Python: умови, які складаються через &, | та ~, на даних «Титаніка». Рефакторинг скопійованих фільтрів крок за кроком."
---

# Патерн Specification на Python: складні фільтри без повторів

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

Два числа є. Колега просить третє: «А діти?» Анна копіює блок і міняє умову.

```python
try:
    kids = [p for p in passengers if p.age < 12]
    print("діти:", sum(p.survived for p in kids) / len(kids))
except TypeError as error:
    print("TypeError:", error)
```

```text
TypeError: '<' not supported between instances of 'NoneType' and 'int'
```

> 🤔 **Як думаєш:** в одного пасажира немає віку. Перевірку легко дописати сюди. А в наступний скопійований блок, де знову буде вік?

Анна звірила номери пасажирів у двох вибірках.

— В одному звіті пасажир без віку став дорослим, в іншому зник. Де мені виправити слово «дитина», щоб обидва звіти погодилися?

> Спробуй відповісти на питання про дітей третього класу двома вже знайомими умовами.

— Запишу правило віку один раз і поєднаю з умовою класу. Невідомий вік перевірю окремо, перш ніж рахувати частку.

**Коротко.** Specification перетворює умову на об'єкт, який можна поєднувати через `&`, `|` та `~`. Правило, наприклад «дитина», описують один раз, а складний фільтр збирають із готових частин. Коли питань лише два, звичайний фільтр коротший.

Біль: розбір рядка живе поза класом; кожне нове питання («діти до 12 у 3 класі») — ще один копійований блок «відфільтрувати → порахувати частку». Кілька патернів знімають обидва болі:

| Біль | Патерн | Що робимо |
|---|---|---|
| розбір рядка поза класом | **Factory Method** (альтернативний конструктор) | `Passenger.from_row(dict)` — `@classmethod` |
| файл читається повністю в пам'ять | **Iterator** (генератор) | `read_passengers(lines)` віддає по одному |
| копіювання фільтрів | **Specification** (маленький **Interpreter** / Composite) | умови-об'єкти, що складаються через `&`, `\|`, `~` |
| різні метрики | **Strategy** | функція-метрика як параметр звіту |

## Умова, яку можна складати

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

> 🤔 **Як думаєш:** `woman | child` поєднує дві умови. Скільки людей у цій групі, якщо жінок троє, а єдина дитина теж дівчинка?

```text
жінки: survival = 1.0 (n=3)
1 клас: survival = 0.5 (n=2)
жінки або діти: survival = 1.0 (n=3)
не жінки і не 1 клас: avg_fare = 7.65 (n=2)
```

<details markdown="1">
<summary>Перевір себе</summary>

Троє. `або` не рахує людину двічі: умову перевіряють один раз для кожного пасажира.

</details>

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

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому тут <code>&amp;</code>, <code>|</code> і <code>~</code>, а не <code>and</code>, <code>or</code> і <code>not</code>?</summary>

Оператори `and`, `or`, `not` перевизначити не можна. Клас може описати лише `__and__`, `__or__` та `__invert__`. Так само зроблено в pandas.

</details>

<details markdown="1">
<summary>Що станеться у <code>survival</code>, якщо група порожня?</summary>

`ZeroDivisionError`. Метрика має вирішити сама, що повернути для нуля людей, наприклад `None`.

</details>

<details markdown="1">
<summary>Коли така гнучкість зайва?</summary>

Коли питань два й нових не буде. Тоді перший варіант коротший, і читати його легше.

</details>

**Зміни одну вимогу.** Тепер цікаві пасажири, старші за 60, або ті, чий вік невідомий. Склади умову з готових частин. Якої частини бракує?

**Далі.** Обидва приклади починалися з болю. Як помітити його раніше, ніж код зламається: [чистий код](../choosing/clean_code.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Рефакторинг коду на Python: приклад крок за кроком](smachno_taxi.md) · [Композиція замість наслідування на Python: приклад із Car](cars.md)
- **Python Fundamentals:** [ООП на реальних даних: пасажири «Титаніка»](https://nikoriak.dev/python-fundamentals/05_oop/02_classes_titanic_lab/) · [UML лабораторної «Титанік»: класи](https://nikoriak.dev/python-fundamentals/05_oop/patterns/titanic_uml_classes/)
