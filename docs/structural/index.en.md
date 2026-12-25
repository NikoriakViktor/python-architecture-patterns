---
title: "Structural patterns in Python"
description: "The seven structural design patterns in Python: Adapter, Bridge, Composite, Decorator, Facade, Flyweight and Proxy, and when to use each."
---

# Structural patterns in Python

**The shared idea:** how to combine classes and objects into a larger structure so that its parts can be replaced and recombined. Almost all structural patterns are a **wrapper** or a **composition**: one object holds another and forwards calls to it. The difference is *why* you wrap.

| Pattern | In one sentence |
|---|---|
| [Adapter pattern in Python](adapter.md) | The Adapter pattern in Python: connect someone else's interface without changing your code. UML, an example and a wrapper function. |
| [Bridge pattern in Python](bridge.md) | The Bridge pattern in Python: two independent directions of change without an explosion of subclasses. UML, code and composition. |
| [Composite pattern in Python](composite.md) | The Composite pattern in Python: a part-whole tree in which one object and a group share the same interface. |
| [Decorator pattern in Python](decorator.md) | The Decorator pattern in Python: add behaviour with wrappers, why their order matters and how it differs from the @decorator syntax. |
| [Facade pattern in Python](facade.md) | The Facade pattern in Python: one simple entrance to a complex subsystem. UML, an example and the line between a facade and a god object. |
| [Flyweight pattern in Python](flyweight.md) | The Flyweight pattern in Python: shared state for many objects, less memory, cache and __slots__. |
| [Proxy pattern in Python](proxy.md) | The Proxy pattern in Python: caching, access rights and lazy creation in front of the real object. |
| [Adapter vs Decorator vs Proxy vs Facade](comparison.md) | How wrappers that look alike differ: Adapter, Decorator, Proxy, Facade and Bridge, with a table for choosing. |

<!-- links -->

## Related pages and links

- **In this book:** [Adapter pattern in Python](adapter.md) · [Decorator pattern in Python](decorator.md) · [Adapter vs Decorator vs Proxy vs Facade](comparison.md)
- **Python Fundamentals:** [Composition — combine delivery and discounts](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_composition/)
