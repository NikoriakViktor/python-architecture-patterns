---
title: "Structural Design Patterns in Python: Which One to Use"
description: "The seven structural design patterns in Python: Adapter, Bridge, Composite, Decorator, Facade, Flyweight and Proxy. What problem each one solves."
---

# Structural Design Patterns in Python: Which One to Use

**In short.** Structural patterns show how to put classes and objects together into a larger structure and not break it when parts change. Almost all of them rest on one technique: an object keeps another object and passes the work to it. Choose by the problem in the table below.

Every class in "Smachno" works. It becomes awkward when you have to connect them: the map returns metres and we expect kilometres; the bot and the site repeat the same steps; there are so many surcharges that every combination has its own class.

**The shared idea:** how to combine classes and objects into a larger structure so that its parts can be replaced and recombined. Almost all structural patterns are a **wrapper** or a **composition**: one object holds another and forwards calls to it. The difference is *why* you wrap.

Find your pain in the table, and you will learn the name afterwards:

| What hurts | Pattern |
|---|---|
| Somebody else's service has different method names and units, and `if`s have spread all over the code | [Adapter](adapter.md) |
| Classes multiply: kinds of notifications × delivery channels | [Bridge](bridge.md) |
| The data is nested, like a menu with sections, and the function breaks on a new level | [Composite](composite.md) |
| There are many surcharges, they are combined in different ways, and the order affects the price | [Decorator](decorator.md) |
| The site, the bot and the app repeat the same five steps, and somebody forgets one | [Facade](facade.md) |
| A hundred thousand objects, and almost all of them are the same | [Flyweight](flyweight.md) |
| The real object is slow, expensive or not open to everybody | [Proxy](proxy.md) |
| The wrappers look alike, and it is not clear which one is yours | [Wrappers compared](comparison.md) |

## Check your understanding

<details markdown="1">
<summary>Why do almost all of these patterns hold an object inside instead of inheriting from it?</summary>

The object inside can be replaced at run time and wrapped again. Inheritance fixes the link for good and multiplies classes.

</details>

<details markdown="1">
<summary>Does an extra wrapper do any harm?</summary>

Yes. Every layer has to be read, and it adds another line to a traceback. Wrap when the pain is already there.

</details>

**What comes next.** Let us start with a foreign service that does not speak our language: [adapter](adapter.md).

<!-- links -->

## Related pages and links

- **In this book:** [Adapter Pattern in Python: Example and UML](adapter.md) · [Decorator Pattern in Python: Example and @decorator](decorator.md) · [Adapter vs Decorator vs Proxy vs Facade in Python](comparison.md)
- **Python Fundamentals:** [Composition — combine delivery and discounts](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_composition/)
