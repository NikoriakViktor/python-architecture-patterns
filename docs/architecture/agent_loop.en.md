---
title: "AI Agent in Python from Scratch: the Agent Loop"
description: "An AI agent in Python without a framework: a loop of forty lines, tools, a step limit, errors as data, a pause for a person and saved state."
---

# AI Agent in Python from Scratch: the Agent Loop

In a test, the Smachno support bot told a simulated customer: "A refund of 155 UAH has been issued". Olena has been waiting for the money for three days. Anna looks into the database: there is no refund. "The bot did not lie on purpose," she says. "It could not do anything at all," answers Maksym. "It can only write text. Who was supposed to press the button?"

Anna looked for a transaction ID in the conversation. All she found was an amount and a promise.

“Give the bot a button? Then how do I distinguish a request to press it from proof the refund went through?”

> Think of a receipt number. Who can issue one after a real operation?

“Only the service. I’ll wait for human approval, submit the request and verify the result. If the reply is lost, the outcome stays unknown.”

**In short.** An agent is a model that calls tools in a loop to reach a goal. In Simon Willison's definition: "An LLM agent runs tools in a loop to achieve a goal" ([source](https://simonwillison.net/2025/Sep/18/agents/)). The model itself executes nothing: it returns a request, and your code carries it out. So the loop, the limits and the permissions are an ordinary program that you write.

The examples on this page continue one another: run them from top to bottom. A scripted model stands in for the real one, so no API key is needed. The [previous chapter](llm_port.md) explains how to hide a model behind a port.

## The naive attempt: the model "acts" with text

```python
refunds = []


def scripted(*replies):                         # a scripted model: it gives the replies in turn
    replies = list(replies)
    return lambda history: replies.pop(0)


def support_bot(model, text):
    return model([("user", text)])              # one call, the reply goes straight to the customer


model = scripted("Sorry about the cold soup! A refund of 155 UAH has been issued.")
print(support_bot(model, "The soup in A-17 is cold, I want my money back"))
print("refunds in the database:", len(refunds))
```

```text
Sorry about the cold soup! A refund of 155 UAH has been issued.
refunds in the database: 0
```

The text is convincing, and the database has zero. The model has no hands: it continues text, and "issued" is just a plausible word for it.

> 🤔 **Predict first:** what should the model return instead of a sentence, so that the program can really do something? And what should the program return to the model afterwards?

## The loop: a request, an execution, a result

The model answers in one of two ways: with text for a person, or with a **request to call a tool**. A tool is an ordinary function. The program runs it, appends the result to the history and asks the model again.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    User["the customer's message"] --> Ask["ask the model"]
    Ask --> Kind{"what did it return?"}
    Kind -->|"text"| Done["the reply to the customer"]
    Kind -->|"a tool request"| Limit{"step limit?"}
    Limit -->|"used up"| Stop["stop, to a human"]
    Limit -->|"some left"| Run["code runs the tool"]
    Run -->|"the result goes into the history"| Ask

    class User,Ask,Run step
    class Kind,Limit decision
    class Done success
    class Stop error
```

```python
from dataclasses import dataclass


@dataclass
class ToolCall:                                 # the model's request: a name and arguments
    name: str
    args: dict


class StepLimit(Exception):
    pass


def run_agent(model, tools, history, max_steps=5):
    for step in range(max_steps):
        reply = model(history)
        if not isinstance(reply, ToolCall):
            history.append(("assistant", reply))
            return reply                        # text: the agent is done
        history.append(("call", reply.name, reply.args))
        if reply.name not in tools:
            result = f"error: no such tool {reply.name}"
        else:
            try:
                result = tools[reply.name](**reply.args)
            except Exception as error:          # an error becomes data for the model
                result = f"error: {error}"
        history.append(("result", reply.name, result))
    raise StepLimit(f"stopped after {max_steps} steps")


ORDERS = {"A-17": {"status": "delivered", "total": 155}}


def order_status(ref):
    if ref not in ORDERS:
        raise LookupError(f"no such order {ref}")
    return ORDERS[ref]["status"]


TOOLS = {"order_status": order_status}

model = scripted(ToolCall("order_status", {"ref": "A-17"}),
                 "The order A-17 has already been delivered.")
history = [("user", "Where is my A-17?")]
print(run_agent(model, TOOLS, history))
for entry in history:
    print("  ", entry)
```

```text
The order A-17 has already been delivered.
   ('user', 'Where is my A-17?')
   ('call', 'order_status', {'ref': 'A-17'})
   ('result', 'order_status', 'delivered')
   ('assistant', 'The order A-17 has already been delivered.')
```

The status comes from `ORDERS` and is not made up. The model only decided *what* to ask and worded the reply. The Claude documentation describes the same split: "The model never runs anything on its own" ([source](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)).

## Three things that will go wrong

> 🤔 **Predict first:** the model asks for a tool that does not exist. Then it asks about an order that does not exist. Then it gets stuck and asks the same thing again and again. In which of the three cases should the program fail?

```python
model = scripted(ToolCall("delete_all_orders", {}),
                 ToolCall("order_status", {"ref": "A-71"}),
                 "I cannot find the order A-71. Please check the number.")
history = [("user", "Where is my A-71?")]
print(run_agent(model, TOOLS, history))
for entry in history[1:-1]:
    print("  ", entry)

calls = []
stuck = lambda history: calls.append(1) or ToolCall("order_status", {"ref": "A-17"})
try:
    run_agent(stuck, TOOLS, [("user", "Where is my A-17?")])
except StepLimit as error:
    print("StepLimit:", error, "| model calls:", len(calls))
```

```text
I cannot find the order A-71. Please check the number.
   ('call', 'delete_all_orders', {})
   ('result', 'delete_all_orders', 'error: no such tool delete_all_orders')
   ('call', 'order_status', {'ref': 'A-71'})
   ('result', 'order_status', 'error: no such order A-71')
StepLimit: stopped after 5 steps | model calls: 5
```

Only in the third. An invented tool and a missing order are ordinary errors, and the model can react to them if it sees their text. But the model will not stop an endless loop by itself: every call costs money, so the code sets the limit.

The stop conditions worth having in every loop:

| Condition | Why |
|---|---|
| the model returned text | the normal end |
| a step limit | against getting stuck |
| a budget of tokens or money | a long run must not cost any amount |
| the model refused or the reply was cut off | otherwise the program reads half a reply |
| a human decision is needed | actions that cannot be undone |

Libraries have different default limits, and some have none at all. So set the limit explicitly.

## A pause for a human that survives a restart

A refund cannot be undone, so Iryna wants to confirm each one. The model asks for `refund`, and the loop stops and waits. The wait may last until morning, and the server may be restarted meanwhile.

> 🤔 **Predict first:** what exactly do you need to save so that the agent continues from the same place after a restart?

```python
import json

NEEDS_APPROVAL = {"refund"}


def refund(ref):
    refunds.append((ref, ORDERS[ref]["total"]))
    return f"refunded {ORDERS[ref]['total']} UAH"


TOOLS["refund"] = refund


def run_with_approval(model, tools, history, approved=False, max_steps=5):
    for step in range(max_steps):
        last = history[-1]
        if last[0] == "call":                   # the history has a request without a result
            name, args = last[1], last[2]
            if name in NEEDS_APPROVAL and not approved:
                return "waiting for a human"
            history.append(("result", name, tools[name](**args)))
            approved = False
            continue
        reply = model(history)
        if not isinstance(reply, ToolCall):
            history.append(("assistant", reply))
            return reply
        history.append(("call", reply.name, reply.args))
    raise StepLimit(f"stopped after {max_steps} steps")


history = [("user", "The soup in A-17 is cold, I want my money back")]
print(run_with_approval(scripted(ToolCall("refund", {"ref": "A-17"})), TOOLS, history))
print("refunds:", len(refunds))

saved = json.dumps(history, ensure_ascii=False)             # into the database; the server restarts
print(saved)

history = [tuple(entry) for entry in json.loads(saved)]     # morning: Iryna pressed "Approve"
model = scripted("Sorry about the soup! A refund of 155 UAH has been issued.")
print(run_with_approval(model, TOOLS, history, approved=True))
print("refunds:", refunds)
```

```text
waiting for a human
refunds: 0
[["user", "The soup in A-17 is cold, I want my money back"], ["call", "refund", {"ref": "A-17"}]]
Sorry about the soup! A refund of 155 UAH has been issued.
refunds: [('A-17', 155)]
```

The last sentence is the same as in the naive version, but now a record in the database stands behind it. The whole state of the agent is a list of events. You can put it into a database, read it in another process and continue: in the morning the model object was already a different one. In the chapter on [events](domain_events.md) a recorded event survived a crash; here the whole state is restored from the list of events. This technique is called [event sourcing](https://martinfowler.com/eaaDev/EventSourcing.html).

One hole is left here, and it matters: if the server crashes *after* the refund and *before* the result is written to the history, the loop refunds a second time after the restart. An idempotent tool closes it, and that is the subject of the [next chapter](agent_tools.md).

## The real model: the same loop

This block needs an API key, so it was not run here. It is a shortened loop from the [Claude documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview). Compare it with `run_agent`: `stop_reason == "tool_use"` corresponds to our check `isinstance(reply, ToolCall)`.

Install `anthropic` and set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in your environment. Choose a model available to your account. Live calls may incur charges.

```py
import os
import anthropic

client = anthropic.Anthropic()
tools = [{
    "name": "order_status",
    "description": "Returns the status of a café order by its number, for example A-17.",
    "input_schema": {"type": "object", "properties": {"ref": {"type": "string"}}, "required": ["ref"]},
}]
messages = [{"role": "user", "content": "Where is my A-17?"}]

for step in range(5):                                       # the step limit
    response = client.messages.create(model=os.environ["ANTHROPIC_MODEL"], max_tokens=16000, tools=tools, messages=messages)
    if response.stop_reason == "end_turn":
        print("".join(b.text for b in response.content if b.type == "text"))
        break
    if response.stop_reason != "tool_use":                  # cut off, a refusal: run nothing
        raise RuntimeError(f"stopped early: {response.stop_reason}")
    messages.append({"role": "assistant", "content": response.content})
    results = []
    for block in response.content:
        if block.type == "tool_use":
            try:
                if block.name != "order_status":
                    raise ValueError(f"Unknown tool: {block.name}")
                content, failed = order_status(**block.input), False
            except Exception as error:
                content, failed = str(error), True
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": content, "is_error": failed})
    messages.append({"role": "user", "content": results})   # all results in one message
else:
    raise StepLimit("stopped after 5 steps")
```

## An agent or an ordinary function?

A loop is not always needed. The Anthropic article ["Building effective agents"](https://www.anthropic.com/engineering/building-effective-agents) distinguishes two kinds of systems: **workflows**, where "LLMs and tools are orchestrated through predefined code paths", and **agents**, where models "dynamically direct their own processes and tool usage". And it advises looking for the simplest solution: "finding the simplest solution possible, and only increasing complexity when needed".

| Situation | What to take |
|---|---|
| the steps are known in advance: find the intent, find the order, answer | an ordinary function with one or two model calls, as in the [previous chapter](llm_port.md) |
| you do not know the steps in advance: "find out why the order was late" | a loop with tools |
| a mistake is expensive and hard to notice | a function; or a loop with a pause for a human |

You can also read the article through the eyes of this book. This is our comparison, not a claim of the authors: sequential model calls resemble a [Pipeline](https://nikoriak.dev/python-fundamentals/en/05_oop/patterns/pattern_04_pipeline/), choosing a branch by intent resembles a [Strategy](../behavioral/strategy.md), and a model that hands tasks to helpers resembles a [Mediator](../behavioral/mediator.md).

**One agent or several?** Start with one. Several agents spend many times more tokens, and the evidence for their advantage consists of companies' internal measurements on their own tasks. In the [write-up of its research system](https://www.anthropic.com/engineering/multi-agent-research-system), Anthropic itself explains most of the result by the number of tokens spent. We found no independent reproducible comparison.

## Check your understanding

<details markdown="1">
<summary>Why is a tool error returned to the model as text instead of being raised further?</summary>

The model can often correct itself: ask for another number or apologise. An exception would cut the conversation. An exception remains for what the model cannot fix: a used-up limit.

</details>

<details markdown="1">
<summary>Where does <code>run_with_approval</code> say that a refund needs approval: in the prompt or in the code?</summary>

In the code, in the set `NEEDS_APPROVAL`. The model may ignore a request in the prompt, or a customer may talk it round. A check in code cannot be talked round.

</details>

<details markdown="1">
<summary>The history is stored as JSON. What follows from that for tool results?</summary>

They have to be plain data: strings, numbers, dictionaries. You cannot put an `Order` object or a database connection into the history, and that is good: the model sees only text anyway.

</details>

**Change one requirement.** Iryna allows refunds up to 100 UAH without approval. Where does this condition appear, and does the model learn about it?

**What comes next.** The loop is ready, but it will carry out any request, even a stranger's and even a repeated one. Who may ask and what a repeat does is decided in the [tools](agent_tools.md).

<!-- links -->

## Related pages and links

- **In this book:** [An LLM behind a port](llm_port.md) · [Agent tools: login, permissions, idempotency](agent_tools.md) · [Domain events](domain_events.md) · [Command](../behavioral/command.md) · [State](../behavioral/state.md)
- **Documentation:** [How tool use works (Claude API)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works) · [Tool use overview](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
- **Read more:** [Building effective agents (Anthropic)](https://www.anthropic.com/engineering/building-effective-agents) · [12-Factor Agents](https://github.com/humanlayer/12-factor-agents) · [Simon Willison: agents](https://simonwillison.net/2025/Sep/18/agents/)
