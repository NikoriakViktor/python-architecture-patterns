---
title: "Template Method Pattern in Python: Example and UML"
description: "The Template Method pattern in Python: a shared order of steps and different details. An abstract class, UML and a function that takes the steps."
---

# Template Method Pattern in Python: Example and UML

## Thursday. Two empty reports { #empty-reports }

Iryna smoothed out [the printout](strategy.md#rates) on the table.

“This one says ‘no data’. What do I tell dispatch about the other one?”

“Give me a moment. When I worked at Smachno, I added the check to the restaurant report and forgot the drivers. I’ll copy those two lines.”

“Solomiia wants a report on returned crates tomorrow. Will you copy them for her too?”

“I think I can manage three copies.”

Anna selected the two lines. Before pasting, she ran both functions with empty lists.

> Which line will Python try to execute before it even builds the second heading? Who can `max` pick if there are no drivers?

```python
def restaurant_report(rows):
    # Iryna's request
    if not rows:
        return "=== Report ===\nno data"
    return "=== Report ===\n" + ", ".join(f"{d}: {n}" for d, n in rows)


def driver_report(rows):
    best = max(rows, key=lambda r: r[1])
    return f"=== Drivers ===\nmost rides: {best[0]}"


print(restaurant_report([]))
try:
    print(driver_report([]))
except ValueError:
    print("ValueError")
```

```text
=== Report ===
no data
ValueError
```

“Hang on,” Iryna said. “Yesterday a driver came in for a shift and had no rides. Will you leave her out too?”

Anna wrote `[]` and `[("Maria", 0)]` on two scraps of paper.

“Here I know nothing about Maria. Here I know she had zero rides. I need to check whether there are any rows. Fine, I’ll put that check in a function.”

She wrote `is_empty(rows)`, called it in two places and slid the keyboard over to Iryna.

“Try adding Solomiia’s report.”

Iryna typed a heading, added up the crates and paused.

“Where do I call your check?”

Anna stared at the cursor after the calculation.

“Too late. This is where the drivers’ report would have crashed.”

She pulled the keyboard back but didn’t type.

“I’ve written **how** to check once. I still have to remember **when** to check every single time. I could write one huge function. Then it would need to know about borshch, rides and crates. Leave three little ones and somebody will forget the check again. How do I let Solomiia write the calculation without making her responsible for starting it at the right moment?”

Maksym picked up a blank crate return form.

“When you give this to a new volunteer at the foundation, what do they fill in?”

“Batch number, crate count, signature.”

“Where do they write down the steps for checking in a batch?”

“Nowhere. It’s already printed.”

Anna flipped the form over. Down the left side she wrote “get the rows”, “prepare the heading”, “check for rows”. Below that she drew two arrows. One led to “no data”, the other to an empty rectangle.

“Iryna, fill in what to do with the drivers.”

“Find whoever made the most trips.”

“Now give me an empty list.”

Iryna traced the first arrow with her finger. Her finger never reached the rectangle she’d filled in.

“Oh!” Anna took back the form. “Give everyone a single `run()`. It’ll call the right calculation when it gets to that box. All Solomiia has to tell us is where to get the rows and what to calculate. She doesn’t even need to know how we label an empty report.”

Anna had discovered **Template Method**. She put the sequence in a base class. Subclasses fill in the parts that vary from report to report.

## The order in the parent, the details in the children

In this example `load()` returns a list. The names and figures are illustrative. Run the blocks in order.

> Find the class that defines `run()`. Now imagine that `self` is a drivers’ report. Where will Python find `header()`? What about the restaurant report?

```python
from abc import ABC, abstractmethod


class DailyReport(ABC):
    def run(self):
        rows = self.load()
        title = self.header()
        body = self.summarize(rows) if rows else "no data"
        return f"{title}\n{body}"

    @abstractmethod
    def load(self): ...

    @abstractmethod
    def summarize(self, rows): ...

    def header(self):                            # a hook: it has default behavior
        return "=== Daily report ==="


class RestaurantReport(DailyReport):
    def load(self):
        return [("borscht", 14), ("varenyky", 9)]

    def summarize(self, rows):
        return ", ".join(f"{dish}: {n}" for dish, n in rows)


class DriverReport(DailyReport):
    def load(self):
        return [("Taras", 11), ("Maria", 15)]

    def summarize(self, rows):
        best = max(rows, key=lambda r: r[1])
        return f"most rides: {best[0]} ({best[1]})"

    def header(self):
        return "=== Drivers ==="


print(RestaurantReport().run())
print(DriverReport().run())
```

```text
=== Daily report ===
borscht: 14, varenyky: 9
=== Drivers ===
most rides: Maria (15)
```

Anna covered both examples of output with her hand.

“Now show me the one we’re sitting here for,” Iryna said.

Anna blushed. Once again she’d only tested days when everyone had worked.

### Will the finger reach the rectangle?

For this test Anna changed only the source of the rows. Each test report inherits its heading and calculation from the corresponding report. Predict the result of each call before reading the output.

```python
class EmptyRestaurant(RestaurantReport):
    def load(self):
        return []


class EmptyDrivers(DriverReport):
    def load(self):
        return []


class QuietShift(DriverReport):
    def load(self):
        return [("Maria", 0)]


for report in (EmptyRestaurant(), EmptyDrivers(), QuietShift()):
    print(report.run())
```

```text
=== Daily report ===
no data
=== Drivers ===
no data
=== Drivers ===
most rides: Maria (0)
```

“Why does Maria have the most rides if she has zero?”

“She’s the only one on the list. We can change that wording in `DriverReport.summarize()`. The restaurant won’t see any difference.”

Anna circled three places on the form.

- The **required steps** `load()` and `summarize(rows)` carry the `@abstractmethod` decorator. Each concrete class needs an implementation of each step, its own or an inherited one.
- An **optional extension point with a default** is called a *hook*. The restaurant kept the standard `header()`. Dispatch replaced it.
- The **shared sequence** lives in `run()`. We agree to inherit it unchanged. Python’s `ABC` alone doesn’t prevent overriding it.

Control now flows from the general method to the individual steps. This direction of control is sometimes called the Hollywood principle. Anna remembered Iryna’s finger. Whoever traces the route through the form decides when to call the calculation.

### What if the file won’t open?

“Would that say ‘no data’ too?” Iryna asked.

“Imagine me telling Marta Petrivna that no crates came back because I couldn’t open the register.”

In this exercise a read error must reach the code that runs the report. The caller can explain what went wrong or offer a retry. An empty list means the source was read successfully.

```python
class MissingFile(DriverReport):
    def load(self):
        raise FileNotFoundError("rides.csv")


try:
    print(MissingFile().run())
except FileNotFoundError as error:
    print(type(error).__name__, error)
```

```text
FileNotFoundError rides.csv
```

## Shorter: a function that takes the steps

“Remember how I passed a [rate](strategy.md#rates) to the calculator? What if we just pass two functions here?”

Anna kept the sequence in an ordinary function. This works well when the steps already exist as functions. Here `load` returns a list and `summarize` supplies the operation for nonempty rows.

```python
def report(title, load, summarize):
    rows = load()
    body = summarize(rows) if rows else "no data"
    return f"=== {title} ===\n{body}"


print(report("Drivers", load=lambda: [], summarize=lambda rows: max(rows)))
```

```text
=== Drivers ===
no data
```

With [Strategy](strategy.md#rates), Anna was asking which formula to choose. Here she wants to know who guarantees the check happens **before** the calculation. Both decisions can coexist. For instance, a drivers’ report could let the caller rank drivers by trip count or distance covered.

### Try it without Python

**Photo lab.** Open a file and check that the image can be read. Then prepare a passport photo or a postcard. Finally save the result. Should every border designer be responsible for the check? Which step could do nothing by default?

**River gauge.** Solomiia gets three daily series of water levels. The first is empty, the second has a reading of 0 cm and the third contains only missing values. Is `if rows` enough before calculating the maximum?

<details markdown="1">
<summary>What Anna kept on the form</summary>

In the lab the shared method opens the file, checks the result and saves the finished image. Cropping depends on the format. Adding a border could be a hook that does nothing by default.

At the gauge we need another shared step. Remove missing values according to the source’s conventions, then check whether any usable measurements remain. Keep zero. Neither the first nor the third series has a maximum, but the reasons differ. Show them separately.

</details>

## Template Method: roles and diagram

| Card | |
|---|---|
| **Intent** | The base class sets the **skeleton of an algorithm**, and subclasses override separate steps without changing their order |
| **Task in "Smachno + Taxi"** | Daily reports for restaurants and for drivers: both "load → heading → check → summary or empty message → format", and only the data and the format differ |
| **Participants** | `AbstractClass` (the template method with the order of the steps; abstract steps; optional "hooks" with default behavior); `ConcreteClass` (implements the steps) |
| **When to use** | several algorithms with the same sequence and different details; frameworks (Django `View.dispatch` → `get`/`post`, `unittest.TestCase` → `setUp`/`test_*`/`tearDown`) |
| **When not to use** | the steps differ a lot: a composition of strategies is more flexible |
| **Pythonic** | a skeleton function that takes the steps as functions; context managers (`with`) are the template "prepare → act → clean up" |
| **Layer** | use cases, frameworks |

```mermaid
classDiagram
    direction LR
    class DailyReport {
        <<abstract>>
        +run() str
        +load() list*
        +summarize(rows) str*
        +header() str
    }
    class RestaurantReport {
        +load() list
        +summarize(rows) str
    }
    class DriverReport {
        +load() list
        +summarize(rows) str
        +header() str
    }
    DailyReport <|-- RestaurantReport
    DailyReport <|-- DriverReport
```

```mermaid
flowchart TD
    R["run()"] --> L["load()"]
    L --> H["header()"]
    H --> Q{"Any rows?"}
    Q -->|Yes| S["summarize(rows)"]
    Q -->|No| E["No data"]
    S --> O["Format report"]
    E --> O
```

## Check your understanding

<details markdown="1">
<summary>You forget to write <code>summarize</code>. When does Python tell you?</summary>

When the report is created: `TypeError`, because an abstract method is not implemented. It never gets to `run()`.

</details>

<details markdown="1">
<summary>How do you decide between an abstract step and a hook?</summary>

If there is no sensible default, the step is abstract. If there is one, it is a hook.

</details>

<details markdown="1">
<summary>One report needs the steps in a different order. What do you do?</summary>

Do not override `run`: then nothing is left of the template. Build that report from separate functions.

</details>

**Change one requirement.** Solomiia wants the total number of crates returned. Add `CrateReport` without editing `run()`. Test `[]`, `[("A", 0)]` and `[("A", 6), ("B", 2)]`. Expect the no-data message, 0 and 8. If only this report needs a note after the summary, where would you add a hook? Should the note appear on an empty report?

## Friday. In the margins

At ten Maksym was already on the bench. A corner of the card with his handwriting stuck out of the book.

“Today I’m listening,” Anna said.

He started one sentence before the place she’d stopped yesterday. Anna was about to correct him when she remembered how she always reread the previous sentence to find her way back into a conversation.

A tiny owl sat in the margin by the first paragraph. In a different pencil someone had drawn a second cup beside it.

Solomiia explained later in a message. “The owl’s mine. Taras said a whole book was a long way to read alone.”

“Did you notice you’ve already turned two pages?” Anna asked.

“Shall I stop?”

She held the page down against the wind.

“Keep reading.”

Back at Bread Basket, Anna found Solomiia at her desk. Iryna had sent two old labels from Smachno, one for a dish and one for a drink.

Marta Petrivna put a list of donated lunches beside them. “I need a packing sheet for the volunteers and a breakdown by portion and bottle for the report. Can you get both from the same list?”

**What comes next.** [How do we add a new operation across different menu items? Visitor](visitor.md#packing).

<!-- links -->

## Related pages and links

- **In this book:** [Strategy Pattern in Python: Example Instead of if/elif](strategy.md) · [Factory Method Pattern in Python: Example and UML](../creational/factory_method.md)
- **Python Fundamentals:** [Template method — share the order of operations](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_01_template_method/) · [Context managers and cleanup](https://nikoriak.dev/python-fundamentals/en/04_program/07_context_managers/)
- **Python documentation:** [`abc`](https://docs.python.org/3/library/abc.html) · [`contextlib`](https://docs.python.org/3/library/contextlib.html)
- **Read more:** [Refactoring Guru](https://refactoring.guru/design-patterns/template-method)
