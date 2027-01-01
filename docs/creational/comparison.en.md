---
title: "Five Creational Patterns in Python. How Anna chooses"
description: "Compare Factory Method, Abstract Factory, Builder, Prototype and Singleton on one route sheet. Anna tests an AI agent’s solution and keeps one function."
---

# Five Creational Patterns in Python. How Anna chooses { #factory-method-vs-abstract-factory-vs-builder-in-python }

## Tuesday. What does “same as yesterday” mean? { #repeat }

“Anna, make me the same route for tomorrow, would you?” Marta Petrivna asked. “I want Solomiia to be able to sit down first thing and start making calls.”

On the edge of the desk lay a sheet for the exercise. Stop B first, two kits. Then A, four. Marta Petrivna’s signature at the bottom.

“Why B first?” Anna asked.

“You can drive into the yard until ten,” Taras explained. “After that they shut the gate and you have to carry everything in from the street.”

Anna underlined B. Good thing she’d asked. She’d almost sorted the stops alphabetically.

While they were talking, the agent had drawn up a design. A printing subclass for each kind of trip. A factory for forms and labels. A route builder. A copy of the previous day’s plan. A single store holding the current route for the entire application.

“I’d keep the lot,” Anna said. “Every one of those things has got us into trouble at some point.”

“How many buttons do I get?” Solomiia asked.

“One. Repeat.”

“Let’s press it.”

### Three checks passed

The agent created a separate sheet, changed the day and checked the number of stops. Here’s the entire copying step. Run the Bread Basket blocks in order in one Python 3.10 or later session.

**Before you read on**, write a fourth check. What would you ask Solomiia to show you before the first call?

```python
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Stop:
    name: str
    kits: int | None = None


@dataclass(frozen=True)
class Sheet:
    day: str
    stops: tuple[Stop, ...]
    approved: bool = False


tuesday = Sheet("Tue", (Stop("B", 2), Stop("A", 4)), approved=True)
candidate = replace(tuesday, day="Wed")
assert candidate is not tuesday
assert candidate.day == "Wed"
assert len(candidate.stops) == 2
print(candidate.approved, [s.kits for s in candidate.stops])
```

```text
True [2, 4]
```

Solomiia picked up the phone.

“Good morning. You’ve already confirmed two kits for tomorrow. I just wanted to check…”

She covered the microphone with her hand.

“Who exactly did I speak to?”

Anna looked at the date. Wednesday. Underneath it was Tuesday’s signature.

“Marta Petrivna, you did ask for the same thing.”

“I asked you to give her somewhere to start the conversation. You’ve already answered for both communities.”

Solomiia put the phone down. She hadn’t dialled a number.

Anna crossed out the copying step and tried a blank sheet. The quantities were gone. So was the reminder to go to B first.

“If I repeat everything, it looks as though you’ve already approved Wednesday. If I start with a blank sheet, we’ll be hunting for Taras tomorrow morning to ask about the gate again.”

She pulled the agent’s diagram towards her. Five boxes, five familiar names.

“I can explain how each one works. Which one knows what Marta Petrivna meant by ‘the same’?”

> Cover the next paragraph. You have Tuesday’s sheet and a pair of scissors. Which part would you cut out for Wednesday? How does a blank cell differ from a zero?

Taras slid a ruler across the desk.

“Cover the column on the right.”

Two names showed beside the ruler. B. A.

“And put your finger over the bottom,” Solomiia added.

Anna covered the signature.

“There. I want to repeat **where we go and in what order**. We’ll ask again how much to take. If B says ‘nothing today’, we enter zero. Until we ask, the cell stays blank. And only Marta Petrivna can sign it.”

She took a clean sheet, wrote Wednesday at the top and copied the two names down the left in the same order.

“That’s what I’ll ask the agent for. Make a second sheet from the first. I haven’t asked it to print anything, approve anything or assign a van.”

### Five proposals for one button

Anna put a note beside each box. Solomiia started reading from the bottom up.

| The agent’s proposal | Anna’s question | Decision for Repeat |
|---|---|---|
| [Singleton](singleton.md#reserve) for the current route | Can I open independent drafts for Wednesday and Thursday? | Drop the global current route. Pass the sheet explicitly. A single store could hold two drafts, but this operation needs no store at all. |
| [Prototype](prototype.md#week) based on an existing route | Will B stay ahead of A if we remove the replies and the signature? | Keep the idea. One function can express what carries over. |
| [Builder](builder.md#route) to assemble a route in steps | What’s missing before I can give Solomiia a **draft** right now? | Nothing. Revisit the driver’s final route after the calls. |
| [Abstract Factory](abstract_factory.md#b7) for matching forms and labels | Does this button create a single label? | No. Reconsider if we print kits in two incompatible formats. |
| [Factory Method](factory_method.md#partner) so a subclass can select a form | Which existing workflow requires us to override a creation step? | There’s no such workflow. We have one kind of sheet. |

“You kept Prototype but crossed out `deepcopy`?” Solomiia asked.

“A deep copy will be very conscientious about copying the signature too. I need a good memory for the order of the stops and a very short one for everything else.”

### What Anna approved

This is selective copying in the spirit of **Prototype**. A plain function is enough here. It creates fresh stops from their names. If an invoice number is added to the old sheet later, it won’t slip onto the new one by accident.

```python
def repeat_route(source, day):
    return Sheet(day, tuple(Stop(s.name) for s in source.stops))


wednesday = repeat_route(tuesday, "Wed")
assert wednesday.day == "Wed"
assert [s.name for s in wednesday.stops] == ["B", "A"]
assert all(s.kits is None for s in wednesday.stops)
assert not wednesday.approved
assert tuesday == Sheet("Tue", (Stop("B", 2), Stop("A", 4)), True)
print(wednesday.approved, [s.kits for s in wednesday.stops])
```

```text
False [None, None]
```

“Where’s the check that would have failed on the first version?” Anna asked.

Solomiia slid the keyboard over to her.

**Try it yourself.** Substitute `candidate` for `repeat_route(tuesday, "Wed")`. Which assertion fails first? Reset only the approval. Is that enough? Restore the function and change the input order to A, B. How can you tell whether the agent hard-coded B, A?

<details markdown="1">
<summary>What Solomiia checked</summary>

The dated copy passes the day and order checks. The quantities fail first. Clearing the signature alone won’t fix them. For a different route, compare the names in the result with the names in the input. Check separately that even a confirmed zero becomes unknown on the new sheet.

</details>

```python
other = Sheet("Tue", (Stop("A", 0), Stop("B", 6)), approved=True)
next_day = repeat_route(other, "Wed")
assert [s.name for s in next_day.stops] == [s.name for s in other.stops]
assert next_day.stops[0].kits is None
assert other.stops[0].kits == 0
print(next_day.stops[0].name, next_day.stops[0].kits)
```

```text
A None
```

Marta Petrivna picked up the new sheet.

“Actually, B’s closed tomorrow. Didn’t I tell you?”

Anna opened her mouth to call for the agent. Then she thought better of it.

“Solomiia, who are you calling first?”

“B. I’ll ask if it’s the whole building that’s closed or just that gate.”

“That’s why I left the cell blank,” Anna said.

Taras held the sheet down with the ruler while Solomiia wrote “Ask about the gate” in the margin.

**Change one requirement.** Marta Petrivna now wants the driver to receive a final route only after every stop has replied. Which deferred idea would you revisit? Name the step that creates the draft and the step that checks readiness. Does printing need to change?

## From Anna’s old notebook. Transport for Smachno

Try the same reasoning with deliveries. Run the next four blocks in order in a separate session. Here we count travel time alone. In the [handover exercise](factory_method.md) we added another five minutes.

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

**Requirement 3: the products must match each other.** Two separate functions allow a bike together with a box. Abstract Factory puts the pairing decision in one place. Test each factory’s pairing separately.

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
| **Where the other logic lives** | the creator contains a business algorithm (`plan()`) that uses the product | the factory only creates; the logic is in the client (`equip()`) |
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
        CH["equip(kit)"] -- "kit.transport()<br>kit.bag()" --> MF["BikeKit<br>the object passed in"]
    end
    FM ~~~ AF

    class D,CH step
    class BD,MF success
```

Both approaches can work together. A factory subclass can override the methods that create individual products.

These are independent choices. A shared algorithm alone does not justify a class hierarchy if passing a function already handles the variation.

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

The client chooses the family once. Check compatibility in each concrete factory.

</details>

<details markdown="1">
<summary>There is one product and no shared algorithm. Which pattern should you take?</summary>

Call the constructor directly if there is no choice to make. For selection by name, try a dictionary or function.

</details>

<details markdown="1">
<summary>An object is being put together for five minutes while the customer chooses. Why does a factory not help here?</summary>

Elapsed time alone tells us little. A builder is useful for accumulating parts and checking completeness before handing over the result.

</details>

**Change one requirement.** A drone, which needs no bag, joins the bicycle and the car. Which of the three versions accepts it without extra code?

**What comes next.** The objects are created. Now let us connect them so that they fit together: [structural patterns](../structural/index.md).

<!-- links -->

## Related pages and links

- **In this book:** [Factory Method Pattern in Python: Example and UML](factory_method.md) · [Builder Pattern in Python: Example, UML and dataclass](builder.md) · [Which Design Pattern to Use: a Table from Problem to Pattern](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
