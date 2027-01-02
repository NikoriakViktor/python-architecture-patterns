---
title: "Memento Pattern in Python: Undo with Snapshots"
description: "The Memento pattern in Python: save the state of an object and return to it. A frozen dataclass as a snapshot, UML, Memento or Command."
---

# Memento Pattern in Python: Undo with Snapshots

## Thursday. One bowl, two spoons { #opening }

After [the morning on the bench](mediator.md#departure), Anna opened a test version of the basket at the Bread Basket office. When Iryna arrived, she called Olena on speakerphone.

“Do you want to undo the last change?”

“All three. There was already one bowl of borshch in my basket when I opened the menu, with my HOME code. I added another bowl, added an uzvar and tried LUNCH. Mum and I have decided to share a bowl after all. Could you put in two spoons?”

Anna wrote “Two spoons” on a slip of paper, underlined it twice and passed it to Iryna, who called the kitchen.

“Do you know what was on her screen before she started?” Iryna asked.

“I do now, because she told me. Where else could we get that information after the fact? Let me try it on a test basket. Next time, the moment she opens the menu, I’ll set her basket aside.”

She gave the dictionary a second name. She added a bowl. The basket she’d set aside now held two as well.

“Two labels on the same pot. All right, I’ll copy the list of order lines.”

> Pause before the second `print`. How many lists are there? How many dictionaries hold the quantity?

```python
items = {"borshch": 1}
before = items
items["borshch"] = 2
print(before is items, before)

lines = [{"dish": "borshch", "qty": 1}]
saved = lines.copy()
lines[0]["qty"] = 2
print(saved is lines, saved[0] is lines[0], saved[0]["qty"])
```

```text
True {'borshch': 2}
False True 2
```

“Two lists on the outside. Inside, I’ve stuck two labels on the same pot again.”

Anna remembered [Prototype](../creational/prototype.md). This time she copied out each dish name and quantity separately. She made all three changes and tapped “Back to opening”.

“One bowl!” she said.

Iryna covered the top half of the screen with her hand.

“Read the bottom line.”

“LUNCH.”

“And what did Olena ask for?”

“HOME.”

Anna added another field to the history. Then she opened two windows side by side. On the left, the basket put an order together. On the right, the Undo button took it apart and put it back together again.

“Suppose tomorrow I allow two promo codes. Where will you change that?” Iryna asked.

Anna pointed at the left window. Her finger moved towards the right and stopped halfway.

“If the history misses a detail, Olena gets a basket she never had. If it knows everything, I’ve written a second basket. How can I promise to put every little detail back if I don’t even know what those details are?”

Maksym had stopped by the office after working with Dmytro. He quietly pulled up a chair. Anna deleted both fields on the right. An empty function stared back at her.

“Remember leaving your coat at the cloakroom?” he finally asked. “What did you check when you got it back?”

“My keys. I thought I’d lost… Hang on. The attendant didn’t even know about the keys. She just gave me my own coat back when I handed her the ticket.”

Anna borrowed the “Two spoons” slip from Iryna, turned it blank side up and laid it between them.

“There’s one snag with the coat. I can’t wear it while it’s hanging there. Olena keeps editing her basket. So the basket has to make a separate copy of whatever it’ll need. The history can hold on to it. And whoever packed it can unpack it. The basket itself!”

“What stays in the right window?”

“When to save. Which version to return. That’s it.”

Anna had arrived at **Memento**. An object saves enough information to restore its own state later. Other code can do its job through two operations, `save()` and `restore(...)`. That’s **encapsulation** at work.

## What was there when the menu opened?

Run the blocks in order with Python 3.10+. The first experiment is over. Anna now keeps quantities in a dictionary. For display, `summary()` returns a fresh list alongside the code. Undo never calls it.

> Where would you put `save()` to keep the original code too? What would Olena get if you saved before loading her existing basket?

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class _Snapshot:
    owner: object
    lines: tuple[tuple[str, int], ...]
    promo: str


class Cart:
    def __init__(self):
        self._owner = object()
        self._items = {}
        self._promo = ""

    def add(self, dish: str):
        self._items[dish] = self._items.get(dish, 0) + 1

    def apply(self, code: str):
        self._promo = code

    def summary(self):
        return list(self._items.items()), self._promo

    def save(self):
        return _Snapshot(self._owner, tuple(self._items.items()), self._promo)

    def restore(self, snapshot):
        if snapshot.owner is not self._owner:
            raise ValueError("wrong cart")
        self._items = dict(snapshot.lines)
        self._promo = snapshot.promo


cart = Cart()
cart.add("borshch")
cart.apply("HOME")
opening = cart.save()
cart.add("borshch")
cart.add("uzvar")
cart.apply("LUNCH")
print(cart.summary())
cart.restore(opening)
print(cart.summary())
```

```text
([('borshch', 2), ('uzvar', 1)], 'LUNCH')
([('borshch', 1)], 'HOME')
```

Anna traced a line from `opening` to `restore`.

“Olena could have changed a hundred things. One bookmark at the start was enough. Two operations earlier and I’d have given her an empty basket.”

**Why does this work?** The snapshot stores a tuple of dish and quantity pairs. Strings and integers are immutable. On restore, `dict(...)` builds a fresh dictionary. While `frozen=True` prevents ordinary field reassignment, a list inside a frozen field would still be mutable.

The underscore in `_Snapshot` marks an internal implementation detail by Python convention. The fields are technically readable. History handles the snapshot as a unit and has no dependency on those fields. The `_owner` marker catches accidental mix-ups between baskets in memory. It provides no access control.

## What about a single step back?

“Suppose Mum wants the uzvar after all,” Iryna said. “Can we just undo LUNCH?”

“Then I need a bookmark before each change. Last one on, first one off. Like a stack of plates.”

> Predict the four lines. When does the drink disappear? Does the basket ever end up empty?

```python
class History:
    def __init__(self, target):
        self._target = target
        self._stack = []

    def backup(self):
        self._stack.append(self._target.save())

    def undo(self):
        if not self._stack:
            return False
        self._target.restore(self._stack[-1])
        self._stack.pop()
        return True


history = History(cart)
history.backup()
cart.add("borshch")
history.backup()
cart.add("uzvar")
history.backup()
cart.apply("LUNCH")

for _ in range(4):
    print(history.undo(), cart.summary())
```

```text
True ([('borshch', 2), ('uzvar', 1)], 'HOME')
True ([('borshch', 2)], 'HOME')
True ([('borshch', 1)], 'HOME')
False ([('borshch', 1)], 'HOME')
```

“That’s why I kept `opening` separately. Three steps back and one jump to the start take us to the same place here. If I jump straight back, the old steps will still be on the stack.”

For “Back to opening”, Anna decided to start a fresh history with `history = History(cart)` after a successful jump. Undo can then never bring back the abandoned draft. In `undo()`, she removes the top snapshot only once restoration succeeds.

“What if I mix up two orders?” Iryna slid a second phone across the counter.

```python
cart.add("tea")
cart.restore(opening)
assert cart.summary() == ([("borshch", 1)], "HOME")

other = Cart()
try:
    other.restore(opening)
except ValueError as error:
    print(error)
else:
    raise AssertionError("accepted a foreign snapshot")
print(other.summary())
```

```text
wrong cart
([], '')
```

## Does history really know so little?

Two voice messages arrived from Solomiia. In the first she got halfway through the line on page 84 and burst out laughing. In the second she made it to the end.

“Which one should I send Taras?”

“Which one have you listened to twice?”

“The first.”

Anna turned to Maksym.

“Want to test my button? Take the basket away altogether. I’ll give it a voice recorder.”

In this model, the text of each take stands in for the audio. Find the line in `History` you’ll need to change when the snapshot becomes a plain string.

```python
class Recorder:
    def __init__(self):
        self._take = ""

    def record(self, text):
        self._take = text

    def play(self):
        return self._take

    def save(self):
        return self._take

    def restore(self, take):
        self._take = take


mic = Recorder()
takes = History(mic)
mic.record("Take 1")
takes.backup()
mic.record("Take 2")
print(takes.undo(), mic.play())
```

```text
True Take 1
```

“Not a single line,” Anna smiled. “And this morning I was going to teach that button to count bowls.”

## Remember the action or the state?

With [Command](command.md#two-drinks), Anna could record “add one bowl”. Reversing that is simple if the bowl really was added. But “replace the code with LUNCH” tells you nothing about whether the previous code was HOME, a different code or a blank field.

A command can take a snapshot before it runs and pass it back during `undo()`. For a single code, the old value may suffice. For a basket of *n* distinct dishes, copying every pair takes O(n) time and space per snapshot. For a long history, consider limiting the number of versions or storing changes.

## Memento roles and diagrams

| Role | Responsibility |
|---|---|
| `Cart` · Originator | Chooses what to save and how to reconstruct a valid basket |
| `_Snapshot` · Memento | Records the contents at one instant and which basket they belong to |
| `History` · Caretaker | Stores versions on request and selects the one to return |

```mermaid
classDiagram
    direction TB
    class Cart {
        -dict _items
        -str _promo
        +save() _Snapshot
        +restore(snapshot)
    }
    class _Snapshot {
        <<frozen>>
        owner
        lines
        promo
    }
    class History {
        -list _stack
        +backup()
        +undo()
    }
    History --> Cart : calls
    History o-- _Snapshot : stores
    Cart ..> _Snapshot : creates and reads
```

```mermaid
stateDiagram-v2
    A: 1 bowl · HOME
    B: 2 bowls · HOME
    C: 2 bowls + uzvar · HOME
    D: 2 bowls + uzvar · LUNCH
    A --> B : add
    B --> C : add
    C --> D : apply
    D --> C : undo
    C --> B : undo
    B --> A : undo
    D --> A : restore(opening)
```

## 🧭 Check your understanding

1. **Photo editor.** Olena tries five filters. How would you implement “Revert to original” if the source photo is immutable and filters run in sequence?
2. **Flood map.** Solomiia wants to show the same map tomorrow. Will zoom, centre and time suffice if the forecast is recalculated overnight?
3. **Two spoons.** Should Olena’s request disappear when she restores the original basket? What if HOME has expired?

<details markdown="1">
<summary>Compare your choices with Anna’s</summary>

1. Keep a reference to the immutable original and the initial editing settings. For intermediate versions, preserve the filter order and parameters. Five copies of every pixel would be excessive here.
2. Include the specific model run ID, layer and colour scale. The old data must remain available. If all you need is an illustration, export the rendered image.
3. Olena asked to restore the dishes and code. Anna kept the spoon request separately. Check code validity, prices and availability at checkout. Restoring a draft cannot reverse a payment or recall an order from the kitchen.

</details>

**Change one requirement.** Add Redo. Before stepping back, capture the current state for a potential step forward. Keep it for Redo if the step succeeds. What happens to these versions after a fresh edit? Try “add uzvar → undo → add tea → redo”. In a linear history the uzvar should stay gone.

Iryna’s phone buzzed. She glanced at the screen and handed Anna the slip with its double underline.

“Olena says two spoons, but one bowl will do.”

Solomiia’s reply lit up the phone. “Sent the first one. Taras wants to know if he can hear the rest in person.”

Maksym pushed Anna’s cold coffee towards her.

“You stopped halfway down the page this morning.”

“I thought you were in a hurry.”

“I was. That’s why I’m asking if you’ll finish it tomorrow.”

Anna opened her calendar. Ten was free.

“Now look,” Iryna pointed at the screen. “One bowl in the basket, and the badge still says three. Who tells the counter we went back?”

**Next.** [Why does the badge still say three?](observer.md#badge) Anna remembers [the crates at Bread Basket](observer.md#crates).

<!-- links -->

## Related pages and links

- **In this book:** [Command Pattern in Python: Undo and History Example](command.md) · [Prototype Pattern in Python: copy vs deepcopy](../creational/prototype.md)
- **Python Fundamentals:** [Value object — compare money by meaning](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_02_value_object/)
- **Python documentation:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html) · [`copy`](https://docs.python.org/3/library/copy.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/memento)
