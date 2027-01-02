---
title: "Композиція замість наслідування на Python: приклад із Car"
description: "Композиція замість наслідування на Python: рефакторинг класів автомобілів, де двигун стає окремим об'єктом, плюс дескриптор, Strategy та Adapter."
---

# Композиція замість наслідування на Python: приклад із Car

У розділах [Автомобілі як об'єкти](https://nikoriak.dev/python-fundamentals/05_oop/06_cars_lab/) і [Дескриптори](https://nikoriak.dev/python-fundamentals/05_oop/08_descriptors_lab/) клас `Car` з датасету `mpg` пройшов шлях від `set_mpg()` до дескриптора `PositiveNumber`, а поліморфізм показували підкласами за типом двигуна. Скорочена версія:

```python
class Car:
    def __init__(self, name, mpg, weight, origin):
        if mpg <= 0:
            raise ValueError("mpg має бути > 0")
        self.name, self._mpg, self.weight, self.origin = name, mpg, weight, origin

    def __lt__(self, other):
        return self.efficiency() < other.efficiency()


class GasolineCar(Car):
    def efficiency(self):
        return round(self._mpg * 1.0, 2)


class DieselCar(Car):
    def efficiency(self):
        return round(self._mpg * 1.2, 2)


class ElectricCar(Car):
    def efficiency(self):
        return round(self._mpg * 2.5, 2)


class CarFleet:
    def __init__(self, cars):
        self.cars = list(cars)

    def most_efficient(self):
        return max(self.cars)


fleet = CarFleet([GasolineCar("ford torino", 17.0, 3449, "usa"),
                  DieselCar("vw rabbit", 29.0, 1937, "europe"),
                  ElectricCar("nissan leaf", 30.0, 3300, "japan")])
for car in fleet.cars:
    print(car.name, car.efficiency())
print("найефективніша:", fleet.most_efficient().name)
```

```text
ford torino 17.0
vw rabbit 34.8
nissan leaf 75.0
найефективніша: nissan leaf
```

Код працює. Потім приходить автопарк «Смачно + Таксі».

Нові вимоги автопарку «Смачно + Таксі»:

1. гібрид (×1.7) — і авто може **змінити двигун** після переобладнання (бензин → газ);
2. у Європі рахують **літри на 100 км**, а датасет дає милі на галон;
3. парк треба сортувати то за ефективністю, то за вагою, то за походженням;
4. перебирати парк у `for` і фільтрувати без копіювання списків.

Анна починає з першої вимоги: новий двигун, отже, новий підклас. `ford torino` переобладнали на гібрид, і вона створює його заново.

```python
class HybridCar(Car):
    def efficiency(self):
        return round(self._mpg * 1.7, 2)


torino = fleet.cars[0]
# за рік накопичилось
torino.trips = 120
refitted = HybridCar(torino.name, torino._mpg, torino.weight, torino.origin)

print("та сама машина:", refitted is torino)
print("поїздки збереглися:", hasattr(refitted, "trips"))
print("у парку досі:", type(fleet.cars[0]).__name__)
```

```text
та сама машина: False
поїздки збереглися: False
у парку досі: GasolineCar
```

> 🤔 **Як думаєш:** у майстерні замінили одну деталь, а програма змусила купити нову машину. Що в класі `GasolineCar` насправді є окремою річчю?

Анна подивилася, на яку машину тепер вказує старе посилання.

— Якщо створю нове авто, де залишиться його історія? Якщо старе, чому воно досі рахує витрати за старим двигуном?

> Що з документів ти взяла б із майстерні після заміни двигуна? Чи змінився власник?

— Лишу автомобіль і заміню в ньому двигун. Перевірю витрати через старе посилання на машину.

**Коротко.** Якщо підкласи відрізняються лише однією деталлю, винеси цю деталь в окремий об'єкт. Машина має двигун, а не є двигуном, тому двигун можна замінити, не створюючи машину заново. Поки деталь не змінюється, підкласи теж добрі.

Перевір решту вимог. Що в кожній із них має змінюватися незалежно? Звір відповідь із таблицею.

| Біль | Патерн | Що робимо |
|---|---|---|
| підклас на кожен двигун; двигун не замінити в об'єкта | **Strategy** (композиція) | `Engine` — компонент авто: `car.engine = HYBRID` |
| mpg ↔ L/100 km по всьому коду | **Adapter** | `EuroConsumption` дає звичний інтерфейс `liters_per_100km()` |
| `most_efficient()`, `heaviest()`, `lightest()`… — метод на кожне питання | **Strategy** через `key=` | `fleet.best(key=...)` |
| `fleet.cars` назовні; цикли по внутрішньому списку | **Iterator** | `__iter__` + генератор-фільтр |
| перевірка `mpg > 0` у кожному класі | дескриптор — повторно використовувана **політика** валідації | `mpg = PositiveNumber()` один раз |

## Двигун як деталь, а не як клас машини

```python
from dataclasses import dataclass


class PositiveNumber:                              # дескриптор з розділу про дескриптори
    def __set_name__(self, owner, name):
        self.name, self.storage = name, "_" + name

    def __get__(self, instance, owner):
        return self if instance is None else getattr(instance, self.storage)

    def __set__(self, instance, value):
        if value <= 0:
            raise ValueError(f"{self.name} має бути > 0, отримано {value}")
        setattr(instance, self.storage, value)


@dataclass(frozen=True)
class Engine:                                      # Strategy: двигун — це правило
    kind: str
    factor: float

    def efficiency(self, mpg):
        return round(mpg * self.factor, 2)


GASOLINE, DIESEL = Engine("бензин", 1.0), Engine("дизель", 1.2)
ELECTRIC, HYBRID = Engine("електро", 2.5), Engine("гібрид", 1.7)


class Car:
    mpg = PositiveNumber()
    weight = PositiveNumber()

    def __init__(self, name, mpg, weight, origin, engine):
        self.name, self.mpg, self.weight, self.origin = name, mpg, weight, origin
        self.engine = engine                       # має двигун, а не є двигуном

    def efficiency(self):
        return self.engine.efficiency(self.mpg)


class EuroConsumption:                             # Adapter: mpg → L/100 km
    def __init__(self, car):
        self.car = car

    def liters_per_100km(self):
        return round(235.2 / self.car.efficiency(), 1)


class CarFleet:
    def __init__(self, cars):
        self._cars = list(cars)

    def __iter__(self):                            # Iterator
        return iter(self._cars)

    def where(self, test):                         # лінивий фільтр-генератор
        return (car for car in self if test(car))

    def best(self, key):                           # Strategy через key=
        return max(self, key=key)


fleet = CarFleet([Car("ford torino", 17.0, 3449, "usa", GASOLINE),
                  Car("vw rabbit", 29.0, 1937, "europe", DIESEL),
                  Car("nissan leaf", 30.0, 3300, "japan", ELECTRIC)])
for car in fleet:
    print(car.name, car.efficiency())
print("найефективніша:", fleet.best(key=Car.efficiency).name)

torino = next(fleet.where(lambda c: c.origin == "usa"))
torino.engine = HYBRID                             # переобладнали — той самий об'єкт
print(torino.name, torino.engine.kind, torino.efficiency())
print("L/100 km:", EuroConsumption(torino).liters_per_100km())
print("найважча:", fleet.best(key=lambda c: c.weight).name)
try:
    torino.mpg = -5
except ValueError as error:
    print("ValueError:", error)
```

> 🤔 **Як думаєш:** витрата гібрида рахується через `efficiency()`. Чи треба міняти `EuroConsumption`, коли машині змінять двигун?

```text
ford torino 17.0
vw rabbit 34.8
nissan leaf 75.0
найефективніша: nissan leaf
ford torino гібрид 28.9
L/100 km: 8.1
найважча: ford torino
ValueError: mpg має бути > 0, отримано -5
```

<details markdown="1">
<summary>Перевір себе</summary>

Ні. Адаптер питає машину, а машина питає свій двигун. Тому 8,1 л вийшло саме.

</details>

Перші чотири рядки збігаються з вихідним кодом. Гібрид з'явився одним рядком `HYBRID = Engine("гібрид", 1.7)` — без класу `HybridCar` із завдання 2 лабораторної. Порівняй: у вихідному коді `ford torino` назавжди `GasolineCar`, бо клас об'єкта у звичайному коді не змінюють, — а двигун-стратегію замінюють одним присвоєнням.

```mermaid
classDiagram
    direction LR
    class Car {
        +str name
        +PositiveNumber mpg$
        +PositiveNumber weight$
        +Engine engine
        +efficiency() float
    }
    class Engine {
        <<frozen>>
        +str kind
        +float factor
        +efficiency(mpg) float
    }
    class CarFleet {
        -list _cars
        +__iter__() Iterator
        +where(test) Iterator
        +best(key) Car
    }
    class EuroConsumption {
        -Car car
        +liters_per_100km() float
    }
    class PositiveNumber {
        <<descriptor>>
        +__get__()
        +__set__()
    }
    Car o-- Engine : Strategy
    CarFleet o-- "0..*" Car : Iterator
    EuroConsumption --> Car : Adapter
    Car ..> PositiveNumber : валідація
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>Engine</code> зроблено незмінним (<code>frozen</code>)?</summary>

Один об'єкт `HYBRID` ділять усі гібриди парку. Якби його можна було змінити, правка однієї машини змінила б усі.

</details>

<details markdown="1">
<summary>Навіщо <code>best(key=...)</code>, якщо є <code>max(fleet, key=...)</code>?</summary>

Майже ні для чого: завдяки `__iter__` вбудований `max` теж працює. Метод виправданий, коли в нього додасться правило парку, наприклад «без списаних».

</details>

<details markdown="1">
<summary>Чи був початковий код поганим?</summary>

Ні. Поки двигун не міняють, підкласи читаються легко. Вадою вони стали разом із новою вимогою.

</details>

Спробуй сам: стан авто (на лінії → на ТО → у ремонті → списане) як State; сповіщення диспетчерській і бухгалтерії, коли авто йде на ТО, як Observer; звіт по парку в CSV і в PDF як Strategy-експортери.

**Далі.** Тут рефакторинг умістився в один крок. А коли вимог п'ять і сервіс більший: [доставка крок за кроком](smachno_taxi.md).

**Інша ситуація.** Велосипед передали іншому кур’єрові й замінили акумулятор. Які посилання мають змінитися, а за яким номером знайдеш усі ремонти?

<!-- links -->

## Далі за темою

- **У цій книзі:** [Рефакторинг коду на Python: приклад крок за кроком](smachno_taxi.md) · [Патерн Specification на Python: складні фільтри без повторів](titanic.md)
- **Python Fundamentals:** [Автомобілі як об'єкти](https://nikoriak.dev/python-fundamentals/05_oop/06_cars_lab/) · [Від ручного контролю до автоматичного](https://nikoriak.dev/python-fundamentals/05_oop/08_descriptors_lab/)
- **Документація Python:** [дескриптори](https://docs.python.org/3/howto/descriptor.html)
