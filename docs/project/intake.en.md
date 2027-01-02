---
title: "Building a charity information system. The first request"
description: "Anna and Solomiia build a request log at Bread Basket. See when a function is enough, recognise Strategy and test two ways of choosing the next call in Python."
---

# Who did we promise to call back?

*Bread Basket · Continuing project · 1*

On the next working morning after [the two packing lists](../behavioral/visitor.md#packing), Marta Petrivna put a phone on Anna’s desk. A scrap of white paper was tucked inside the clear case.

“At ten past nine I promised someone a call back. Do you know who?”

“Who’s supposed to call?”

“See? I can’t even remember who we’re supposed to call.”

While Solomiia went through the incoming calls, Anna opened her notebook. As the charity’s analyst she counted closed requests every Friday. She’d never had to account for the ones that hadn’t even made it onto the spreadsheet.

“Let’s start at my desk,” Solomiia said. “I take a call. What do I write down?”

Solomiia found the call and gave Marta Petrivna the number. That evening, once everyone had heard back, they replayed the morning using sample records. Index cards stood in for phones.

## The first entry

“A reference, the time it came in, how many kits they need. And a flag if the coordinator asks us to check something urgently. I’ll make one list. We’ll call people back in order.”

Anna wrote `RequestFactory` in the margin. She watched Solomiia enter a four and crossed out the name.

“What choice do I have to make about how to create this? We have one form. What I do care about is keeping the first entry if you accidentally type the same reference twice.”

**Run the blocks in order.** Our model covers one shift with one operator. All references are fictional. Contact details stay in a separate directory indexed by reference. For this exercise, the input types have already been checked. Time is in minutes after 9 a.m.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    ref: str
    minute: int
    kits: int
    urgent: bool = False


def register(book, request):
    if request.kits < 1:
        raise ValueError("kits")
    if request.ref in book:
        raise ValueError("duplicate")
    book[request.ref] = request


book = {}
register(book, Request("A-01", 10, 4))
print(list(book))
```

```text
['A-01']
```

“Where’s the queue?”

“There’s one person in it. Even I can’t get this wrong.”

## Five minutes later

At 9:15 another distribution point called. A driver was leaving in ten minutes. Could they send three kits with him? Marta Petrivna wanted them to call that point first.

```python
register(book, Request("B-02", 15, 3, urgent=True))
queue = sorted(book.values(), key=lambda r: r.minute)
print(queue[0].ref)
queue.sort(key=lambda r: not r.urgent)
print(queue[0].ref)
```

```text
A-01
B-02
```

“Done. The second one’s at the top now.”

“Can you show me who’s been waiting longest?” Marta Petrivna asked. “I’ll call them while Solomiia catches the driver.”

Anna clicked the time column again. On Solomiia’s screen, where they were sharing one view of the spreadsheet, the top row changed under her cursor.

“Wait. I nearly called yours.”

## Two first places

Anna took two sheets of paper and wrote “First” on each. A-01 on one, B-02 on the other. She started copying the quantities across.

“Turns out B-02 only needs two kits,” Solomiia said. “Which list should I correct?”

Anna covered both threes with her hands.

“If I keep one queue, one of you will see the wrong thing. If I keep two copies, you could promise different quantities. What am I supposed to store?”

She traced a third circle around the word “first”. Solomiia waited.

> Pause here. Did anything about A-01 change when the second distribution point called? Which piece of information actually needs correcting when the quantity changes?

Solomiia slipped the sheets out from under Anna’s hands and laid a narrow strip of paper on each.

“I keep two places in my book like this. Where Taras and I stopped and how far I’ve read ahead on my own.”

Anna moved both bookmarks onto a single sheet of requests.

“I was trying to write ‘first’ on the request itself. But ‘first’ is the answer to a question. Marta Petrivna asks one question and you ask another. I’ll keep one log. Each of you can tell it what to look for.”

## What to keep as a function

Anna corrected the one record. For now we replace it by hand. They still have to decide who can do this and where to keep the previous value.

```python
from dataclasses import replace
from typing import Callable

book["B-02"] = replace(book["B-02"], kits=2)


def oldest(r):
    return r.minute, r.ref


def urgent_first(r):
    return not r.urgent, r.minute, r.ref


def next_call(book, key: Callable):
    return min(book.values(), key=key, default=None)


for rule in (oldest, urgent_first):
    chosen = next_call(book, rule)
    print(chosen.ref, chosen.kits)
```

```text
A-01 4
B-02 2
```

Python compares tuples from left to right. For an urgent request, `not r.urgent` gives `False`, and `False < True`. Earlier times win next. Within the same minute, the lexicographically smaller reference wins. Our references all use the same format. This convention sets the order of phone calls. It says nothing about who qualifies for aid.

“So are you going to write two strategies after all?” Solomiia slid the notebook over.

“I already did. One line each.”

This is [**Strategy**](../behavioral/strategy.md). They need both selection rules at the same time. Either can be passed into the same operation. In Python, functions can play that role. Everyone agrees on one rule for `register`, so Anna kept it as a plain function. The `Request` class gives the data named fields.

## Try a third request

Another urgent request came in at 9:15. Predict what will happen if the records are imported in reverse order. Then check an empty log and a repeated reference with a different quantity.

```python
register(book, Request("C-03", 15, 7, urgent=True))
backwards = dict(reversed(list(book.items())))
assert next_call({}, oldest) is None
assert next_call(backwards, urgent_first).ref == "B-02"
assert next_call(book, oldest).ref == "A-01"
try:
    register(book, Request("A-01", 20, 99))
except ValueError as error:
    print(error)
assert book["A-01"].kits == 4
print(list(book))
```

```text
duplicate
['A-01', 'B-02', 'C-03']
```

**Your turn.** The warehouse needs to see the largest request to choose a box. Break ties by time, then reference. Add a rule without changing `register` or `next_call`. Would you need a new class if tomorrow the warehouse simply wanted the label to say “boxes” instead of “kits”?

<details markdown="1">
<summary>Compare your solution with Anna’s</summary>

```python
def largest(r):
    return -r.kits, *oldest(r)


print(next_call(book, largest).ref)
```

```text
C-03
```

The minus sign lets the same `min` find the largest quantity. For a different label, edit the text on screen. The selection rule stays the same.

</details>

[Source and tests](https://github.com/NikoriakViktor/python-architecture-patterns/tree/main/examples/bread_basket) · From the repository root run `python -m unittest discover -s examples/bread_basket`.

## Both bookmarks on the same page

Taras sent a photo of the open book. Above two hand-drawn cups he’d written “Missing one owl.”

*I’m seven pages ahead,* Solomiia admitted.

*I read those seven yesterday. I just like hearing you read aloud.*

Solomiia turned her phone face down. A moment later she turned it back over and read the message again.

Meanwhile Maksym sent Anna a picture of two red mittens in a shop window near the office where he and Dmytro were working on News Hub.

*Found ours. Think they sell them one at a time?*

*Buy the pair. I’ll hold your other hand.*

Anna smiled and went back to the log. Marta Petrivna had ticked “Reached” on card A-01. Anna left the completed request out of the trial selection.

```python
waiting = {ref: r for ref, r in book.items() if ref != "A-01"}
print(next_call(waiting, oldest).ref, next_call(waiting, urgent_first).ref)
```

```text
B-02 B-02
```

“Solomiia, have you taken the next card already?”

“Yes. Why?”

The same reference appeared on Marta Petrivna’s screen. She was already reaching for the card.

**Next step.** How can two people see a request while only one can claim it? The log lives in the memory of one process. A check on screen won’t protect against two simultaneous actions.

Later the warehouse will need the log to reserve kits, volunteers to arrange delivery and Solomiia to report the results. She’ll need separate figures for what people requested, what the warehouse reserved and what actually reached them.

[Episode 2. I’ve already taken it](claim.md)
