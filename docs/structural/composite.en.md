---
title: "Composite Pattern in Python: a Tree Example with UML"
description: "The Composite pattern in Python: a menu as a tree where one object and a group have the same interface. An example, UML and recursion."
---

# Composite Pattern in Python: a Tree Example with UML

## Friday. How many bookmarks go in the box? { #bookmarks }

Taras was waiting outside the pharmacy. Solomiia took the [coffee sleeve](bridge.md#gate-notices) out of her pocket and led him in the opposite direction.

“The café’s that way.”

“I know. This way takes longer.”

When they got back, Anna was sitting on the floor among a pile of envelopes. She’d been given a stack of bookmarks for a children’s reading at the library. One for each book. On the table were two loose books and a box holding three envelopes. Each envelope held one book.

“Two here and three in the box. Five. I know how to count these.”

In the margin she wrote “loose books plus envelopes.” Solomiia slipped a slim volume of poems out of the first envelope and tucked it into the second. She put the empty envelope aside.

“Four,” Anna read off her sheet.

She counted the bookmarks in her hand. Five.

“Fine. I’ll count the books in each envelope.”

Solomiia took another box off the shelf. Inside it sat a book and a smaller box of books.

“Why don’t you just make one long list?” she suggested.

“That gives me the total. But the librarian’s only taking the smaller box. How many bookmarks do I give her?”

Anna crossed out “envelopes,” wrote “boxes” and crossed that out too.

“If I tip everything onto the table, I can count it, but I lose track of what goes where. If I leave it packed, I have to look inside before I can decide how to count it. I don’t even know what to put on the first line.”

> Pause here. Someone hands you a sealed box. What single number on the lid would let you pack it into a larger box?

Taras was already at the door with the smaller box.

“Anna, I can grab the bookmarks myself. Just tell me how many.”

“Ask Solomiia, she packed it… Wait. Solomiia, write how many bookmarks each envelope needs on the front. I’ll add up your numbers and put mine on the lid.”

“And where does this go?” Solomiia held up a loose book.

Anna laid a single bookmark on it.

“It’s already given me its answer.”

She drew five little ones on the sheet. She circled two of them together. Then she drew another circle around the same pair.

“Two. Put ten boxes around them and it’s still two. I kept asking what you’d handed me. All I need to know is how many bookmarks it needs. A book says one. A box puts my question to everything inside it and adds up the answers. An envelope does exactly the same thing. For this job they can share a class.”

### Putting Anna’s idea to the test

```python
class Book:
    def count(self):
        return 1


class Pack:
    def __init__(self, *items):
        self.items = items

    def count(self):
        return sum(item.count() for item in self.items)


a, b, c, d, e = (Book() for _ in range(5))
before = Pack(a, b, Pack(Pack(c), Pack(d), Pack(e)))
pair = Pack(c, d)
after = Pack(a, b, Pack(pair, Pack(e)))

assert before.count() == after.count() == 5
assert pair.count() == Pack(pair).count() == 2

for item in (a, pair, before, after, Pack()):
    print(item.count())
```

```text
1
2
5
5
0
```

The two arrangements represent the same five books. Work back up from the pair. Two ones make 2. The next envelope adds 1. The two loose books bring the total to 5. An empty envelope needs no bookmarks. Python’s `sum` returns zero for an empty sequence.

“Where did you stop the recursion?” Solomiia asked.

“At the book. It has nobody left to ask.”

That evening Anna found almost the same drawing in her old notebook. Where the book should have been there was a bowl of borscht. Above it, in Maksym’s handwriting, was the word **Composite**.

A single item and a group support the same operation. Code that calls `item.count()` can take a single book or a whole box. The group decides how to combine the answers. The two classes can do this without sharing a base class. What matters is that the method means the same thing in both.

## From Anna’s old notebook. The Smachno menu

Iryna wants one serving of every item for a tasting. Borscht costs 120 UAH, fish soup 90 and uzvar 35. The total comes to 245 UAH. Then Drinks gets a Hot drinks subsection with tea at 40 UAH. Can you spot the addition that will fail in the first version?

```python
simple_menu = {"First courses": {"Borscht": 120, "Fish soup": 90}, "Drinks": {"Uzvar": 35}}


def total(menu):
    return sum(sum(section.values()) for section in menu.values())


print(total(simple_menu))
simple_menu["Drinks"]["Hot drinks"] = {"Tea": 40}
try:
    print(total(simple_menu))
except TypeError as error:
    print("TypeError:", error)
```

```text
245
TypeError: unsupported operand type(s) for +: 'int' and 'dict'
```

The inner sum tries to add the price of uzvar to a dictionary of hot drinks. What should a dish and a section each return for the tasting?

## A dish and a section answer the same question

```python
class Dish:                                     # Leaf
    def __init__(self, name, price):
        self.name, self._price = name, price

    def price(self):
        return self._price

    def count(self):
        return 1


class Category:                                 # Composite
    def __init__(self, name, *children):
        self.name = name
        self.children = list(children)

    def price(self):
        return sum(child.price() for child in self.children)

    def count(self):
        return sum(child.count() for child in self.children)


hot = Category("Hot drinks", Dish("Tea", 40))
drinks = Category("Drinks", Dish("Uzvar", 35), hot)
first = Category("First courses", Dish("Borscht", 120), Dish("Fish soup", 90))
menu = Category("Borscht & Co", first, drinks)

for node in (menu, drinks, Dish("Borscht", 120)):  # the same call for all of them
    print(f"{node.name}: dishes: {node.count()}, price: {node.price()} UAH")
```

```text
Borscht & Co: dishes: 4, price: 285 UAH
Drinks: dishes: 2, price: 75 UAH
Borscht: dishes: 1, price: 120 UAH
```

A dish is a leaf. A category is a group. Only the group needs children. Both answer `price()` and `count()`.

### Did we actually test the count?

“Two drinks,” Anna said. “What if I’d just taken the length of the list?”

“Also two.”

“Those envelopes again.”

Add coffee at 50 UAH to Hot drinks. Before you run the code, give two numbers. How many immediate children does Drinks have? How many servings will Iryna get from that section?

```python
hot.children.append(Dish("Coffee", 50))
assert len(drinks.children) == 2
assert drinks.count() == 3
assert drinks.price() == 125
assert (menu.count(), menu.price()) == (5, 335)
empty = Category("—")
assert empty.count() == empty.price() == 0
print(len(drinks.children), drinks.count(), drinks.price())
```

```text
2 3 125
```

## Shorter: recursion without classes

If all you need from the tree is one sum, a function is enough. It also asks every node the same question:

```python
def tree_total(node):
    # the price of a dish
    if isinstance(node, int):
        return node
    return sum(tree_total(child) for child in node.values())


print(tree_total(simple_menu))
```

```text
285
```

## Composite: roles and diagram

| Card | |
|---|---|
| **Intent** | Work with a "part–whole" tree as if every node were a single object |
| **Task in "Smachno + Taxi"** | A restaurant menu ([Recursion](https://nikoriak.dev/python-fundamentals/en/03_functions/10_recursion/)): categories contain dishes and subcategories. We need the price and the number of dishes of any branch, and in the same way for a dish and for a category |
| **Participants** | `Component` (the shared interface: `price()`, `count()`); `Leaf` (a dish); `Composite` (a category: holds children, delegates to them and combines the results) |
| **When to use it** | the data is a tree: a menu, a file system, the structure of an organization, nested discounts, HTML |
| **When not to use it** | the structure is flat |
| **The Pythonic way** | a recursive function over nested `dict`/`list` objects (recursion) if there is little behavior; classes when the nodes have many operations |

**The canonical GoF structure:**

```mermaid
classDiagram
    direction LR
    class Component {
        <<interface>>
        +operation()
    }
    class Leaf {
        +operation()
    }
    class Composite {
        -list children
        +operation()
        +add(component)
    }
    Component <|.. Leaf
    Component <|.. Composite
    Composite o-- "0..*" Component : children
```

**The tasting menu before coffee is added**

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    M["menu : Category · Borscht & Co"]
    F["first : Category · First courses"]
    D["drinks : Category · Drinks"]
    B["borsch : Dish · Borscht, 120"]
    S["soup : Dish · Fish soup, 90"]
    U["uzvar : Dish · Uzvar, 35"]
    H["hot : Category · Hot drinks"]
    T["tea : Dish · Tea, 40"]
    M --> F
    M --> D
    F --> B
    F --> S
    D --> U
    D --> H
    H --> T

    class M,F,D,H decision
    class B,S,U,T success
```

## Check your understanding

<details markdown="1">
<summary>Why does a dish need a <code>count()</code> that always returns 1?</summary>

So that a category can ask everyone in the same way and never check the type with `isinstance`.

</details>

<details markdown="1">
<summary>How much does an empty category cost?</summary>

0: the `sum` of an empty sequence is zero. No separate check is needed.

</details>

<details markdown="1">
<summary>What happens if a category is added to itself by mistake?</summary>

`price()` calls itself without end, and Python stops it with `RecursionError`. A tree must not contain cycles.

</details>

### Try it without the menu

1. **Family archive.** A flash drive holds a 3 MB photo and a folder with two photos of 2 and 5 MB. Write the answer to the same question on each item. What changes if you put the folder inside an empty folder?
2. **School concert.** A four-minute solo opens the show. A block of two acts lasting three and five minutes follows. Allow one minute for a scene change between consecutive acts, including the transition from the solo to the block. Where would you lose a minute by simply adding up the children’s durations?
3. **Guest list.** Mariia signed up with both the choir and the theatre group. Both groups were invited. Can you add their head counts to order one chair per person?

<details markdown="1">
<summary>Compare your reasoning with Anna’s</summary>

Measure the size of the file contents. The folder reports 7 MB and the full collection reports 10 MB. Another folder around the first leaves the answer unchanged.

The block takes 3 + 1 + 5 = 9 minutes. The show takes 4 + 1 + 9 = 14 minutes. Each nonempty group adds its own transitions between adjacent items. That accounts for the change from the solo to the block. Here every block contains at least one act.

For the chairs, Anna would ask each group for a set of guest IDs. A person returns a set containing a single ID. A group takes the union of the sets. The organiser counts the members of the resulting set. Adding the head counts would count Mariia twice.

</details>

Anna sent Maksym a photo of the page with the borscht.

“Remember what’s on the back?”

“Don’t turn it over. I was working out taxi fares.”

She turned the page. In tiny letters beside the night rate he’d written “ask Anna if she likes dogs.”

“When were you planning to ask?”

“Is now a good time?”

**Next.** A box combines answers from its contents. What if we want to change the fare of a single ride, adding a pet fee and a night rate? See [Decorator](decorator.md#night-fare).

<!-- links -->

## Related pages and links

- **In this book:** [Visitor Pattern in Python: Example with singledispatch](../behavioral/visitor.md) · [Interpreter Pattern in Python: a Small Rule Language](../behavioral/interpreter.md) · [Iterator Pattern in Python: Example with a Generator](../behavioral/iterator.md)
- **Python Fundamentals:** [Recursion, merge sort and backtracking](https://nikoriak.dev/python-fundamentals/en/03_functions/10_recursion/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/composite)
