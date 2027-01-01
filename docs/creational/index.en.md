---
title: "Creational Patterns in Python and the Simple Factory"
description: "Creational design patterns in Python: Factory Method, Abstract Factory, Builder, Prototype, Singleton and a simple factory with a dictionary."
---

# Creational Patterns in Python and the Simple Factory

## Wednesday. Why did the box come back? { #labels }

[Yesterday Anna measured trolleys.](../foundations/four_questions.md#abstraction) Today Taras wheeled the smaller one up to her desk with a box marked SHELF in large letters.

“Put it on the second shelf,” Anna said.

“That’s where I got it from. You asked me to load it into the van.”

Anna’s screen said VAN B7. The box also said B7, just below SHELF.

“I spilt tea on the first label,” Taras explained. “I hit Reprint. This is what came out.”

Yesterday the agent had added a new label type to the preview window. Reprint still used the old selection. Anna opened both places.

“I’ll copy these three lines over. You’ll be off in a minute.”

“Can I still print from the log?” Solomiia asked.

Anna opened the log. A third place. She closed it without changing a thing.

“I know exactly which three lines to put where. How will I know I’ve found **all** the places? I was sure I had yesterday.”

> Leave just the box and the two labels on the table. Which decision was made twice? Should Taras have to make it again?

Solomiia picked up a wooden stamp.

“When we moved, how many new address stamps did we order?”

“One. We passed it around from room to room until… Here, let me have that.”

Anna wrote “preview”, “reprint” and “log” on three scraps of paper. She stood the stamp in the middle.

“That’s what I kept copying. All three already know where the box is going. Let them ask for a van label and get one ready to use. They can each decide where to display it.”

The agent suggested a class for each of the three windows. Anna tried to explain to Solomiia how making a label in the log differed from making one in the preview. She couldn’t think of a single difference. She kept one function.

This function is a **simple factory**. It chooses which object to create and returns it. Here `render` turns a batch ID into text. Both windows just display text. No printer is required.

**Predict first.** What happens if an unfamiliar `train` arrives instead of `van`? Why would silently choosing a shelf be dangerous?

```python
class ShelfLabel:
    def render(self, batch):
        return f"SHELF {batch}"


class VanLabel:
    def render(self, batch):
        return f"VAN {batch}"


def make_label(destination):
    types = {"shelf": ShelfLabel, "van": VanLabel}
    if destination not in types:
        raise ValueError(destination)
    return types[destination]()


def preview(destination, batch):
    return make_label(destination).render(batch)


def reprint(destination, batch):
    label = make_label(destination)
    return label.render(batch)


assert preview("van", "B7") == reprint("van", "B7") == "VAN B7"
assert preview("shelf", "B7") == "SHELF B7"
print(reprint("van", "B7"))
```

```text
VAN B7
```

**Try it.** Add a third entry point from the log. Then add a train label. Which of the two existing callers did you need to rewrite? If only one word varies, try a simpler solution still. Use a dictionary of prefixes and one formatting function. Separate classes earn their keep when behaviour itself varies.

“If we move again tomorrow, will a reprint of an old label show the new address too?” Solomiia asked.

Anna turned the stamp over in her hand.

“Good thing you asked before I touched the log.”

An exact historical copy needs the original text or the template version and its data. A factory alone won’t preserve that. Taras needed a current label for today’s batch.

[After lunch. Who decides when to make the label?](factory_method.md#partner)

## From labels to vehicles

The dispatch office first has to choose a type of transport based on distance. That’s a selection rule. Does the first function actually create a bicycle object?

```python
def deliver(order_km):
    if order_km <= 3:
        transport = "bicycle"
    elif order_km <= 15:
        transport = "car"
    else:
        transport = "truck"
    return f"{order_km} km: {transport}"


print(deliver(2), "|", deliver(9))
```

```text
2 km: bicycle | 9 km: car
```

> 🤔 **Predict first:** the same choice is also needed in the price calculation and in the report. What happens when the limit of "3 km" becomes "4 km"?

While there is only one such `if`, all is well. But when the same choice is repeated in the price calculation, in the report and in the notification, every new kind of vehicle means edits in all of these places. Creational patterns gather the creation of objects in one place.

**The shared idea:** the code that *uses* an object should not have to know *how* the object is created or *which exact class* it belongs to. Then you add a new class in one place, not in every `if` across the project.

## Idiom: Simple Factory

This is not a GoF pattern, but it is the most common first step: **one function that knows what to create**. Head First starts with exactly this idiom.

```python
class Bike:
    speed = 15

    def describe(self):
        return f"bicycle, {self.speed} km/h"


class Car:
    speed = 40

    def describe(self):
        return f"car, {self.speed} km/h"


TRANSPORTS = {"bike": Bike, "car": Car}       # registry: name → class


def make_transport(kind):                     # simple factory
    try:
        factory = TRANSPORTS[kind]
    except KeyError:
        raise ValueError(f"unknown transport: {kind}") from None
    return factory()


print(make_transport("bike").describe())
print(make_transport("car").describe())
```

```text
bicycle, 15 km/h
car, 40 km/h
```

Once you define a new class, register it here. Decide separately which distances it covers. Choosing by distance and constructing by name are two distinct decisions.

## Check your understanding

<details markdown="1">
<summary>Why is a dictionary <code>name → class</code> better than a chain of <code>if</code>?</summary>

A new vehicle becomes a new line of data, and the code of the choice does not change. Besides, you can print a dictionary, check it in a test and extend it from another module.

</details>

<details markdown="1">
<summary>When is a simple factory no longer enough?</summary>

A shared algorithm alone does not require subclasses. Check whether you can pass a function or the existing system expects a method override.

</details>

<details markdown="1">
<summary>Should every constructor call be hidden behind a factory?</summary>

No. If there is one class and no choice, <code>Order(...)</code> is more honest and shorter.

</details>

**What comes next.** Let us start with the case when there is a shared calculation around the creation: [factory method](factory_method.md).

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method Pattern in Python: Example and UML](factory_method.md) · [Abstract Factory Pattern in Python: Example and UML](abstract_factory.md) · [Factory Method vs Abstract Factory vs Builder in Python](comparison.md)
- **Python Fundamentals:** [Function factory — configure a discount](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_factory/)
