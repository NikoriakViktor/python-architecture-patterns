---
title: "LLM in a Python App: Port, Fake Model, Tests and First Eval"
description: "Plug a language model into a Python application: a port, validation of the reply at the boundary, a scripted model in tests and a first eval without an API key."
---

# LLM in a Python App: Port, Fake Model, Tests and First Eval

For a practice session with Solomiia, Anna made up requests based on old messages to Smachno support: "where is my A-17?", "changed my mind, cancel it". Iryna wants the program to work out what a person wants. Anna plugs in a language model in one evening, and the demo works. The next day the same message gives three different results. "You are calling something you do not control," says Maksym. "What do you do with everything else that you do not control?"

Anna read the same request three times.

“I can demand exact wording, but the customer is free to say ‘changed my mind’. How can I test a rule when the input keeps changing?”

> Put three model responses side by side. What decision must stay with the program even if the model guessed correctly?

“The model proposes an intent. Our code checks whether cancellation is allowed. I’ll test it with a correct guess, a wrong one and an unreadable reply.”

**In short.** A language model is an external dependency like a database or Telegram, and a non-deterministic one. You hide it behind a port, validate its reply at the boundary, and leave the decisions to code.

The examples on this page continue one another: run them from top to bottom. They work without an API key and without a network.

## The naive attempt: a model call in the middle of the use case

To let the example run without a network, a function with three replies stands in for the real call. All three are typical of a model that was given no schema.

```python
import json

REPLIES = iter([
    '{"intent": "status", "order_ref": "A-17"}',
    'Sure! Here is the result:\n{"intent": "status", "order_ref": "A-17"}',
    '{"intent": "refund_approved", "order_ref": "A-71"}',
])


def call_model(prompt):                         # in real life this is a network request
    return next(REPLIES)


def handle_message(text):
    reply = call_model("Find the customer's intent and the order number. Answer in JSON.\n" + text)
    data = json.loads(reply)
    return f"{data['intent']} → {data['order_ref']}"


for attempt in range(3):
    try:
        print(handle_message("Where is my order A-17?"))
    except json.JSONDecodeError as error:
        print("JSONDecodeError:", error)
```

```text
status → A-17
JSONDecodeError: Expecting value: line 1 column 1 (char 0)
refund_approved → A-71
```

One message, three results:

1. The right one.
2. The model added a polite sentence, and `json.loads` failed.
3. The worst: the JSON is valid and the content is not. We have no such intent and no such order, but the program believed it.

One more thing: a test of this function goes to the network, costs money, and is green today and red tomorrow.

> 🤔 **Predict first:** in the chapter on the [Composition Root](composition_root.md), Telegram was hidden behind the port `Notifier`. What is the "adapter" here, and what is the "port"? And who should decide whether the order A-71 exists: the model or the program?

## The solution: a port, boundary data and validation

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Text["the customer's message"] --> Service["route_message<br>the use case"]
    Service -->|"classify(text)"| Port["Classifier<br>the port"]
    Port --> Real["model adapter"]
    Port --> Fake["ScriptedClassifier<br>for tests"]
    Real -->|"reply text"| Parse["parse_ticket<br>validation at the boundary"]
    Parse -->|"Ticket"| Service
    Service --> Rules["rules in code:<br>does the order exist"]

    class Text,Real,Fake step
    class Service warning
    class Port,Parse decision
    class Rules success
```

First the data. The model returns text, and the use case needs an object with known values. One function stands between them: it either builds a `Ticket` or says honestly that it could not.

```python
from dataclasses import dataclass
from enum import Enum
from typing import Protocol


class Intent(Enum):                             # a closed list: no other intent exists
    STATUS = "status"
    CANCEL = "cancel"
    COMPLAINT = "complaint"
    OTHER = "other"


@dataclass(frozen=True)
class Ticket:                                   # boundary data, not a domain object
    intent: Intent
    order_ref: str | None


class BadModelOutput(Exception):
    pass


def parse_ticket(reply: str) -> Ticket:
    try:
        data = json.loads(reply)
        return Ticket(Intent(data["intent"]), data.get("order_ref"))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise BadModelOutput(f"{type(error).__name__}: {error}") from error


class Classifier(Protocol):                     # the port
    def classify(self, text: str) -> Ticket: ...


class ScriptedClassifier:                       # a scripted model: it answers from a script
    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = []

    def classify(self, text):
        self.calls.append(text)
        return parse_ticket(self.replies.pop(0))
```

Now the use case. It knows only the port, and it checks everything about orders itself.

```python
ORDERS = {"A-17": "being cooked"}


def route_message(text, classifier: Classifier, orders):
    try:
        ticket = classifier.classify(text)
    except BadModelOutput as error:
        return f"to a human ({error})"
    if ticket.intent is Intent.OTHER or ticket.order_ref is None:
        return "to a human"
    if ticket.order_ref not in orders:          # the model proposes, the code checks
        return f"to a human (the order {ticket.order_ref} does not exist)"
    if ticket.intent is Intent.STATUS:
        return f"{ticket.order_ref}: {orders[ticket.order_ref]}"
    return f"{ticket.intent.value}: passed to the service for {ticket.order_ref}"


model = ScriptedClassifier(
    '{"intent": "status", "order_ref": "A-17"}',
    'Sure! Here is the result:\n{"intent": "status", "order_ref": "A-17"}',
    '{"intent": "refund_approved", "order_ref": "A-71"}',
    '{"intent": "cancel", "order_ref": "A-71"}',
)
for attempt in range(4):
    print(route_message("Where is my order A-17?", model, ORDERS))
```

```text
A-17: being cooked
to a human (JSONDecodeError: Expecting value: line 1 column 1 (char 0))
to a human (ValueError: 'refund_approved' is not a valid Intent)
to a human (the order A-71 does not exist)
```

The same bad replies, but none got past the boundary. `Intent` rejected the invented intent, and the dictionary `orders` rejected the invented order. In every doubtful case the message goes to a human: it is boring, and it is safe.

## A test without a network

```python
fake = ScriptedClassifier('{"intent": "cancel", "order_ref": "A-17"}')
assert route_message("Cancel A-17", fake, ORDERS) == "cancel: passed to the service for A-17"
assert fake.calls == ["Cancel A-17"]
print("ok")
```

```text
ok
```

The test is fast, free and gives the same result every time.

> 🤔 **Predict first:** this test is green. Does it say anything about how well the real model understands customers?

No. We wrote the model's reply ourselves. The test checks **our code around the model**: parsing, rules, routes. Whether the replies themselves are good is checked by another tool.

## An eval: measure before you pay

An **eval** is a set of real examples with correct answers and a number: how many of them the classifier got right. The port gives an unexpected benefit here: something other than a model can stand behind it. Let us first measure the cheapest option, a few `if` statements on keywords.

```python
class KeywordClassifier:                        # a third adapter: no model at all
    def classify(self, text):
        words = {word.strip("?,.!").lower() for word in text.split()}
        ref = next((word.strip("?,.!") for word in text.split() if word.startswith("A-")), None)
        if words & {"cancel", "cancelling"}:
            return Ticket(Intent.CANCEL, ref)
        if words & {"where", "when"}:
            return Ticket(Intent.STATUS, ref)
        return Ticket(Intent.OTHER, ref)


CASES = [                                       # real messages from the support log
    ("Where is my order A-17?", Intent.STATUS),
    ("Please cancel A-17", Intent.CANCEL),
    ("A-17 has been on its way for an hour, is that normal?", Intent.STATUS),
    ("I changed my mind, I do not need A-17", Intent.CANCEL),
    ("The soup in A-17 is cold!", Intent.COMPLAINT),
]


def evaluate(classifier, cases):
    failed = [text for text, expected in cases if classifier.classify(text).intent is not expected]
    return len(cases) - len(failed), failed


passed, failed = evaluate(KeywordClassifier(), CASES)
print(f"{passed}/{len(CASES)}")
for text in failed:
    print("  ✗", text)
```

```text
2/5
  ✗ A-17 has been on its way for an hour, is that normal?
  ✗ I changed my mind, I do not need A-17
  ✗ The soup in A-17 is cold!
```

Now there is a number that the model has to beat, and a list of messages on which simple rules break. If the result were 5 out of 5, the model would not be needed. The same function `evaluate` is later run with the real adapter: that costs money, so it runs before a change of the prompt or the model, not on every commit.

| | Test | Eval |
|---|---|---|
| What it checks | our code around the model | the quality of the model's replies |
| The model | scripted | real |
| Result | pass or fail | a share: 4 out of 5, 92% |
| When to run | on every commit | before a change of the prompt or the model |
| Where the examples come from | we write them | from real messages and real failures |

## The real adapter

This block needs an API key, so it was not run here and has no output. It shows that only one class changes in the program. The example is written for the [Anthropic SDK](https://platform.claude.com/docs/en/build-with-claude/structured-outputs); with another provider only the body of the method changes.

Install `anthropic` and set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in your environment. Choose a model available to your account. Live calls may incur charges.

```py
import os
from typing import Literal

import anthropic
import pydantic


class TicketSchema(pydantic.BaseModel):         # the schema for the model
    intent: Literal["status", "cancel", "complaint", "other"]
    order_ref: str | None


class ClaudeClassifier:
    def __init__(self, client: anthropic.Anthropic, model: str):
        self.client, self.model = client, model

    def classify(self, text: str) -> Ticket:
        try:
            response = self.client.messages.parse(
                model=self.model,
                max_tokens=16000,
                system="Find the intent of a café customer and the order number, if there is one.",
                messages=[{"role": "user", "content": text}],
                output_format=TicketSchema,
            )
        except pydantic.ValidationError as error:
            raise BadModelOutput(str(error)) from error
        if response.stop_reason != "end_turn":  # cut off, a refusal and so on
            raise BadModelOutput(f"stop_reason={response.stop_reason}")
        result = response.parsed_output
        return Ticket(Intent(result.intent), result.order_ref)


# bootstrap.py: the only place that knows the provider
classifier = ClaudeClassifier(anthropic.Anthropic(), model=os.environ["ANTHROPIC_MODEL"])
```

Three things worth noticing:

- **A schema guarantees the shape, not the truth.** The model returns one of the four intents, but nobody promises that it is the right one or that the order exists. The check in `route_message` stays.
- **Check `stop_reason` before you read the result.** The reply may be cut off, or the model may refuse.
- **The model name lives in `bootstrap`.** Models change every few months; see the [documentation](https://platform.claude.com/docs/en/about-claude/models/overview) for the current list.

## What stays in code

| Question | Who answers |
|---|---|
| What does the person want in this text? | the model |
| Does this order exist? | the repository |
| May it be cancelled? | `Order.cancel()`, as in the chapter on the [Service Layer](service_layer.md) |
| How much money to return? | code, never the model |
| How to word the reply to the customer? | the model, with the facts from code |

This boundary can be called "a deterministic core with the model in the shell". It is our own name, by analogy with "functional core, imperative shell" from the [overview of this part](index.md): the rules and the money are in the core, and the model interprets text on the way in and words it on the way out.

## When you do not need it

- A one-off script that sorts a hundred reviews once. Call the model directly and look at the result yourself.
- A few `if` statements solve the task. The eval above shows whether that is the case.

## Check your understanding

<details markdown="1">
<summary>Why is <code>Ticket</code> called "boundary data" and not a domain object?</summary>

The model proposed its content, and it cannot be trusted yet. A domain object such as `Order` appears only after the code has found the order in the database and checked the rules.

</details>

<details markdown="1">
<summary>Why does <code>ScriptedClassifier</code> remember <code>calls</code>?</summary>

So that a test can check what exactly the use case sent to the model. For example, that the customer's phone or address did not get there.

</details>

<details markdown="1">
<summary>An eval with the real model showed 4 out of 5. The next run shows 5 out of 5, although nothing was changed. What do you do?</summary>

The model is non-deterministic, so one run is not enough. Enlarge the set of examples and run each one several times: then you see what is noise and what is a change.

</details>

**Change one requirement.** Iryna wants a new intent: "change the address". Which lines change, and what in the eval shows whether it got better?

**What comes next.** Here the model only interpreted text, and the code chose the steps. The [agent loop](agent_loop.md) shows what happens when the model itself chooses the next step.

<!-- links -->

## Related pages and links

- **In this book:** [The agent loop: a model, tools and limits](agent_loop.md) · [Composition Root](composition_root.md) · [Repository: the database behind a port](repository.md)
- **Documentation:** [Structured outputs (Claude API)](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Pydantic](https://docs.pydantic.dev/latest/) · [testing in Pydantic AI](https://ai.pydantic.dev/testing/)
- **Read more:** [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) · [LLM Evals FAQ (Hamel Husain, Shreya Shankar)](https://hamel.dev/blog/posts/evals-faq/)
