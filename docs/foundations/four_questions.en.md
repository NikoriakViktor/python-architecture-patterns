---
title: "Abstraction, dependencies, composition and architectural layers in Python"
description: "Four problems for Anna and Solomiia at Bread Basket, from getting a trolley through a door to issuing supply kits through two channels. Includes runnable examples."
---

# Tuesday. Why did you keep that bit?

[Yesterday Solomiia changed two amounts without changing the total.](../architecture/cqrs_and_events.md#summary) Today Anna found her in the corridor at Bread Basket, walking backwards and pulling an empty trolley. From the other side Taras was signalling how much further left she could go.

“We’ll be here till lunch,” Anna said. “Where’s the tape measure?”

Each example runs on its own. Cover the answer before you run it and try explaining your choice to someone beside you.

## 1. Two identical trolleys { #abstraction }

Anna found two identical trolleys on the delivery note. Both were 72 centimetres wide. With the door wide open, there were eighty centimetres between the door and the frame.

“They’ll both fit. Room to spare.”

The first rolled through. The second hit the frame with a dull thud.

“My next move would be to ask the agent to pull in the entire delivery note,” Anna said. “That would give me the year of manufacture, the price and the weight. Which of those is going to help?”

She measured the body. Seventy-two. The doorway again. Eighty.

“I’d swear to both those measurements. How did two perfectly good numbers tell me it would fit?”

> If the trolley left a mark on the frame, where would you look for a scratch on the trolley?

Solomiia rubbed a fresh streak of white paint on the black rubber of a wheel.

Anna crouched down. On the second trolley the wheels were mounted on the outside. Eighty-four centimetres from edge to edge. On the first it was seventy-six.

“I measured the part we put the crates in. The bits it rolls on have to get through the door too.”

On a scrap of cardboard she wrote “Widest point, including wheels”. Then she turned it over.

“Now if Taras asked how many crates we could fit across the inside, I’d go straight back to seventy-two.”

That’s **abstraction**. We select the properties that matter for a particular decision. One object can have several useful descriptions.

**Test the boundary.** Imagine a straight passage with no turn. All measurements are in centimetres. For now we’re testing only whether the dimensions allow a fit. What will the function say if the numbers are equal?

```python
def can_pass(width, gap):
    return width <= gap


assert can_pass(76, 80)
assert not can_pass(84, 80)
print(can_pass(80, 80))
```

```text
True
```

“I wouldn’t put my fingers in there,” Solomiia said.

Allow two centimetres of clearance **on each side**. Which trolley fits through an 80 cm opening now? If there’s a turn just before the door, what else would you measure?

## 2. The phone in the drawer { #dependency }

Taras suggested taking the wider trolley to another warehouse. There was a side entrance there.

“I’ll find out how wide it is,” Anna said. “I’ll ring the attendant.”

A phone rang in the drawer under the window.

“He’s at lunch,” Solomiia explained.

“Let’s make a rule, then. If he doesn’t answer, we use the main entrance.”

“There are steps.”

Anna put her phone aside.

“Yesterday I could check any total on paper. Today I can’t even try out what we’d decide if the gap were seventy without waiting for one man to finish lunch. What’s his lunch got to do with it?”

> What exactly do you need from the person on the other end? Which answer would be risky to guess?

Solomiia held a banana to her ear.

“Warehouse speaking.”

“How much space with the door open?”

“Seventy.”

“Won’t fit. Thanks. Now tell me you haven’t measured it yet.”

“I haven’t measured it yet.”

“Then we measure first. You know, I don’t care who picks up. I need an answer in centimetres or an honest ‘I don’t know’.”

The decision has a **dependency** on information about the opening. Anna defined the answers her rule can handle. We can pass in a function that reads a sheet or supplies a test value. That’s **dependency injection**.

**Change the source.** The sheet says 80, the test reply says 70. Does the decision itself need to change? How does an unknown measurement differ from zero?

```python
def choose_door(width, read_gap):
    gap = read_gap()
    if gap is None:
        return "measure"
    return "yes" if width <= gap else "no"


sheet = {"cm": 80}
assert choose_door(76, lambda: sheet["cm"]) == "yes"
assert choose_door(76, lambda: None) == "measure"
print(choose_door(76, lambda: 70))
```

```text
no
```

Now imagine a ticket office. The fare depends on whether a discount is valid on the travel date. How would you test the last day of the discount without waiting until summer? What could you pass as a plain value if the date is already printed on the ticket?

## 3. Tea without a map { #composition }

In the kitchen they were packing lunches for volunteers. Anna found three labels. Lunch. Lunch with tea. Lunch with tea and a route map.

“Each one gets everything the previous one had. We can just add another line at the bottom.”

“A map for me, please,” Taras said. “I’ve already got tea.”

Anna moved the map up to second place.

“I’d like tea,” Solomiia said. “I’m staying here today.”

Anna tried again. Then she put down her pencil.

“Whatever I put second ends up in the third box too. Why do I have to choose which of you gets something you don’t want?”

> What happens to the tea if you take every map off the table?

Solomiia gathered the maps from one tray and handed them to Taras. She took her tea from another.

“I see what I’ve done,” Anna said. “I decided a map was something you added to tea. You’re both taking lunch and picking your own extras. Give me three trays.”

That’s **composition**. We build a whole out of parts we can choose independently. We can assemble a program’s behaviour from individual functions in much the same way.

**Build the fourth combination.** Which parts will you take for Taras? What changes for Solomiia if every map comes with a pencil tomorrow?

```python
def make_set(parts):
    items = []
    for part in parts:
        items.extend(part)
    return tuple(items)


meal = ("bread", "apple")
tea = ("tea", "cup")
note = ("map",)
assert make_set([meal, note]) == ("bread", "apple", "map")
assert make_set([meal, tea, note])[-1] == "map"
print(make_set([meal, tea]))
```

```text
('bread', 'apple', 'tea', 'cup')
```

Take a photograph. You can crop the edges and put a caption in the corner. Do those operations work equally well in reverse order? Explain where the caption went. Compare this with [object composition](oop_principles.md).

## 4. Six kits and two ways in { #layers }

Towards the end of the day Marta Petrivna joined them with Anna’s notebook.

“Let’s try this on paper. We have six kits. Four have gone out through the form. Now somebody phones me asking for three. Where do you turn them down?”

“The form already checks,” Anna said.

“I haven’t opened the form.”

Anna asked the agent to add the same check for phone requests. Then she noticed her own note in the margin about a third way in. Importing a list from a file.

“If I copy it three times, I’ll forget to change at least one copy. I’ll tuck the check away where we write the balance to the spreadsheet.”

Solomiia shut the notebook.

“The spreadsheet wouldn’t open this morning. How did you know you didn’t have three left?”

Anna looked at the four rectangles she’d labelled “form”, “phone”, “file” and “spreadsheet”.

“I could cross out every one of those and I’d still know the answer. But there’s nowhere on my drawing for the answer to come from.”

> Which part of the decision could you check if you’d never seen any of those four things?

Marta Petrivna laid six beans on the table. She pushed four aside.

“Two left. I can’t give you three,” Anna said. “There’s my rule. Now give me back the notebook. Somebody still has to look up today’s balance, ask whether we can issue the kits and record the new balance if we can. And only the person taking the call has to make out how many the caller wants.”

She redrew the diagram. This time the phone and the form sat side by side.

Those are **architectural layers**. Look at which decisions can change independently.

| What might change? | Who handles it? |
|---|---|
| The form sends the text “4” | An input adapter converts text to a number |
| We need to read the balance, check and save | The application use case coordinates the steps |
| We can’t issue more than we have, or issue zero | The domain layer defines valid quantities |
| A database replaces the notebook | A storage adapter reads and writes data |

**Try both ways in.** First the form, then a call where the quantity is already a number. Which line stops the second attempt? Will it reach the write?

```python
def remaining(available, requested):
    if not 0 < requested <= available:
        raise ValueError("invalid quantity")
    return available - requested


def issue(requested, read, save):
    left = remaining(read(), requested)
    save(left)
    return left


stock = {"sets": 6}


def save_stock(value):
    stock["sets"] = value


def submit(text):
    return issue(int(text), lambda: stock["sets"], save_stock)


assert submit("4") == 2
try:
    issue(3, lambda: stock["sets"], save_stock)
except ValueError:
    pass
assert stock["sets"] == 2
print(stock["sets"])
```

```text
2
```

This experiment runs one request at a time. If two people read six at the same time, the rule alone won’t protect the stock. Recall [the conditional update and transaction](../architecture/unit_of_work.md#olena).

“Tomorrow we have a new requirement,” Marta Petrivna said. “Always keep one kit in reserve.”

Anna covered everything except the first function with her hand.

“What if tomorrow we get a chat message instead of a form?” Solomiia asked.

Anna moved her hand. Now only the last function was visible.

**Your turn.** A music school lends instruments. The last violin stays at school for lessons. People apply online and by phone. What facts do you need to decide? Where do they come from? Which parts can you replace independently? Where would you check the last-violin rule so both channels give the same answer?

### Check your reasoning

For a loan decision we need the instrument type and the number available. The varnish colour can stay in the catalogue. A stock reader supplies the count. A web form and a person on the phone can use the same loan procedure. Try the rule alone with two violins, then one, requesting one each time. Only the first loan leaves a violin for class. Changing the catalogue software should leave those two tests intact.

[Return to the layer diagram and find a place for each function.](clean_architecture.md#packages)

[Wednesday. Why did the box come back?](../creational/index.md#labels)
