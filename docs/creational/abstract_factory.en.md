---
title: "Abstract Factory Pattern in Python: Example and UML"
description: "The Abstract Factory pattern in Python: an example with payments and receipts of two banks, UML, code and a shorter version with a dictionary."
---

# Abstract Factory Pattern in Python: Example and UML

**In short.** An abstract factory creates a whole family of objects that must fit each other, for example a payment and a receipt of the same bank. You choose the factory once, and a mix becomes impossible. If there is one object, a factory method or a simple factory is enough.

Payment goes through monobank, and the receipt comes from monobank too. When PrivatBank was added, Anna added a parameter with the name of the bank. She kept the old behaviour with a default value.

```python
def charge(amount, bank="mono"):
    return f"{bank}: charged {amount} UAH"


def receipt(amount, bank="mono"):
    return f"{bank} receipt for {amount} UAH"


print(charge(320, "privat"), "|", receipt(320))
```

```text
privat: charged 320 UAH | mono receipt for 320 UAH
```

> 🤔 **Predict first:** one bank charged the money and another one issued the receipt, and Python did not object. How many times in the code must you remember the name of the bank? How do you make people choose it **once**?

A payment and a receipt make a pair. If you choose them separately, sooner or later the pair falls apart. So let us choose at once the one who creates **the whole pair**.

## One object creates the whole family

```python
class MonoPayment:
    def charge(self, amount):
        return f"mono: charged {amount} UAH"


class MonoReceipt:
    def render(self, amount):
        return f"🐈 monobank receipt for {amount} UAH"


class PrivatPayment:
    def charge(self, amount):
        return f"privat24: charged {amount} UAH"


class PrivatReceipt:
    def render(self, amount):
        return f"PrivatBank receipt for {amount} UAH"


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


def checkout(factory, amount):            # knows nothing about any bank
    payment = factory.create_payment()
    receipt = factory.create_receipt()    # guaranteed to be from the same family
    return f"{payment.charge(amount)} | {receipt.render(amount)}"


print(checkout(MonoFactory(), 175))
print(checkout(PrivatFactory(), 320))
```

> 🤔 **Predict first:** what stops `checkout` from taking a monobank payment and a PrivatBank receipt?

```text
mono: charged 175 UAH | 🐈 monobank receipt for 175 UAH
privat24: charged 320 UAH | PrivatBank receipt for 320 UAH
```

<details markdown="1">
<summary>Check yourself</summary>

The same `factory` creates both objects. To mix the banks you would have to pass two factories, and there is only one parameter.

</details>

An object that creates a set of things that fit together is called an **abstract factory**. The bank is now chosen in one line, and after that there is nowhere to make a mistake.

## Shorter, when the family is simple

Classes with one method are often unnecessary in Python. A dictionary in which every bank has a ready pair of functions gives the same guarantee:

```python
BANKS = {
    "mono": {"charge": lambda a: f"mono: charged {a} UAH",
             "receipt": lambda a: f"monobank receipt for {a} UAH"},
    "privat": {"charge": lambda a: f"privat24: charged {a} UAH",
               "receipt": lambda a: f"PrivatBank receipt for {a} UAH"},
}


# the bank is chosen once
def pay(bank, amount):
    return f"{bank['charge'](amount)} | {bank['receipt'](amount)}"


print(pay(BANKS["privat"], 320))
```

```text
privat24: charged 320 UAH | PrivatBank receipt for 320 UAH
```

## Abstract Factory: roles and diagram

| Card | |
|---|---|
| **Intent** | Create **families** of related objects that must fit together |
| **Task in "Smachno + Taxi"** | Payment providers: for monobank you need *both* a payment *and* a receipt from monobank; mixing a mono payment with a PrivatBank receipt is a mistake |
| **Participants** | `AbstractFactory` (the interface: `create_payment`, `create_receipt`); `ConcreteFactory` (MonoFactory, PrivatFactory); `AbstractProduct` ×2; a `ConcreteProduct` for each family |
| **When to use it** | there are several "sets", and objects from different sets must not be mixed (providers, UI themes, databases) |
| **When not to use it** | there is only one product: use Factory Method or a simple factory |
| **The Pythonic way** | the factory can be a module or a dictionary of functions: `PROVIDERS["mono"]["payment"]()` |

**The canonical GoF structure**, with the roles named as in the books:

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

**In "Smachno + Taxi":**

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

## Check your understanding

<details markdown="1">
<summary>A third bank appears. Does <code>checkout</code> change?</summary>

No. You need two new products and one factory with the same methods.

</details>

<details markdown="1">
<summary>Now every bank must also support refunds. What changes?</summary>

Every factory: each one needs `create_refund`. A new family is easy to add, and a new kind of product is expensive. This is the main price of the pattern.

</details>

<details markdown="1">
<summary>How does it differ from Factory Method?</summary>

Factory Method creates one product and chooses it through inheritance. An abstract factory is a separate object that creates a whole set.

</details>

**Change one requirement.** Olena wants to pay through monobank and get the receipt by e-mail from "Smachno" itself. Is this a new family, or a reason to split the pair?

**What comes next.** A factory returns the object at once. And if it is put together piece by piece while the customer chooses dishes: [builder](builder.md).

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method Pattern in Python: Example and UML](factory_method.md) · [Builder Pattern in Python: Example, UML and dataclass](builder.md) · [Factory Method vs Abstract Factory vs Builder in Python](comparison.md)
- **Python Fundamentals:** [Function factory — configure a discount](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_factory/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/abstract-factory)
