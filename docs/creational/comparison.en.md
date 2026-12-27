---
title: "Factory Method vs Abstract Factory vs Builder in Python"
description: "How Factory Method differs from Abstract Factory, Builder, Prototype and Singleton: one Python example that grows together with the requirements."
---

# Factory Method vs Abstract Factory vs Builder in Python

**In short.** A factory method creates one object, and a subclass makes the choice. An abstract factory creates a family of compatible objects and is passed in ready. A builder assembles one object from parts, a prototype copies, a singleton does not let you create a second one. If you only need “name → class”, a dictionary is enough.

Anna has read five chapters and asks: "I need to create a transport for a delivery. Which pattern do I take?" Maksym answers with a question: "And what exactly will change tomorrow?" Without it, any choice is a guess.

## One example that grows: from a function to Abstract Factory

"Smachno" creates transport for deliveries, and the requirements arrive one at a time.

**Requirement 1: create transport by name.** A dictionary is enough, and this is a simple factory.

```python
class Bike:
    speed = 15


class Car:
    speed = 40


TRANSPORT = {"bike": Bike, "car": Car}


def create_transport(kind):
    return TRANSPORT[kind]()


print(create_transport("bike").speed)
```

```text
15
```

**Requirement 2: the delivery plan is the same, the transport differs.** The algorithm lives in the base class, and a subclass overrides the creation. This is Factory Method.

```python
class Delivery:
    def create_transport(self):
        raise NotImplementedError

    def plan(self, km):
        return round(km / self.create_transport().speed * 60)       # the shared algorithm


class BikeDelivery(Delivery):
    def create_transport(self):
        return Bike()


class CarDelivery(Delivery):
    def create_transport(self):
        return Car()


print(BikeDelivery().plan(5), CarDelivery().plan(5))
```

```text
20 8
```

> 🤔 **Predict first:** now each kind of transport also needs a bag: a backpack for a bike, a box for a car. What breaks if two separate functions create them?

**Requirement 3: the products must match each other.** Two separate functions allow a bike together with a box. One factory per family does not: this is Abstract Factory.

```python
class BikeKit:
    def transport(self):
        return Bike()

    def bag(self):
        return "backpack"


class CarKit:
    def transport(self):
        return Car()

    def bag(self):
        return "box"


def equip(kit):                                 # the client receives a ready factory
    return type(kit.transport()).__name__, kit.bag()


print(equip(BikeKit()), equip(CarKit()))
```

```text
('Bike', 'backpack') ('Car', 'box')
```

## How they differ

Now the table briefly repeats what has just happened in the code and adds the other patterns:

| | What it creates | Who decides which class | When it returns the result |
|---|---|---|---|
| **Simple factory** | one product | one function, by its parameter | immediately |
| **Factory Method** | one product | a subclass of the creator | immediately, inside the creator's algorithm |
| **Abstract Factory** | a family of compatible products | the chosen factory | immediately, each product through its own method |
| **Builder** | one complex product | the client, step by step | **only at the end**, in `build()` |
| **Prototype** | a copy of a sample | the sample copies itself | immediately |
| **Singleton** | the same single object | the class itself | immediately, always the same one |

## Factory Method or Abstract Factory?

These two are confused most often. They differ in focus and in mechanism:

| Criterion | Factory Method | Abstract Factory |
|---|---|---|
| **What it creates** | **one** product | a **family** of compatible products |
| **Mechanism** | **inheritance**: a subclass of the creator overrides a method | **composition**: a factory object is passed to the client |
| **GoF classification** | a **class** pattern | an **object** pattern |
| **Factory interface** | one creation method | one method for each kind of product |
| **Where the other logic lives** | the creator contains a business algorithm (`plan()`) that uses the product | the factory only creates; the logic is in the client (`checkout()`) |
| **Easy to add** | a new product: a new subclass of the creator | a new **family**: a new factory |
| **Hard to add** | — | a new **kind** of product: the interface and all the factories change |

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph FM ["Factory Method: inheritance"]
        direction TB
        D["Delivery.plan()"] -- "self.create_transport()" --> BD["BikeDelivery<br>overrode the method"]
    end
    subgraph AF ["Abstract Factory: composition"]
        direction TB
        CH["checkout(factory)"] -- "factory.create_payment()<br>factory.create_receipt()" --> MF["MonoFactory<br>the object passed in"]
    end
    FM ~~~ AF

    class D,CH step
    class BD,MF success
```

The patterns do not exclude each other: most often the methods of an abstract factory **are** factory methods in its subclasses (less often, they clone prototypes).

In real projects the design often evolves like this: **simple factory → Factory Method** (when a shared algorithm appears) **→ Abstract Factory** (when there are several products and they must fit together). An Abstract Factory is often implemented with factory methods, and the factories themselves are often singletons.

## When Python does not need the pattern

Classes in Python are objects themselves and can be passed as an argument. That is why Factory Method often shrinks to a parameter:

```python
def plan(km, transport):                        # pass the class itself
    return round(km / transport().speed * 60)


print(plan(5, Bike), plan(5, Car))
```

```text
20 8
```

| Pattern | What often replaces it in Python | When the pattern is still needed |
|---|---|---|
| Factory Method | a class or a function as a parameter | a base class already exists and others extend it |
| Abstract Factory | a dictionary or a module of functions | there are several families that must not be mixed |
| Builder | a `dataclass` with keyword arguments | the object is assembled gradually and becomes complete only at the end |
| Prototype | `copy.deepcopy`, `dataclasses.replace` | copying has rules of its own |
| Singleton | a module, or one object created at startup | almost never |

## Check your understanding

<details markdown="1">
<summary>How does Abstract Factory differ from several factory functions side by side?</summary>

It guarantees that the products match. Having chosen a factory, the client gets the whole family and cannot take a bike with a box.

</details>

<details markdown="1">
<summary>There is one product and no shared algorithm. Which pattern should you take?</summary>

A simple factory: a dictionary or a function. Factory Method pays off when there is a shared algorithm into which the creation is inserted.

</details>

<details markdown="1">
<summary>An object is being put together for five minutes while the customer chooses. Why does a factory not help here?</summary>

A factory returns the result at once. While the parts are being gathered, somebody has to hold them and check them at the end, and that is a builder.

</details>

**Change one requirement.** A drone, which needs no bag, joins the bicycle and the car. Which of the three versions accepts it without extra code?

**What comes next.** The objects are created. Now let us connect them so that they fit together: [structural patterns](../structural/index.md).

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method Pattern in Python: Example and UML](factory_method.md) · [Builder Pattern in Python: Example, UML and dataclass](builder.md) · [Which Design Pattern to Use: a Table from Problem to Pattern](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
