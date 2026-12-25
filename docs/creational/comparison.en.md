---
title: "Creational patterns compared: which one to choose"
description: "Factory Method, Abstract Factory, Builder, Prototype or Singleton: how to choose a creational pattern."
---

# Creational patterns compared: which one to choose

| | What it creates | Who decides which class | When it returns the result |
|---|---|---|---|
| **Simple factory** | one product | one function, by its parameter | immediately |
| **Factory Method** | one product | a subclass of the creator | immediately, inside the creator's algorithm |
| **Abstract Factory** | a family of compatible products | the chosen factory | immediately, each product through its own method |
| **Builder** | one complex product | the client, step by step | **only at the end**, in `build()` |
| **Prototype** | a copy of a sample | the sample copies itself | immediately |
| **Singleton** | the same single object | the class itself | immediately, always the same one |

#### Factory Method or Abstract Factory?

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

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method pattern in Python](factory_method.md) · [Builder pattern in Python](builder.md) · [How to choose a design pattern](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
