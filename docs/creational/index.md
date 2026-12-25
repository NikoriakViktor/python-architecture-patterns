---
title: "Породжувальні патерни і проста фабрика"
description: "Породжувальні патерни в Python: що вони вирішують, з чого почати і як працює проста фабрика зі словником."
---

# Породжувальні патерни і проста фабрика

**Спільна ідея:** код, що *використовує* об'єкт, не має знати, *як* і *якого саме класу* цей об'єкт створюється. Тоді новий клас додається в одному місці, а не в кожному `if` по всьому проєкту.

Почнімо з проблеми, яку розв'язують усі п'ять. Диспетчерська обирає транспорт для доставки:

```python
def deliver(order_km):
    if order_km <= 3:
        transport = "велосипед"
    elif order_km <= 15:
        transport = "авто"
    else:
        transport = "вантажівка"
    return f"{order_km} км: {transport}"


print(deliver(2), "|", deliver(9))
```

```text
2 км: велосипед | 9 км: авто
```

Поки такий `if` один, усе гаразд. Коли той самий вибір повторюється в розрахунку ціни, у звіті, у сповіщенні — кожен новий вид транспорту вимагає правок у всіх цих місцях. Породжувальні патерни збирають створення в одне місце.

## Ідіома: проста фабрика (Simple Factory)

Це не патерн GoF, а найпоширеніший перший крок: **одна функція, яка знає, що створити**. Head First починає саме з неї.

```python
class Bike:
    speed = 15

    def describe(self):
        return f"велосипед, {self.speed} км/год"


class Car:
    speed = 40

    def describe(self):
        return f"авто, {self.speed} км/год"


TRANSPORTS = {"bike": Bike, "car": Car}       # реєстр: назва → клас


def make_transport(kind):                     # проста фабрика
    try:
        return TRANSPORTS[kind]()
    except KeyError:
        raise ValueError(f"невідомий транспорт: {kind}") from None


print(make_transport("bike").describe())
print(make_transport("car").describe())
```

```text
велосипед, 15 км/год
авто, 40 км/год
```

Новий транспорт — один рядок у словнику. У Python проста фабрика зі словником-реєстром закриває більшість задач, для яких у Java пишуть Factory Method.

<!-- links -->

## Далі за темою

- **У цій книзі:** [Фабричний метод (Factory Method) на Python](factory_method.md) · [Абстрактна фабрика (Abstract Factory) на Python](abstract_factory.md) · [Порівняння породжувальних патернів](comparison.md)
- **Python Fundamentals:** [Патерн 2: Function Factory (Фабрика функцій)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_factory/)
