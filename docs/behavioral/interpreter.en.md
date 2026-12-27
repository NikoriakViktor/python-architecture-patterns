---
title: "Interpreter Pattern in Python: a Small Rule Language"
description: "The Interpreter pattern in Python: a small language of rules, an expression tree and evaluation without eval. An example and UML."
---

# Interpreter Pattern in Python: a Small Rule Language

**In short.** An interpreter describes a small language with classes: every rule is a tree node with an `evaluate` method. This way promotion conditions can be written as text without releasing a new version of the program. For a large grammar take a ready parser, not this pattern.

Every week Iryna invents a new promotion: "at night, if the sum is over 500", "at night for vip customers". Every time Anna adds a function and deploys a new version.

```python
def promo_1(order):
    return order["night"] and order["total"] > 500


def promo_2(order):
    return order["night"] and order["vip"]


# Iryna asked for the third on Friday evening
PROMOS = [promo_1, promo_2]
order = {"night": True, "total": 620, "vip": False}
print([promo(order) for promo in PROMOS])
```

```text
[True, False]
```

> 🤔 **Predict first:** the functions work, but only a programmer can write them. Iryna can already say the rule in words. What bricks are all her promotions made of?

There are few of them: a comparison, "and", "or". If every brick gets its own class, a rule becomes **data** that Iryna types into a form and the program evaluates.

## A rule as a tree

The tree of the expression `night and (total > 500 or vip)`:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    A["And"] --> N["Var night"]
    A --> O["Or"]
    O --> G["Greater"]
    O --> V["Var vip"]
    G --> S["Var total"]
    G --> C["Const 500"]

    class A,O,G decision
    class N,V,S,C success
```

```python
class Var:
    def __init__(self, name):
        self.name = name

    def evaluate(self, ctx):
        return ctx[self.name]


class Const:
    def __init__(self, value):
        self.value = value

    def evaluate(self, ctx):
        return self.value


class Greater:
    def __init__(self, left, right):
        self.left, self.right = left, right

    def evaluate(self, ctx):
        return self.left.evaluate(ctx) > self.right.evaluate(ctx)


class And:
    def __init__(self, *parts):
        self.parts = parts

    def evaluate(self, ctx):
        return all(p.evaluate(ctx) for p in self.parts)


class Or:
    def __init__(self, *parts):
        self.parts = parts

    def evaluate(self, ctx):
        return any(p.evaluate(ctx) for p in self.parts)


def parse(text):                          # a tiny parser: "a and b", "a or b", "x > n"
    if " and " in text:
        return And(*(parse(p) for p in text.split(" and ")))
    if " or " in text:
        return Or(*(parse(p) for p in text.split(" or ")))
    if " > " in text:
        left, right = text.split(" > ")
        return Greater(Var(left), Const(int(right)))
    return Var(text)


# unlike in Python, "or" binds tighter here: night and (total > 500 or vip)
rule = parse("night and total > 500 or vip")
for ctx in ({"night": True, "total": 620, "vip": False},
            {"night": True, "total": 200, "vip": True},
            {"night": False, "total": 900, "vip": True}):
    print(ctx, "→", rule.evaluate(ctx))
```

> 🤔 **Predict first:** the total is only 200, but the customer is a vip and it is night. Does the promo apply?

```text
{'night': True, 'total': 620, 'vip': False} → True
{'night': True, 'total': 200, 'vip': True} → True
{'night': False, 'total': 900, 'vip': True} → False
```

<details markdown="1">
<summary>Check yourself</summary>

Yes. Inside the brackets there is an "or", so vip is enough, and the night condition holds too.

</details>

Classes that describe and evaluate a small language are called an **interpreter**. It is the same [composite](../structural/composite.md), only the nodes return true or false instead of a price.

## Interpreter: roles and diagram

| Card | |
|---|---|
| **Intent** | Describe the grammar of a small language with classes, and evaluate sentences of this language by walking a tree |
| **Task in "Smachno + Taxi"** | The marketing team writes the conditions of promotions itself: `night and (total > 500 or vip)`. We do not want to change the code for every promotion |
| **Participants** | `Expression` (the interface `evaluate(context)`); `TerminalExpression` (a leaf: a variable or a number); `NonterminalExpression` (`And`, `Or`, `Greater`: they contain other expressions); `Context` (the values of the variables) |
| **When to use** | a small, stable language: discount rules, search filters, spreadsheet formulas, queries |
| **When not to use** | the grammar is large: take a parser generator (`lark`) or a ready language (JSON rules, SQL) |
| **Pythonic** | the `ast` module already does this for Python; an expression tree is a Composite with an `evaluate` method |
| **Layer** | entities (rules) |

**The canonical GoF structure:**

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

<details markdown="1">
<summary>What would plain Python give for the third customer: <code>night and total > 500 or vip</code>?</summary>

`True`. In Python `and` binds more tightly, so vip would be enough even by day. Our language has other rules, and the marketing team must know it.

</details>

<details markdown="1">
<summary>A marketer mistypes the name of a variable. When does it show?</summary>

Only during evaluation: `ctx[self.name]` raises `KeyError`. It is better to check the names in `parse`.

</details>

<details markdown="1">
<summary>Why not just call <code>eval</code>?</summary>

`eval` runs any Python code that someone writes into a rule. Our tree can only compare and combine with "and" and "or".

</details>

**Change one requirement.** Iryna wants the condition "not vip". Which single class do you add, and what do you change in `parse`?

**What comes next.** A tree is walked with recursion. And how do you walk any collection without knowing how it is built: [iterator](iterator.md).

<!-- links -->

## Related pages and links

- **In this book:** [Composite Pattern in Python: a Tree Example with UML](../structural/composite.md) · [Visitor Pattern in Python: Example with singledispatch](visitor.md)
- **Python Fundamentals:** [Recursion, merge sort and backtracking](https://nikoriak.dev/python-fundamentals/en/03_functions/10_recursion/)
- **Python documentation:** [`ast`](https://docs.python.org/3/library/ast.html)
