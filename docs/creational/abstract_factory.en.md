---
title: "Abstract Factory pattern in Python"
description: "The Abstract Factory pattern in Python: create matching sets of objects, with a UML diagram, code and a shorter version."
---

# Abstract Factory pattern in Python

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

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method pattern in Python](factory_method.md) · [Builder pattern in Python](builder.md) · [Creational patterns compared: which one to choose](comparison.md)
- **Python Fundamentals:** [Function factory — configure a discount](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_factory/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/abstract-factory)
