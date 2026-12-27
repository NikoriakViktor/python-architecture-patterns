---
title: "Патерн Абстрактна фабрика (Abstract Factory) на Python"
description: "Патерн Абстрактна фабрика (Abstract Factory) на Python: приклад з оплатою і чеками двох банків, UML, код і коротша версія зі словником."
---

# Патерн Абстрактна фабрика (Abstract Factory) на Python

**Коротко.** Абстрактна фабрика створює цілу родину об'єктів, які мають підходити один до одного, наприклад оплату й чек одного банку. Обираєш фабрику один раз, і мішанина стає неможливою. Якщо об'єкт один, вистачить фабричного методу або простої фабрики.

Оплата йде через monobank, і чек теж від monobank. Коли додали ПриватБанк, Анна дописала параметр із назвою банку. Стару поведінку вона зберегла значенням за замовчуванням.

```python
def charge(amount, bank="mono"):
    return f"{bank}: списано {amount} грн"


def receipt(amount, bank="mono"):
    return f"чек {bank} на {amount} грн"


print(charge(320, "privat"), "|", receipt(320))
```

```text
privat: списано 320 грн | чек mono на 320 грн
```

> 🤔 **Як думаєш:** гроші списав один банк, а чек видав інший, і Python не заперечив. Скільки разів у коді треба не забути назву банку? Як зробити, щоб її обирали **один раз**?

Платіж і чек утворюють пару. Якщо обирати їх окремо, рано чи пізно пара розпадеться. Тож оберемо відразу того, хто створює **всю пару**.

## Один об'єкт створює всю родину

```python
class MonoPayment:
    def charge(self, amount):
        return f"mono: списано {amount} грн"


class MonoReceipt:
    def render(self, amount):
        return f"🐈 чек monobank на {amount} грн"


class PrivatPayment:
    def charge(self, amount):
        return f"privat24: списано {amount} грн"


class PrivatReceipt:
    def render(self, amount):
        return f"чек ПриватБанку на {amount} грн"


class MonoFactory:
    def create_payment(self):
        return MonoPayment()

    def create_receipt(self):
        return MonoReceipt()


class PrivatFactory:
    def create_payment(self):
        return PrivatPayment()

    def create_receipt(self):
        return PrivatReceipt()


def checkout(factory, amount):            # не знає жодного банку
    payment = factory.create_payment()
    receipt = factory.create_receipt()    # гарантовано з тієї самої родини
    return f"{payment.charge(amount)} | {receipt.render(amount)}"


print(checkout(MonoFactory(), 175))
print(checkout(PrivatFactory(), 320))
```

> 🤔 **Як думаєш:** що заважає функції `checkout` взяти платіж monobank, а чек ПриватБанку?

```text
mono: списано 175 грн | 🐈 чек monobank на 175 грн
privat24: списано 320 грн | чек ПриватБанку на 320 грн
```

<details markdown="1">
<summary>Перевір себе</summary>

Обидва об'єкти створює та сама `factory`. Щоб змішати банки, довелося б передати дві фабрики, а параметр лише один.

</details>

Об'єкт, який створює набір речей, що пасують одна одній, зветься **абстрактною фабрикою**. Банк тепер обирають в одному рядку, а далі помилитися ніде.

## Коротше, коли родина проста

Класи з одним методом у Python часто зайві. Ту саму гарантію дає словник, де кожному банку відповідає готова пара функцій:

```python
BANKS = {
    "mono": {"charge": lambda a: f"mono: списано {a} грн",
             "receipt": lambda a: f"чек monobank на {a} грн"},
    "privat": {"charge": lambda a: f"privat24: списано {a} грн",
               "receipt": lambda a: f"чек ПриватБанку на {a} грн"},
}


# банк обрано один раз
def pay(bank, amount):
    return f"{bank['charge'](amount)} | {bank['receipt'](amount)}"


print(pay(BANKS["privat"], 320))
```

```text
privat24: списано 320 грн | чек ПриватБанку на 320 грн
```

## Абстрактна фабрика: ролі й схема

| Картка | |
|---|---|
| **Намір** | Створювати **родини** пов'язаних об'єктів, які мають підходити один до одного |
| **Задача в «Смачно + Таксі»** | Платіжні провайдери: для monobank потрібні *і* платіж, *і* чек саме monobank; змішати платіж mono з чеком Приват — помилка |
| **Учасники** | `AbstractFactory` (інтерфейс: `create_payment`, `create_receipt`); `ConcreteFactory` (MonoFactory, PrivatFactory); `AbstractProduct` ×2; `ConcreteProduct` для кожної родини |
| **Коли брати** | є кілька «наборів», і об'єкти з різних наборів не можна змішувати (провайдери, теми UI, бази даних) |
| **Коли не брати** | продукт один — це Factory Method або проста фабрика |
| **Пітонічно** | фабрика може бути модулем чи словником функцій: `PROVIDERS["mono"]["payment"]()` |

**Канонічна структура GoF** — ролі, як їх називають у книгах:

```mermaid
classDiagram
    class Client
    class AbstractFactory {
        <<interface>>
        +create_product_a() AbstractProductA
        +create_product_b() AbstractProductB
    }
    class AbstractProductA {
        <<interface>>
    }
    class AbstractProductB {
        <<interface>>
    }
    Client ..> AbstractFactory
    Client ..> AbstractProductA
    Client ..> AbstractProductB
    AbstractFactory <|.. ConcreteFactory1
    AbstractFactory <|.. ConcreteFactory2
    AbstractProductA <|.. ProductA1
    AbstractProductA <|.. ProductA2
    AbstractProductB <|.. ProductB1
    AbstractProductB <|.. ProductB2
    ConcreteFactory1 ..> ProductA1
    ConcreteFactory1 ..> ProductB1
    ConcreteFactory2 ..> ProductA2
    ConcreteFactory2 ..> ProductB2
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    class ProviderFactory {
        <<interface>>
        +create_payment() Payment
        +create_receipt() Receipt
    }
    class MonoFactory
    class PrivatFactory
    class Payment {
        <<interface>>
        +charge(amount) str
    }
    class Receipt {
        <<interface>>
        +render(amount) str
    }
    ProviderFactory <|.. MonoFactory
    ProviderFactory <|.. PrivatFactory
    Payment <|.. MonoPayment
    Payment <|.. PrivatPayment
    Receipt <|.. MonoReceipt
    Receipt <|.. PrivatReceipt
    MonoFactory ..> MonoPayment
    MonoFactory ..> MonoReceipt
    PrivatFactory ..> PrivatPayment
    PrivatFactory ..> PrivatReceipt
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>З'явився третій банк. Чи зміниться <code>checkout</code>?</summary>

Ні. Потрібні два нові продукти й одна фабрика з тими самими методами.

</details>

<details markdown="1">
<summary>Тепер кожен банк мусить уміти ще й повернення коштів. Що змінюється?</summary>

Усі фабрики: кожній потрібен `create_refund`. Додати нову родину легко, а новий вид продукту дорого. Це головна ціна патерну.

</details>

<details markdown="1">
<summary>Чим це відрізняється від фабричного методу?</summary>

Фабричний метод створює один продукт і вибирає його наслідуванням. Абстрактна фабрика — окремий об'єкт, який створює цілий набір.

</details>

**Зміни одну вимогу.** Олена хоче заплатити через monobank, а чек отримати на пошту від самого «Смачно». Чи це нова родина, чи привід роз'єднати пару?

**Далі.** Фабрика віддає об'єкт одразу. А якщо його складають частинами, поки клієнт обирає страви: [будівельник](builder.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Фабричний метод (Factory Method) на Python: приклад](factory_method.md) · [Патерн Будівельник (Builder) на Python: приклад і UML](builder.md) · [Factory Method чи Abstract Factory: порівняння на Python](comparison.md)
- **Python Fundamentals:** [Патерн 2: Function Factory (Фабрика функцій)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_factory/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/abstract-factory)
