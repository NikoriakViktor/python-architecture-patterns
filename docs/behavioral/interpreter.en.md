---
title: "Interpreter Pattern in Python: a Small Rule Language"
description: "The Interpreter pattern in Python: a small language of rules, an expression tree and evaluation without eval. An example and UML."
---

# Interpreter Pattern in Python: a Small Rule Language

## Wednesday. Does Maksym get a discount? { #daytime-vip }

At ten Anna arrived at Smachno for breakfast with Maksym. At her seat she found the [envelope](command.md#two-drinks) at her place. There was a tick beneath “Return to Anna”. Maksym sat opposite her. He hadn’t ordered the second coffee yet.

“Why wait?”

“Just once I wanted to have breakfast with you while the coffee was still hot.”

Anna put her phone away. They’d finished their syrnyky by the time Iryna brought over yesterday’s two offers. Overnight she’d combined them into one.

“At night on orders over 500 hryvnias or for VIPs.”

“Finally,” Anna said. “One line. Swap the words for symbols and we’re done.”

“Work mine out, then,” Maksym said. “Suppose I’m a VIP. It’s morning. The bill is two hundred.”

“You get the discount.”

“Why?” Iryna looked surprised. “I wrote ‘at night’.”

> Underline the words you think “at night” applies to. Would Anna agree with you?

Start with ordinary Python. The `night` flag tells us whether it’s night, `total` is the bill in hryvnias and `vip` is the guest’s status. Run all five blocks in order in one session.

```python
night, total, vip = False, 200, True
print((night and total > 500) or vip)
print(night and (total > 500 or vip))
```

```text
True
False
```

“What about midnight?” Anna asked.

“Then yes.”

“No VIP card, but a bill of six hundred?”

“At night, yes.”

Both versions agreed on every night-time example. Anna almost crossed out the first one. Then she remembered that Solomiia had asked last week for a separate all-day discount for regulars.

“If I always put the parentheses where Iryna wants them, how will Solomiia write her rule? If I leave it open, how will the program know whose reading to use? Same words. Same number. I even know how much Maksym paid. What am I missing?”

She read the sentence aloud again. First she paused after “five hundred”. Then she paused just before “on orders”. Iryna nodded only the second time.

“Now try saving a pause in a computer,” Anna said, closing her notebook.

Maksym slid the envelope over.

“What would you put inside if the envelope already said ‘Open only at night’?”

Anna took two receipts. She wrote “total over 500” on one and “VIP” on the other. She slipped both into the envelope.

“Either one will do. But I can only get to them at night.”

She pulled VIP out and laid it beside the envelope.

“This way you’d get the discount right now. I needed a way to show what goes inside what.”

## A rule as a tree

Anna drew both versions. Cover the bottom of each drawing. What final question decides the outcome for the whole order?

`(night and total > 500) or vip`

```mermaid
flowchart TD
    O[Or] --> A[And]
    O --> V[vip]
    A --> N["night"]
    A --> G["total > 500"]
```

`night and (total > 500 or vip)`

```mermaid
flowchart TD
    A[And] --> N["night"]
    A --> O[Or]
    O --> G["total > 500"]
    O --> V[vip]
```

In the first tree one successful branch is enough. In the second it has to be night. Iryna picked the second and wrote `night and (total > 500 or vip)` on the envelope herself.

“What if there’s another envelope inside?” Maksym asked.

“Each one still answers yes or no. I don’t care if it holds one question or a whole dinner’s worth.”

This is our old friend [Composite](../structural/composite.md). A leaf checks a simple condition. The node above it combines answers. The top node is called the **root**. It sits at the top of the picture but gives the final answer.

### Build the tree by hand first

`Flag` reads a Boolean value. `Above` compares the bill with a threshold. `And` and `Or` each hold two expressions. Every node has an `evaluate(ctx)` method. The dictionary `ctx` supplies the values for a particular order.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Flag:
    name: str

    def evaluate(self, ctx):
        return ctx[self.name]


@dataclass(frozen=True)
class Above:
    limit: int

    def evaluate(self, ctx):
        return ctx["total"] > self.limit


@dataclass(frozen=True)
class And:
    left: object
    right: object

    def evaluate(self, ctx):
        return self.left.evaluate(ctx) and self.right.evaluate(ctx)


@dataclass(frozen=True)
class Or:
    left: object
    right: object

    def evaluate(self, ctx):
        return self.left.evaluate(ctx) or self.right.evaluate(ctx)


tree = And(Flag("night"), Or(Above(500), Flag("vip")))
day = {"night": False, "total": 200, "vip": True}
print(tree.evaluate(day))
print(tree.evaluate({**day, "night": True}))
```

```text
False
True
```

During the day the left child of `And` returns `False` and the right branch is skipped. Similarly, `Or` stops at the first `True`. In this exercise the till supplies validated data, two Boolean flags and a nonnegative whole number of hryvnias.

“Wonderful,” said Iryna. “And who’s going to write that `And(Flag(...))` of yours tomorrow?”

Anna took the pen out of her hand. Then she gave it back.

“You are. In your own words. We just need to agree on the words and the order they can go in.”

### How Anna discovered grammar

Iryna wrote “night”, then “vip”, then “total”. Anna asked how you could answer yes or no to “total”. Iryna added `> 500`.

They called the smallest self-contained condition an **atom**. Join atoms with “and” to make a group. Join groups with “or”. Put a whole expression in parentheses and it can act as a single atom at the next level.

```text
expression = group { "or" group }
group      = atom { "and" atom }
atom       = "night" | "vip" | "total" ">" number | "(" expression ")"
number     = one or more digits from 0 to 9
```

Quotes mark literal words and symbols. A vertical bar separates alternatives. Braces mean that the enclosed part can repeat zero or more times. Leave the braces out when writing an offer.

That agreement is a **grammar**. Without parentheses “and” binds more tightly than “or”, as in Python. The bare rule `night and total > 500 or vip` therefore gives the first tree. Iryna’s offer needs parentheses. The earlier version of this exercise used the opposite precedence. Add explicit parentheses to any saved mixed rules before moving them over.

### From text to a tree

First split the text into words and individual symbols. Each piece is a **token**. Skip whitespace. Keep unfamiliar symbols so the program can reject them.

```python
import re


def tokens(text):
    if len(text) > 200:
        raise ValueError("max 200")
    return re.findall(r"\w+|[^\w\s]", text)


offer = "night and (total > 500 or vip)"
print(tokens(offer))
```

```text
['night', 'and', '(', 'total', '>', '500', 'or', 'vip', ')']
```

Read the functions below alongside the grammar. `atom` reads one condition, `group` collects terms joined by “and”, and `expression` combines groups joined by “or”. The helper `take` checks the current token against the expected one and moves ahead one step. The `nonlocal` declaration lets it update the variable `current` shared by these functions.

When `atom` sees an opening parenthesis, it asks `expression` to read the nested expression. That’s where recursion comes in. We limit rules to 200 characters for this exercise.

```python
def parse(text):
    words = iter(tokens(text))
    current = next(words, None)

    def take(expected):
        nonlocal current
        if current != expected:
            raise ValueError(f"{expected!r} expected, got {current!r}")
        current = next(words, None)

    def atom():
        word = current
        if word in ("night", "vip"):
            take(word)
            return Flag(word)
        if word == "total":
            take("total")
            take(">")
            number = current
            if not number or not re.fullmatch(r"[0-9]+", number):
                raise ValueError("expected integer")
            take(number)
            return Above(int(number))
        if word == "(":
            take("(")
            node = expression()
            take(")")
            return node
        raise ValueError(f"expected condition, got {word!r}")

    def group():
        node = atom()
        while current == "and":
            take("and")
            node = And(node, atom())
        return node

    def expression():
        node = group()
        while current == "or":
            take("or")
            node = Or(node, group())
        return node

    result = expression()
    if current is not None:
        raise ValueError(f"unexpected token: {current!r}")
    return result


rule = parse(offer)
print(rule == tree)
print(rule.evaluate(day))
print(parse("night and total > 500 or vip").evaluate(day))
```

```text
True
False
True
```

The first `True` means the program built exactly the tree Anna assembled by hand. The next two lines take us back to breakfast. The parentheses changed who qualified.

Anna split the work in two. The **parser** turns text into a tree. The **interpreter** gives the nodes meaning through `evaluate`. We can build one tree and use it for many orders. That’s the **Interpreter** pattern.

### Iryna tests the result

“Exactly five hundred?”

“You wrote ‘over’. Let’s try 500 and 501.”

The last part tests nine invalid rules. Will the parser notice the typo in `night or vipp` even if it’s night?

```python
orders = [
    (False, 900, True),
    (True, 500, False),
    (True, 501, False),
    (True, 200, True),
]
for is_night, amount, is_vip in orders:
    ctx = {"night": is_night, "total": amount, "vip": is_vip}
    print(rule.evaluate(ctx))

bad = ["", "vipp", "night and", "(vip", "total >",
       "vip vip", "vip()", "night or vipp", "total >= 500"]
for text in bad:
    try:
        parse(text)
    except ValueError:
        continue
    raise AssertionError(text)
print(len(bad))
```

```text
False
False
True
True
9
```

Yes. It reads the **entire** expression first. Only then can evaluation skip an unnecessary branch. An unknown name, a missing parenthesis, an extra word or an attempt to call a function raises `ValueError`. Names are lowercase. No Python expressions are executed. The language understands only the constructs we explicitly defined.

Iryna can change a threshold or combine familiar conditions in a new way. For “birthday” we’d need to extend the language and get that information from the till. This rule determines eligibility. The discount amount is set separately.

## Interpreter: roles and diagram

| Role | In this example |
|---|---|
| Simple expressions | `Flag` and `Above` answer a question about one bill |
| Compound expressions | `And` and `Or` combine two subtrees |
| Context | `ctx` holds the night flag, bill total and VIP status |
| Client | The till gets a tree from `parse` and calls `evaluate` |

Two fixed offers would only need two functions. Here Iryna wants to change combinations frequently on her own. If the language grows to dozens of operators, consider a dedicated parser tool.

```mermaid
classDiagram
    direction LR
    class Expression {
        <<interface>>
        +evaluate(context)
    }
    class TerminalExpression {
        +evaluate(context)
    }
    class NonterminalExpression {
        -list~Expression~ parts
        +evaluate(context)
    }
    Client ..> Context
    Client --> Expression
    Expression <|.. TerminalExpression
    Expression <|.. NonterminalExpression
    NonterminalExpression o-- Expression
```

## Check your understanding

1. **Cinema.** “On weekdays for students or pensioners.” Draw two trees. Which visitor would distinguish them on Saturday?
2. **Library.** A book can be renewed if there are no holds and the reader has a valid card or special permission. Can permission override a hold? What would you ask the librarian?
3. **River gauge.** A practice filter should select only verified observations where the level crossed a threshold or a rapid rise was recorded. Where do the parentheses go to exclude an unverified rise?

<details markdown="1">
<summary>Compare your examples</summary>

A pensioner without a student card on Saturday distinguishes `(weekday and student) or pensioner` from `weekday and (student or pensioner)`.

Ask whether special permission allows renewal when someone has a hold. If a hold always takes priority, use `no_holds and (card or permission)`.

For the gauge try `verified and (above_threshold or rapid_rise)`. These are sketches of three other languages. Our till doesn’t know these names.

</details>

**Change one requirement.** Add “not vip”. Try a new `Not` node with one child. Let an atom start with `"not" atom` in the grammar. Compare `not vip and night` with `not (vip and night)` for a daytime guest.

Solomiia sent Anna a photo of two cups. Under one was the “For you” slip Taras kept in his phone case. Under the other was a second note. “And this one’s for you again.”

“Does he do that every morning now?”

“I got here first today.”

Anna turned her envelope over. Beneath the tick Maksym had added “Can I come tomorrow without an errand?”

She wrote “Yes” and for the first time all morning put nothing in parentheses.

Meanwhile Iryna opened a report. Instead of the names of available drivers she saw district names.

**Next.** How do we visit every driver when they’re grouped by district? [Iterator](iterator.md#bookmarks).

<!-- links -->

## Related pages and links

- **In this book:** [Composite Pattern in Python: a Tree Example with UML](../structural/composite.md) · [Visitor Pattern in Python: Example with singledispatch](visitor.md)
- **Python Fundamentals:** [Recursion, merge sort and backtracking](https://nikoriak.dev/python-fundamentals/en/03_functions/10_recursion/)
- **Python documentation:** [`ast`](https://docs.python.org/3/library/ast.html)
