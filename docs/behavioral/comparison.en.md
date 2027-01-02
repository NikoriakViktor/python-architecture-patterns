---
title: "Strategy vs State Pattern, Observer vs Mediator in Python"
description: "How Strategy differs from State, Command from Strategy, Observer from Mediator. One question for each pair and Python examples you can run."
---

# Strategy vs State Pattern, Observer vs Mediator in Python

After [talking to Marta Petrivna](visitor.md#packing), Anna looks through her notebook for two examples to show Solomiia. She draws two class diagrams, for the tariffs and for the order statuses, and they come out the same: an object holds another one and gives it the work. "Then why two names?" Maksym answers: "Ask not how they are built, but who changes whom."

Anna compared two receipts.

“A different rate changed the amount. Starting to cook changed it too. How can I tell which happened from a receipt?”

> Try getting both old amounts back by choosing another menu option.

“I can quote the other rate again. I can’t turn the cooked meal back into raw ingredients. I need to reconstruct what happened before the change.”

## Strategy or State: who changes the object inside

Both patterns hold an object inside and hand the work to it, so their class diagrams are almost the same. The difference shows when you ask who replaces the inner object, and when.

```python
def by_distance(km):
    return 40 + 8 * km


def flat(km):
    return 90


class Delivery:
    def __init__(self, tariff):
        self.tariff = tariff                    # the strategy was chosen from outside


class Cooking:
    name = "cooking"

    def next(self):
        return OnTheWay()


class OnTheWay:
    name = "on the way"

    def next(self):
        return self                             # there is nowhere further to go


class Order:
    def __init__(self):
        self.state = Cooking()

    def advance(self):
        self.state = self.state.next()          # the state itself names the next one


print(Delivery(by_distance).tariff(5), Delivery(flat).tariff(5))
order = Order()
print(order.state.name, end=" → ")
order.advance()
print(order.state.name)
```

```text
80 90
cooking → on the way
```

Here Cooking knows which state comes next. Move that transition to a table and the order still has a lifecycle. Ask whether the variation represents a choice of algorithm or a change in what the order can do.

## Command or Strategy: an action or a way

> 🤔 **Predict first:** in Python both patterns can be an ordinary function. What has to be added when the dispatch office asks for an "Undo" button?

```python
class AddDish:
    def __init__(self, cart, dish):
        self.cart, self.dish = cart, dish       # the command remembers what to act on

    def do(self):
        self.cart.append(self.dish)

    def undo(self):
        self.cart.remove(self.dish)


cart, history = [], []
for command in (AddDish(cart, "latte"), AddDish(cart, "croissant")):
    command.do()
    history.append(command)
print(cart)
history.pop().undo()
print(cart)
```

```text
['latte', 'croissant']
['latte']
```

A command stores both the action and its data, so it can go into a history or a queue, or be undone. A strategy needs none of this: it is called, it calculates and it forgets.

## Observer or Mediator: to notify or to coordinate

```python
class Kitchen:
    def __init__(self):
        self.listeners = []

    def ready(self, order):
        return [listener(order) for listener in self.listeners]     # Observer: the kitchen does not know who listens


class Dispatcher:
    def __init__(self, couriers):
        self.free = list(couriers)

    def order_ready(self, order):               # Mediator: the mediator makes the decision
        return f"{self.free.pop(0)} → {order}" if self.free else f"{order}: waiting"


dispatcher = Dispatcher(["Taras"])
kitchen = Kitchen()
kitchen.listeners += [lambda order: f"SMS: {order}", dispatcher.order_ready]
print(kitchen.ready("A-1"))
print(kitchen.ready("A-2"))
```

```text
['SMS: A-1', 'Taras → A-1']
['SMS: A-2', 'A-2: waiting']
```

The kitchen only announced the news, and that is Observer. The dispatcher knows who is free and decides who delivers, and that is Mediator. They are not rivals: here the mediator subscribes to the event just as the SMS does.

## Strategy or Template Method

Both change a part of an algorithm. Template Method does it by inheritance: the order of steps is in the parent class, and a subclass overrides a step. Strategy does it by composition: the step is passed in as an object or a function. In Python start with Strategy: a function is easier to replace in a test than a subclass is to create. Template Method is justified when there are several steps and they share data.

### Two requests from Marta Petrivna

“Save the request to move collection to Friday. And let me put everything back.”

“I’ll write down Friday.” Anna crossed it out. “How will I know whether it used to be Thursday or whether we hadn’t set a date yet?”

> Which slip will you hand to the person doing the work tomorrow? Which will you keep in the drawer in case of a mistake?

“One carries the request ID and new date. The other holds the earlier state, saved by the request itself. Now I see how [Command](command.md) and [Memento](memento.md) can work together. If people have already been notified, restoring the date alone won’t be enough.”

“Shall we subscribe everyone to every change?” Solomiia suggested.

Anna remembered the [driver’s confirmation](mediator.md#departure).

“What if he confirmed Thursday after we’d asked for Friday? I can send an announcement. What exactly would I announce?”

> Who checks the reply against the current proposal? Can you skip the check if the display is switched off?

“We still need the check. A mediator can coordinate departure. Once it’s confirmed, observers can update the display and report independently.”

**Your turn.** A partner sends distances in miles instead of kilometres and requests a different pricing formula. Which two changes would you test separately? What remains when the partner switches back to kilometres?

**In short.** Strategy supplies a way to calculate. State determines what the current stage permits. Command represents a request. Observer distributes news. Mediator coordinates decisions.

## All eleven in one table

| Pattern | In one sentence | Similar to | Difference |
|---|---|---|---|
| **Chain of Responsibility** | pass it on if it is not yours | Decorator | a chain selects handlers, a decorator extends behaviour |
| **Command** | an action as an object | Strategy | a command is *what* to do (and undo); a strategy is *how* to calculate |
| **Interpreter** | a grammar as a tree of classes | Composite | the same Composite, but its goal is to evaluate a language |
| **Iterator** | going through items without knowing the structure | — | built into Python |
| **Mediator** | everyone talks through one object | Observer, Facade | a mediator *coordinates* in both directions; a facade only simplifies the entrance |
| **Memento** | a snapshot of the state for a rollback | Command | stores the state, not the action |
| **Observer** | notify all the subscribers | Mediator | the publisher does not know who will do what |
| **State** | the behavior depends on the state | Strategy | the current stage governs the available actions |
| **Strategy** | an interchangeable algorithm | State, Template Method | composition instead of inheritance (Template) |
| **Template Method** | the skeleton is in the parent, the steps are in the children | Strategy | inheritance; the steps change, not the whole algorithm |
| **Visitor** | a new operation without changing the classes | — | adding an operation is easy, adding a new kind of element is hard |

## Check your understanding

<details markdown="1">
<summary>The class diagrams of Strategy and State are almost the same. Which single question tells them apart?</summary>

What change does this object represent? A choice of calculation suggests Strategy. A stage governing available actions suggests State.

</details>

<details markdown="1">
<summary>When is a plain function no longer enough, so that you need a command object?</summary>

When the action has to be kept together with its data: to undo it, repeat it, queue it or write it to a log.

</details>

<details markdown="1">
<summary>The SMS and the analytics do not depend on each other. Observer or Mediator?</summary>

Observer: each one listens to the event by itself. You need a mediator when the reactions must be coordinated, for example to choose one free driver.

</details>

**Change one requirement.** The tariff now switches to the night one by itself at 23:00. Is it still Strategy, or already State?

**What comes next.** The classes agree with each other. But an application also has a database, several entry points and other people's services, and none of these patterns says where they should live: [architectural patterns](../architecture/index.md).

<!-- links -->

## Related pages and links

- **In this book:** [State Pattern in Python: State Machine Example](state.md) · [Strategy Pattern in Python: Example Instead of if/elif](strategy.md) · [Which Design Pattern to Use: a Table from Problem to Pattern](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Patterns by problem](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/)
