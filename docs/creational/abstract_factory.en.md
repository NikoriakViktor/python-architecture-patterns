---
title: "Abstract Factory Pattern in Python: Example and UML"
description: "The Abstract Factory pattern in Python: an example with payments and receipts of two banks, UML, code and a shorter version with a dictionary."
---

# Abstract Factory Pattern in Python: Example and UML

## Thursday. Both checks are green { #b7 }

Half a sheet of paper lay on Anna’s desk with B7 in large letters. She was already reaching for her phone to call Taras.

“[The box went out yesterday](factory_method.md#partner),” Solomiia said. “I kept a copy. Can I write on the back?”

Marta Petrivna had asked them to find out whether two warehouses could exchange labels. They drew up two imaginary warehouse layouts for the trial. Both had aisles seven and twelve, with twenty shelves in each.

“Give me a shelf address. Any one,” Solomiia said.

“Aisle seven, shelf twelve.”

She wrote **7/12** on the back of B7.

“Here’s a label from the north warehouse. And here’s what the scanner at the south warehouse would make of it.”

The screen said “Aisle 12. Shelf 7”.

“The reader’s broken,” Anna said. “Hang on, though. The agent checked both parts.”

She opened the results. For aisle seven, shelf twelve, the north printer produced `7/12`. Exactly as in the sample. The south reader took `7/12` and returned aisle twelve, shelf seven. That matched its sample too.

“I’ll swap the numbers in the reader.”

“What about their own labels?”

Anna wrote `12/7` in the margin. She crossed out her change. She tried swapping the numbers at the printing end. Now the north sample failed.

“I can’t even send the work back to anyone. Both did exactly what I asked. And Taras would be halfway across the warehouse looking for our box.”

> Cover the warehouse names. Can you tell where to go from “7/12” alone? What question did both checks leave out?

Solomiia took two bunches of keys out of a drawer and set them in front of Anna.

“You opened the storeroom last Friday. Which key?”

“The one with the white thread.”

“I tried the blue one yesterday. Turns beautifully.”

“In its own lock,” Anna said.

She took two paper clips off the sheet. Under one she put the north print sample and the instructions for the north reader. Under the other went the southern pair.

“I asked ‘Does it work?’ twice. I should’ve asked ‘What does it work with?’ too. Say someone at the south warehouse receives our label. Which instructions do you give them?”

Solomiia reached for the southern pair. She stopped.

“Who printed it?”

“There! That’s what we need to know. It doesn’t matter where the scanner is. If it can read both formats, I’ll set it up to follow the rules of whoever printed the label.”

Anna drew a rectangle around each pair.

“Yesterday I asked for a label. Today I’ll choose a format once and ask it for two things. Something to print with and something to read with.”

This is **Abstract Factory**. Both factories can create a label and a reader. Each matches them according to its own convention for ordering the numbers. The code using them knows only the two methods they share.

### Where will this label send you?

In this exercise the software reader is configurable. The warehouses are fictional. At input and output the pair always means **(aisle, shelf)**. On paper the order depends on the format. Predict all three lines before running the example. Why won’t Python raise an error on the third?

```python
class Label:
    def __init__(self, shelf_first):
        self.shelf_first = shelf_first

    def encode(self, aisle, shelf):
        if self.shelf_first:
            return f"{shelf}/{aisle}"
        return f"{aisle}/{shelf}"


class Reader:
    def __init__(self, shelf_first):
        self.shelf_first = shelf_first

    def decode(self, code):
        x, y = map(int, code.split("/"))
        return (y, x) if self.shelf_first else (x, y)


class North:
    def create_label(self):
        return Label(shelf_first=False)

    def create_reader(self):
        return Reader(shelf_first=False)


class South:
    def create_label(self):
        return Label(shelf_first=True)

    def create_reader(self):
        return Reader(shelf_first=True)


def check_route(factory, aisle, shelf):
    label = factory.create_label()
    reader = factory.create_reader()
    code = label.encode(aisle, shelf)
    return code, reader.decode(code)


for factory, expected in [(North(), "7/12"), (South(), "12/7")]:
    code, location = check_route(factory, 7, 12)
    assert code == expected
    assert location == (7, 12)
    print(code, location)

wrong = South().create_reader()
print(wrong.decode("7/12"))
```

```text
7/12 (7, 12)
12/7 (7, 12)
(12, 7)
```

“Now give the agent aisle seven, shelf seven,” Anna said.

“Even the wrong reader gets it right!”

“Another green check I’d have been happy with yesterday.”

**Break one factory.** In `South.create_reader`, change `True` to `False`. Which assertion stops the program? Now make the same change in `South.create_label`. The parts understand each other again. Why do we still need the warehouse’s sample `12/7`?

<details markdown="1">
<summary>What Anna noticed</summary>

One substitution corrupts the address we recover. Two matching substitutions can return the right address while printing the wrong format for the warehouse. That’s why we check both the text against an independent sample and the decoded address. A single factory reduces the number of places where parts can get mixed up. The factory itself can still be wrong.

</details>

Marta Petrivna came back with two sheets of paper.

“I’ve got an unmarked envelope. Inside is your ‘7/12’. Where do I go?”

Anna laid the sheets side by side.

“Nowhere yet. Let’s find out who printed it. I’d put a format identifier on new labels too. Without that or a known source, we’re guessing.”

### Do we always need a family?

“What about the tea and the map from [Tuesday’s lunch](../foundations/four_questions.md#composition)?” Solomiia already had a third paper clip ready.

“Taras takes a map without tea. You take tea without a map. Give me back the clip.”

**Try some other settings.**

- A photo shop offers two print sizes and two frames with matching slots. What do you choose once? Does that choice determine the colour of the frame?
- One gauge records water levels in centimetres, another in metres. Both sent the number `125`. What does the reader need to know? How would you test it with a known level of 1.25 m?
- On Monday the photo shop offered just one size. Would you have built two factories then?

<details markdown="1">
<summary>Check your choices</summary>

The print size must match the frame opening. Colour is independent. For the same physical level, test that 125 cm and 1.25 m both yield 1.25 m after conversion. A bare 125 is ambiguous. A single fixed size can be handled by constructing the parts directly.

</details>

For two ways of ordering numbers, a function returning a matched pair would suffice. The classes here make the roles visible. Add a third format and you can leave the existing factories alone. Require a third product such as a format validator and every factory needs to change.

## From Anna’s old notebook. Whose receipt is this?

In this exercise each fictional provider issues its own confirmation. Bank names are labels in a teaching example. The code only builds strings. No money changes hands.

The second function has a convenient default. Predict whose name will be on the receipt before running it.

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
    receipt = factory.create_receipt()    # same factory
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

`checkout` receives one factory. Check that its two methods really do return products from the same provider. Try returning `MonoReceipt()` in `PrivatFactory` and see if Python notices.

</details>

The caller selects the provider once. Each concrete factory is responsible for matching its products.

## Shorter, when the family is simple

Classes with one method are often unnecessary in Python. A dictionary of ready-made pairs of functions illustrates the same choice of family without constructing new product objects.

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

Factory Method lets a subclass customise a creation step. Abstract Factory groups the creation of compatible products. It can itself use factory methods.

</details>

**Change one requirement.** Olena wants to pay through monobank and get the receipt by e-mail from "Smachno" itself. Is this a new family, or a reason to split the pair?

**What comes next.** A factory returns the object at once. And if it is put together piece by piece while the customer chooses dishes: [builder](builder.md).

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method Pattern in Python: Example and UML](factory_method.md) · [Builder Pattern in Python: Example, UML and dataclass](builder.md) · [Factory Method vs Abstract Factory vs Builder in Python](comparison.md)
- **Python Fundamentals:** [Function factory — configure a discount](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_factory/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/abstract-factory)
