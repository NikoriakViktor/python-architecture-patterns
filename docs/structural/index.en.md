---
title: "Structural Design Patterns in Python: Which One to Use"
description: "The seven structural design patterns in Python: Adapter, Bridge, Composite, Decorator, Facade, Flyweight and Proxy. What problem each one solves."
---

# Structural Design Patterns in Python: Which One to Use

[On Tuesday Anna decided what to copy.](../creational/comparison.md#repeat) By Wednesday morning the call sheet is ready. The partner sends one word, `closed`. What can Solomiia write down without picking up the phone?

[Start with the call to stop B.](adapter.md#gate)

Anna drew two arrows.

“I’ll put another object between the map and the calculator. But what will it do? I drew the very same box for SMS.”

> Suppose the map starts returning kilometres tomorrow. Which job disappears?

“Converting metres. The notification steps survive. I’ll write down which change each connection has to absorb.”

**Structural patterns** help us connect parts that already exist. In the Smachno exercises a map gives metres where a calculator expects kilometres, the bot and the website repeat a sequence of steps, and each combination of surcharges seems to need a new class. The same technique of delegating work to another object can serve different purposes. What needs to change independently?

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
