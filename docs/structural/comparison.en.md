---
title: "Adapter vs Decorator vs Proxy vs Facade in Python"
description: "How Adapter, Decorator, Proxy and Facade differ: four wrappers around one object in Python, a table, a decision scheme and a simple rule."
---

# Adapter vs Decorator vs Proxy vs Facade in Python

**In short.** Look at the interface and the purpose. An adapter changes the interface. A decorator keeps it and adds behavior. A proxy keeps it and decides whether to let a call through. A facade gives a new simple interface to several objects at once.

In a code review Anna writes: "This is a decorator." Maksym answers: "No, it is a proxy." Both are looking at the same class: it holds another object and calls its method. Who is right?

> 🤔 **Predict first:** the shape really is the same. What do you have to look at to tell them apart?

## Four wrappers around one kitchen

Take one object and wrap it four times. Look not at the shape but at what the method `cook` does.

```python
class Kitchen:
    def cook(self, dish):
        return f"{dish}: ready"


class OldOven:                                  # someone else's class with a different interface
    def start(self, code, minutes):
        return f"#{code}, {minutes} min"


class OvenAdapter:
    """Adapter: translates the call into another language."""
    CODES = {"croissant": (7, 12)}

    def __init__(self, oven):
        self.oven = oven

    def cook(self, dish):
        return self.oven.start(*self.CODES[dish])


class WithGift:
    """Decorator: always calls the kitchen and adds its own part."""
    def __init__(self, inner):
        self.inner = inner

    def cook(self, dish):
        return self.inner.cook(dish) + " + cookie"


class OpenHours:
    """Proxy: decides whether the call reaches the kitchen."""
    def __init__(self, inner, is_open):
        self.inner, self.is_open = inner, is_open

    def cook(self, dish):
        return self.inner.cook(dish) if self.is_open else "closed"


class Counter:
    """Facade: one simple method instead of several objects."""
    def __init__(self, kitchen, oven):
        self.kitchen, self.oven = kitchen, oven

    def breakfast(self):
        return [self.kitchen.cook("latte"), self.oven.cook("croissant")]


kitchen, oven = Kitchen(), OvenAdapter(OldOven())
print("Adapter:  ", oven.cook("croissant"))
print("Decorator:", WithGift(kitchen).cook("latte"))
print("Proxy:    ", OpenHours(kitchen, is_open=False).cook("latte"))
print("Facade:   ", Counter(kitchen, oven).breakfast())
```

```text
Adapter:   #7, 12 min
Decorator: latte: ready + cookie
Proxy:     closed
Facade:    ['latte: ready', '#7, 12 min']
```

## The whole difference in one table

Adapter, Decorator, Proxy and Facade have the same shape: an object holds another one and forwards calls. What makes them different is their **purpose**:

| Pattern | Interface of the wrapper | Why wrap | How many objects inside | Who creates the inner object |
|---|---|---|---|---|
| **Adapter** | **different** from the wrapped object's | to make incompatible interfaces work together | one | usually passed in from outside |
| **Decorator** | **the same** | to **add** behavior; wrappers form a chain | one (in a chain, one in each) | the client, at run time |
| **Proxy** | **the same** | to **control access**: cache, permissions, laziness | one | often the proxy itself |
| **Facade** | **new and simpler** | to hide complexity | **many** (a subsystem) | the facade itself |
| **Bridge** | — | to separate two axes of change | one (the implementation) | passed in from outside |
| **Composite** | the same as the children's | to work with a tree in a uniform way | many (the children) | the client builds the tree |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q1{"wrapping<br>several classes?"}
    Q2{"does the interface<br>change?"}
    Q3{"adding behavior<br>or controlling access?"}
    FA["Facade"]
    AD["Adapter"]
    DE["Decorator"]
    PR["Proxy"]
    Q1 -- yes --> FA
    Q1 -- no --> Q2
    Q2 -- yes --> AD
    Q2 -- no --> Q3
    Q3 -- adding --> DE
    Q3 -- controlling --> PR

    class Q1,Q2,Q3 decision
    class FA,AD,DE,PR success
```

## Decorator or Proxy: can the wrapper refuse

This pair is confused most often, because both keep the same interface.

> 🤔 **Predict first:** the two wrappers can be nested in each other. Will the customer get a cookie when the cafe is closed? Does it depend on the order?

```python
print(OpenHours(WithGift(kitchen), is_open=False).cook("latte"))
print(WithGift(OpenHours(kitchen, is_open=False)).cook("latte"))
```

```text
closed
closed + cookie
```

It does. In the second line the decorator honestly added a cookie to a refusal. That is why a wrapper that decides whether to let the call through usually goes on the outside.

A short rule: **a Decorator adds to the result, a Proxy controls access to the object**. A cache, a permission check and lazy creation are Proxy even when Python writes them with `@`. The `@decorator` syntax and the Decorator pattern are different things; see the [chapter on Decorator](decorator.md).

## Adapter or Facade

Both give a new interface. Adapter does so because the client **already expects** the method `cook`, and the oven has only `start`. Facade itself invents the convenient method `breakfast`, which nobody required. Ask where the interface came from: if the client requires it, it is Adapter; if it was invented for convenience, it is Facade.

## Adapter or Bridge

Adapter appears **afterwards**: two ready classes do not fit together. Bridge is planned **in advance**, when you can see two axes of change, for example the kind of message and the delivery channel. More in the chapter [Bridge](bridge.md).

## Check your understanding

<details markdown="1">
<summary>A wrapper counts how many times the kitchen was called and always passes the call on. What is it?</summary>

Decorator: the interface is the same, the call always goes through, and only a counter was added. If it refused after the tenth call, it would be a Proxy.

</details>

<details markdown="1">
<summary>You wrap a payment library so that your code calls your own method <code>pay</code>. Adapter or Facade?</summary>

If the interface `pay` is already defined in your application and other payment systems have it too, it is Adapter. If you only hid five library calls behind one, it is Facade.

</details>

<details markdown="1">
<summary>Anna and Maksym were arguing about a class that repeats a request when the network does not answer. Who was right?</summary>

Anna. The call always reaches the real object, and the wrapper only adds behaviour. If the class could decide not to call it at all, Maksym would be right.

</details>

**Change one requirement.** The wrapper `WithGift` must give a cookie only before 11:00. Is it still a decorator, or already a proxy?

**What comes next.** The objects are created and put together. It remains to agree who does what and who tells whom: [behavioral patterns](../behavioral/index.md).

<!-- links -->

## Related pages and links

- **In this book:** [Adapter Pattern in Python: Example and UML](adapter.md) · [Decorator Pattern in Python: Example and @decorator](decorator.md) · [Proxy Pattern in Python: Cache and Access Control Example](proxy.md) · [Which Design Pattern to Use: a Table from Problem to Pattern](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Decorator — record a successful quote](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_decorator/)
