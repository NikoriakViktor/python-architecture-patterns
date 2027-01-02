---
title: "Iterator Pattern in Python: Example with a Generator"
description: "The Iterator pattern in Python: walk your own collection with a for loop through the __iter__ method and a generator with yield. Example and UML."
---

# Iterator Pattern in Python: Example with a Generator

## Wednesday. Where did the first driver go? { #bookmarks }

“Podil, what time do you finish today?”

Iryna read the first line of the [report](interpreter.md#daytime-vip) so earnestly that for a moment Anna wondered whose surname that was.

“Who’s second?”

“Centre. Didn’t even show up today. There isn’t a single free car in that district.”

Yesterday dispatch had one list of drivers. Today the names had been grouped by district to speed up address searches. Nobody had touched the report.

“I’ll just add `.values()`,” Anna said. “Then we can go to lunch.”

Write down all three results before running the code. The names are illustrative. Run the seven Python blocks in order in one session.

```python
def report(source):
    return [name for name in source]


names = ["Taras", "Mariia", "Oleksii"]
districts = {
    "Podil": ["Taras"],
    "Centre": [],
    "Obolon": ["Mariia", "Oleksii"],
}

print(report(names))
print(report(districts))
print(report(districts.values()))
```

```text
['Taras', 'Mariia', 'Oleksii']
['Podil', 'Centre', 'Obolon']
[['Taras'], [], ['Mariia', 'Oleksii']]
```

“Am I supposed to phone an empty list now?” Iryna asked.

A loop over a dictionary gets its keys by default. The `values()` method gives us the values. Each value here is a whole list, even when there’s just one person in it.

Anna added an inner loop to the report. She copied it into the bot. She opened the dispatcher’s code and stopped.

“If they start grouping drivers by shift as well tomorrow, I’ll be back here making three more edits.”

She restored the original report. On a scrap of paper she wrote “one list for everyone, one place to remember where we stopped.”

### One place for everyone

“I’ll take the first name for dispatch,” Anna said. “Solomiia, ask the bot for the first driver on your list.”

They used yesterday’s list for the experiment. For now, read `iter(names)` as “start a pass” and `next(...)` as “get the next name”. Count how many passes they actually started.

```python
shared = iter(names)
desk = shared
bot = shared

print(next(desk))
print(next(bot))
print(report(desk))
print(report(bot))
print(names)
```

```text
Taras
Mariia
['Oleksii']
[]
['Taras', 'Mariia', 'Oleksii']
```

“Mariia?” Solomiia turned the screen towards her. “Where did you put Taras?”

“He’s first. I just saw him.”

“I got Mariia first. And now I’ve got nobody.”

Anna checked the list. All three names were still there. She suggested starting over after every request.

“Then how do I get the second name?” Solomiia asked.

Anna ran her finger down the three lines and went back to the first. Down to the second. Back to the first.

“If I remember where I stopped, you start in the middle. If I forget every time, you’ll always get the first name. Do we really need two lists to read one list?”

> There’s one copy of a book on the table. You got to page 37 and your friend stopped at page 12 yesterday. What do you need two of?

Solomiia pulled [two owl bookmarks](../structural/flyweight.md#one-taxi) out of her book. One still bore a blue arrow pointing towards the café.

“Taras left me this one. He kept mine with him for some reason. Gave it back yesterday.”

“You’ve both been reading this book?”

“Taking turns. He still doesn’t know how it ends.”

Anna took both bookmarks and put them just before the first name. She moved one down two lines. The other stayed put.

“I gave you my bookmark! We can share the book. Where I am and where you are need to be remembered separately.”

She crossed out the second “one” on her scrap of paper.

“And I don’t care whether a new district starts next or it’s just the next line. I ask for one name. Whoever hands me the bookmark should know how to get to the next driver.”

### Two bookmarks

This time Anna calls `iter(names)` twice. What will the bot get when dispatch has already read two names? What will the bot have left after dispatch reaches the end?

```python
desk = iter(names)
bot = iter(names)

print(next(desk), next(desk))
print(next(bot))
print(next(desk))
try:
    next(desk)
except StopIteration:
    print("end")

print(next(desk, "end"))
print(report(bot))
```

```text
Taras Mariia
Taras
Oleksii
end
end
['Mariia', 'Oleksii']
```

An object that remembers its place and supplies one item at a time is an **iterator**. This is the **Iterator** pattern. The list is an **iterable**. It can provide a fresh iterator for each pass.

| Action | What happens |
|---|---|
| `iter(names)` | Creates a new list iterator positioned before the first item |
| `next(desk)` | Returns one item and advances this particular iterator |
| `next(desk)` after the last item | Raises `StopIteration` |
| `next(desk, "end")` | Returns the supplied default when exhausted |

A `for` loop gets an iterator with `iter` and asks it for successive items. The loop ends on `StopIteration`. That’s why an empty district needs no special message for the reader.

## A collection that walks itself

“Bring back the districts,” Iryna said. “Show me what changed in the report.”

“I’ll try to leave it alone.”

Anna settled on an order. Visit districts in dictionary insertion order. Within each district, follow the list order. Skip empty groups. This order says nothing about distance to the customer.

In `DriverPool.__iter__` she gathers the names into one list. `DriverIterator.__next__` reads that list from its own position. Why does one `__iter__` method return a new object while the other returns `self`?

```python
class DriverIterator:
    def __init__(self, queue):
        self.queue = queue
        self.position = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.position >= len(self.queue):
            raise StopIteration
        name = self.queue[self.position]
        self.position += 1
        return name


class DriverPool:
    def __init__(self, by_district):
        self.by_district = by_district

    def __iter__(self):
        queue = [name for group in self.by_district.values()
                 for name in group]
        return DriverIterator(queue)


pool = DriverPool(districts)
cursor = iter(pool)
print(iter(cursor) is cursor)
print(iter(pool) is cursor)
print(next(cursor))
print(report(pool))
print(report(cursor))
```

```text
True
False
Taras
['Taras', 'Mariia', 'Oleksii']
['Mariia', 'Oleksii']
```

`report(pool)` started with the first name. `report(cursor)` picked up after Taras. If a loop receives an iterator that’s already in use, its `__iter__` returns that same object. Otherwise the loop would lose the place Anna reached by hand.

Iryna read the code twice.

“Didn’t you say we wouldn’t need to copy the book? What’s this `queue`?”

Anna looked at the list comprehension. For every bookmark she’d copied out the whole table of contents. In Python that means a fresh list of references to names. Even to get one name she had to go through every district.

## Why give them out one by one

“If I asked you for the first driver, would you copy out all the names first?” Anna asked.

“I’d read one and keep my finger on the line until you asked for the next one.”

Anna tried `return name` inside a loop. She got the first name. When she called the function again she heard “Taras” again.

“I need to give you the name and stay inside both loops.”

In Python **`yield`** makes that pause possible. A function containing `yield` is a generator function. Calling it creates a generator, which is itself an iterator. The body starts running on the first request.

> Will “Podil” appear before or after “start”? How many districts will we enter during the second `next`?

```python
def walk(groups):
    for district, group in groups.items():
        print(">", district)
        for name in group:
            yield name


route = walk(districts)
print("start")
print(next(route))
print(next(route))
print(next(route))
print(next(route, "end"))
```

```text
start
> Podil
Taras
> Centre
> Obolon
Mariia
Oleksii
end
```

After the first `yield`, the generator remembers both loops. The second `next` finishes Podil, visits the empty Centre and reaches Mariia in Obolon. There’s no need to enter the district again for Oleksii. One request returns one name, though finding it can take several steps.

### Put the generator back in the collection

Here `yield from group` supplies the same names one by one as the inner loop with `yield name`. Each call to `iter(lazy)` creates a separate generator. Let’s use the original report from the first block.

```python
class LazyDriverPool(DriverPool):
    def __iter__(self):
        for group in self.by_district.values():
            yield from group


lazy = LazyDriverPool(districts)
for source in (names, pool, lazy):
    assert report(source) == report(source) == names
    left, right = iter(source), iter(source)
    assert next(left) == next(right) == names[0]
    assert report(left) == report(right) == names[1:]
    assert report(left) == []

assert report(LazyDriverPool({})) == []
assert report(LazyDriverPool({"Centre": []})) == []
print(report(lazy))
print(report(lazy))
```

```text
['Taras', 'Mariia', 'Oleksii']
['Taras', 'Mariia', 'Oleksii']
```

“Where did you fix the bot?” Iryna asked.

“Where I pass it the source of names. I left the loop alone.”

The caller needs to receive `lazy` or `pool`. Give it the original dictionary and it’ll see districts again. The dictionary is already in memory. The generator saves the intermediate list. The report still collects all the results because we want a full report.

### River gauge. When can we stop reading?

Find the first available reading **above** 120 cm in a practice series. The 08:00 reading is missing and the 09:00 reading is exactly 120. Will the filter have to read the 11:00 record?

```python
def above_threshold(readings, threshold):
    for time, level in readings:
        if level is not None and level > threshold:
            yield time, level


rows = iter([("08:00", None), ("09:00", 120),
             ("10:00", 124), ("11:00", 127)])
hits = above_threshold(rows, 120)
print(next(hits, None))
print(list(rows))
```

```text
('10:00', 124)
[('11:00', 127)]
```

At 10:00 we have the first reading above the threshold. Only the final line, `list(rows)`, read the rest of the source to check what remained. It consumed the 11:00 record, so `hits` won’t get it now. We’re sharing one bookmark again. The observations tell us the time of the first recorded exceedance. The exact crossing time between measurements is unknown.

## Iterator: roles and diagram

| Role | In the exercise |
|---|---|
| Collection | `DriverPool` or `LazyDriverPool` knows how the districts are arranged |
| Iterator | `DriverIterator` or a generator holds the state of one pass |
| Client | `report` asks for names without looking up dictionary keys |

```mermaid
classDiagram
    direction LR
    class Iterable {
        <<interface>>
        +__iter__() Iterator
    }
    class Iterator {
        <<interface>>
        +__next__()
        +__iter__() Iterator
    }
    class DriverPool {
        -dict by_district
        +__iter__() Iterator
    }
    class DriverIterator {
        -list queue
        -int position
        +__next__() str
    }
    Iterable <|.. DriverPool
    Iterator <|.. DriverIterator
    DriverPool ..> DriverIterator : creates
```

## Check your understanding

1. **Museum.** Two visitors use the same audio guide. One pauses at the third painting. Should the second visitor hear track four first?
2. **Photo lab.** You need the first scratched print out of a thousand. What changes if you wrap the generator in `list()` before searching?
3. **Dispatch.** Someone adds a driver to an existing district during a pass. Are both implementations guaranteed to see the same roster?

<details markdown="1">
<summary>Check your reasoning</summary>

The recordings can be shared. Each listener needs a separate position. Two variable names pointing to one iterator won’t achieve that.

`list()` will exhaust the generator before the search starts. To stop at the first damaged print, inspect the items as they arrive.

The explicit iterator got a list of names when `iter(pool)` ran. The generator reads groups as it goes and may see changes. Changing the dictionary size during active iteration can raise `RuntimeError`. For a fixed report, decide when to take a snapshot.

</details>

**Change one requirement.** Dispatch needs the nearest district first, while the report must keep its usual order. Design a separate traversal called `nearby(district)`. How would you check that the next ordinary pass stays unchanged?

Solomiia slipped both owls back into the book. On hers she pencilled “Don’t read the last line of page 84” and sent Taras a photo. His reply came a moment later.

“Now it’s all I can think about.”

Maksym texted Anna. “Tomorrow at ten on the bench? No envelope, as promised.”

“Bring a book. I can find us bookmarks.”

Iryna came back with the phone in her hand.

“I can see the drivers now. But the restaurant calls the driver, the driver calls the customer, and the customer calls the restaurant again. Who needs to know the departure time has changed?”

**Next.** How can dispatch coordinate what they do? [Mediator](mediator.md#departure).

<!-- links -->

## Related pages and links

- **In this book:** [Composite Pattern in Python: a Tree Example with UML](../structural/composite.md) · [Visitor Pattern in Python: Example with singledispatch](visitor.md)
- **Python Fundamentals:** [Iterator — preview a shift log](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_iterator/) · [Iterables, iterators and generators](https://nikoriak.dev/python-fundamentals/en/03_functions/07_iterators_generators/)
- **Python documentation:** [`collections.abc`](https://docs.python.org/3/library/collections.abc.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/iterator)
