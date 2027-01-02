---
title: "Adapter vs Decorator vs Proxy vs Facade in Python"
description: "Compare Adapter, Decorator, Proxy and Facade in Python through a café breakfast, a code review and four flood map requirements. Includes runnable examples."
---

# Adapter vs Decorator vs Proxy vs Facade in Python

## Tuesday. What would they pay us to put back? { #intent }

The next morning the cursor was still blinking beneath [Maksym’s comment](proxy.md#menu-calls).

“Decorator,” Anna had written.

“Proxy?”

Anna typed “You taught me this yourself” and deleted it. She opened the code instead. For the sake of the argument she renamed the class `Wrapper`.

“It does what the menu service does, with one extra attempt after a timeout. We added a retry. Decorator. What’s there to discuss?”

Try answering Maksym before running the code. The partner in this exercise times out on the first request. We’re only reading a menu.

```python
class Wrapper:
    def __init__(self, inner):
        self.inner = inner

    def menu(self, restaurant):
        try:
            return self.inner.menu(restaurant)
        except TimeoutError:
            return self.inner.menu(restaurant)


class Partner:
    def __init__(self):
        self.calls = 0

    def menu(self, restaurant):
        self.calls += 1
        if self.calls == 1:
            raise TimeoutError
        return ("Tea", "Cake")


partner = Partner()
print(Wrapper(partner).menu("Park"))
print(partner.calls)
```

```text
('Tea', 'Cake')
2
```

“Two attempts,” Anna said over the phone.

“Who decides how many times we get to bother the partner?”

“The wrapper. So it controls calls to the service. Proxy, then.”

“Has it stopped adding a retry?”

Anna shut her eyes. When she opened them, the same class was still on the screen.

She pulled two cards towards her. On one she wrote “Adds a retry”. On the other, “Decides whether to call again”. She tried crossing out the first. Then the second.

“I can defend both answers with the very same line. Give me ten more tests counting the calls and I’ll know what the code does. I still won’t know why we put it here.”

Maksym was quiet. Anna thought the call had dropped.

“Still there?”

“Yes. Waiting for you to ask for the one thing I didn’t send you.”

> You have the code, its output and a trace of every call. What other document would you ask for in a review?

“Send me the original request.”

Maksym sent two short briefs. One had come from Iryna. He’d made up the other over breakfast.

1. “I want to turn retries on for selected menu sources. During testing I need to remove retries while keeping logging.”
2. “All access to the partner must go through one representative. It decides whether a second attempt is allowed. Neither the page nor the bot should contact the partner independently.”

Anna reread the code.

“If I remove this class in the first case, I lose one optional feature. In the second, I lose the place where we agreed to control access. And the class alone can’t guarantee that second requirement. Show me who got a direct reference to the partner.”

“So what do we call it?”

“First tell me what Iryna would pay us to put back if I accidentally threw it away.”

“The option to remove retries separately from logging.”

“Then I’m keeping **Decorator** for her brief. For yours I’d choose **Proxy** and check how the clients are wired up. Yesterday I just guessed right.”

She wrote one question on the back of both cards. **If we remove this object, what problem will the caller have to solve all over again?**

## Four wrappers around one kitchen

Over breakfast at Smachno, Solomiia set a paper bag on their table. Taras had written “Until eleven” on it. Inside was a cookie.

“He brought me flowers yesterday and today I’m reading the small print,” she said. “It’s past eleven. Can I still get a latte?”

Anna turned the bag over and wrote down four requests from the Smachno staff.

- **Cashier.** “My till already calls `cook("croissant")`. The old oven takes only a programme number and a duration in minutes. The till has to stay as it is.”
- **Barista.** “Let me add a cookie to a finished drink. Tomorrow I might drop the gift and keep the latte recipe.”
- **Manager.** “After closing time, no new order should reach the kitchen.”
- **Waiter.** “I’d like to order breakfast in one go. Right now I have to remember where to get the drink and where to get the pastry.”

Pick a pattern for each request first. Then match them to classes `A`, `B`, `C` and `D`. A successful call returns a tuple of items. The comma in `(dish,)` makes a one-item tuple. Run the blocks in order.

```python
class Kitchen:
    def __init__(self):
        self.calls = []

    def cook(self, dish):
        self.calls.append(dish)
        return (dish,)


class OldOven:
    def start(self, code, minutes):
        if (code, minutes) != (7, 12):
            raise ValueError("unknown program")
        return "croissant"


class A:
    def __init__(self, oven):
        self.oven = oven

    def cook(self, dish):
        programs = {"croissant": (7, 12)}
        return (self.oven.start(*programs[dish]),)


class B:
    def __init__(self, inner):
        self.inner = inner

    def cook(self, dish):
        return self.inner.cook(dish) + ("cookie",)


class Closed(Exception):
    pass


class C:
    def __init__(self, inner, is_open):
        self.inner = inner
        self.is_open = is_open

    def cook(self, dish):
        if not self.is_open():
            raise Closed
        return self.inner.cook(dish)


class D:
    def __init__(self, drinks, pastry):
        self.drinks, self.pastry = drinks, pastry

    def breakfast(self):
        return self.drinks.cook("latte") + self.pastry.cook("croissant")


kitchen = Kitchen()
pastry = A(OldOven())
drinks = C(B(kitchen), lambda: True)
print(D(drinks, pastry).breakfast())
```

```text
('latte', 'cookie', 'croissant')
```

<details markdown="1">
<summary>How Anna checked by removing one class at a time</summary>

Without `A` the till needs to know that a croissant takes programme 7 for 12 minutes. Anna named it `OvenAdapter`.

Without `B` you still get a latte but lose the cookie. That’s `WithGift`, a Decorator.

Without `C` the kitchen gets requests after closing. That’s `OpenHours`, a protection Proxy. Here it guards the drinks service. To cover separate pastry orders, guard the oven entry point too.

Without `D` the waiter coordinates two steps again. That’s `BreakfastCounter`, a Facade. It receives both dependencies from outside and can use an Adapter, a Decorator and a Proxy together.

</details>

## The whole difference in one table

| Pattern | What the caller needs | What to check |
|---|---|---|
| [Adapter](adapter.md) | Fit an incompatible component to a familiar interface | Are arguments and results translated correctly? |
| [Decorator](decorator.md) | Add an option to an existing operation | Can we remove the option and keep the basic operation? |
| [Proxy](proxy.md) | Entrust access to a service to another object | Who decides whether to contact the service now? |
| [Facade](facade.md) | Run a whole procedure through a simple entry point | Which steps can the caller now forget? |

Counting constructor arguments won’t get us far. Both `C` and `D` take two dependencies. Only one takes charge of putting breakfast together.

```mermaid
flowchart TD
    Q{"What would the caller lose?"}
    Q -->|"Compatibility"| A[Adapter]
    Q -->|"An optional feature"| B[Decorator]
    Q -->|"Access control"| C[Proxy]
    Q -->|"A simple entry point"| D[Facade]
```

## Decorator or Proxy: can the wrapper refuse

“What if I put the gift on the outside?” Solomiia slid the bag towards Anna. “Do I at least get a cookie after closing?”

Anna nodded at first. Then she covered the addition of the cookie in `B` with her finger.

“What am I going to add it to if the kitchen never returns a result?”

Try both orders. The second number on each line counts calls to the kitchen.

```python
for wrap in (lambda k: C(B(k), lambda: False),
             lambda k: B(C(k, lambda: False))):
    k = Kitchen()
    try:
        wrap(k).cook("latte")
    except Closed:
        print("closed", len(k.calls))
    else:
        raise AssertionError("unexpected order")
```

```text
closed 0
closed 0
```

The `Closed` exception interrupts the expression. An outer `B` gets no tuple to add a cookie to. If refusal were an ordinary tuple like `("closed",)`, one order really would produce `("closed", "cookie")`. To predict the effect of rearranging wrappers, find out how the system signals refusal.

**Now change one requirement.** The café serves drinks all day. The gift is available only before 11 a.m. Does one `if` turn a Decorator into a Proxy?

```python
class MorningGift:
    def __init__(self, inner, hour):
        self.inner, self.hour = inner, hour

    def cook(self, dish):
        result = self.inner.cook(dish)
        if self.hour() < 11:
            return result + ("cookie",)
        return result


for hour in (10, 11):
    k = Kitchen()
    gift = MorningGift(k, lambda: hour)
    print(gift.cook("latte"), len(k.calls))
```

```text
('latte', 'cookie') 1
('latte',) 1
```

The kitchen made a latte both times. Only the gift changed. For this brief `MorningGift` is still a Decorator. Refusing all orders after eleven would require an access rule.

## Adapter or Facade

The photo lab takes measurements in millimetres. Anna’s app uses centimetres. Something needs to translate 10 × 15 into 100 × 150. That’s an Adapter’s job.

“Print the third frame” might involve selecting the original, checking the dimensions, printing and sending a collection notice. A Facade can coordinate those steps and use that same Adapter inside.

## Adapter or Bridge

If an existing printer can’t understand the application’s commands, they need translating. If layouts and output methods need to vary independently, think of [Bridge](bridge.md). The age of the classes alone won’t tell you which to choose.

## Check your understanding

### One flood map, four changes

1. The provider accepts longitude then latitude. The existing client supplies latitude then longitude.
2. A scale bar can be added to the finished image while keeping the same `render()` method.
3. A large raster should be opened only when the first read is requested.
4. A hydrologist wants to call `export_map(basin, time)`. Finding data, checking timestamps, clipping and exporting are currently manual steps.

<details markdown="1">
<summary>Check the intent and design a test for each case</summary>

1. **Adapter.** For latitude 48 and longitude 25 the provider should receive `(25, 48)`. Equal numbers would hide the mistake.
2. **Decorator.** Check that you can get the same frame without the scale bar.
3. **Proxy.** Before the first read the open count should be zero. Two consecutive reads through the same object need one open if it keeps the raster open.
4. **Facade.** Check that the caller needs only a basin and a time. If that hour is missing, the map must never be exported under the wrong timestamp.

</details>

Maksym put an envelope on the table. In the photograph their sleeves touched. The empty path stretched all the way to the edge of the print.

“You kept the whole path.”

“You asked me to.”

Anna turned the print over and wrote “Tuesday” in blue pencil. After a moment she added “Finally in the same frame.”

Solomiia turned in the doorway.

“If I’ve ordered breakfast and change my mind while the oven’s warming up, who tells the barista?”

Anna picked up the paper bag. None of the four requests had an answer for that.

**Next.** Who decides whether an order can still be cancelled, and who needs to hear about it? [Behavioral patterns](../behavioral/index.md#breakfast).

<!-- links -->

## Related pages and links

- **In this book:** [Adapter Pattern in Python: Example and UML](adapter.md) · [Decorator Pattern in Python: Example and @decorator](decorator.md) · [Proxy Pattern in Python: Cache and Access Control Example](proxy.md) · [Which Design Pattern to Use: a Table from Problem to Pattern](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Decorator — record a successful quote](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_03_decorator/)
