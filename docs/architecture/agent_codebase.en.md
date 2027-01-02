---
title: "AGENTS.md and import-linter: Architecture for AI Agents"
description: "An agent wrote working code and broke the layers. Move architecture rules from the README into a structure test and import-linter; what to put in AGENTS.md."
---

# AGENTS.md and import-linter: Architecture for AI Agents

In the practice repository Anna gives an agent a task: "after the payment, send a message to Telegram". A minute later the code is ready and the tests are green. Maksym opens the change and sees an import of the Telegram adapter in the first line of `domain/order.py`. "But the README says the domain knows nothing about adapters," says Anna. "It does," Maksym agrees. "And who checks it?"

Anna put the passing test report beside the open file.

“The message arrived and every test passed. Why can’t I accept the change? Which test should have failed?”

> Imagine Telegram disappearing tomorrow. Which file should never notice?

“The domain module. I’ll check import direction separately and deliberately restore the forbidden import to see the test fail.”

**In short.** An agent stops when the work *looks* done. A rule written only as text may go unnoticed, or the agent may decide that it does not apply here. So architecture rules move to where a machine enforces them: a structure test, an import linter, a check in CI. This is useful without agents too, but with them it becomes necessary, because more code gets written than a person can read.

The examples on this page continue one another: run them from top to bottom. They create a small project in a temporary folder and delete it at the end.

## The naive attempt: a rule in the README

The project has three layers, as in the [chapter on the Composition Root](composition_root.md): `domain` (rules), `services` (use cases), `adapters` (the outside world). Below it is created the way the agent left it.

```python
import importlib
import pathlib
import sys
import tempfile
import textwrap

sys.dont_write_bytecode = True
root = pathlib.Path(tempfile.mkdtemp())
sys.path.insert(0, str(root))


def write(path, code):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(textwrap.dedent(code))


write("cafe/adapters/telegram.py", """
    sent = []

    def send(text):
        sent.append(text)
""")
write("cafe/domain/order.py", """
    from cafe.adapters import telegram          # the agent's change

    class Order:
        def __init__(self, ref):
            self.ref, self.paid = ref, False

        def pay(self):
            self.paid = True
            telegram.send(f"{self.ref} is paid")
""")
write("cafe/services/pay.py", """
    from cafe.domain.order import Order

    def pay_order(ref):
        order = Order(ref)
        order.pay()
        return order
""")


def feature_test():                             # a behaviour test: does the payment work
    for name in [name for name in sys.modules if name.startswith("cafe")]:
        del sys.modules[name]
    importlib.invalidate_caches()
    from cafe.adapters import telegram
    from cafe.services.pay import pay_order
    assert pay_order("A-17").paid
    return telegram.sent


print("the behaviour test passed:", feature_test())
```

```text
the behaviour test passed: ['A-17 is paid']
```

The agent made no mistake in what was checked: the payment works and the message is sent. Something else broke. Now `Order` cannot be created in a test without Telegram, and the next change will add one more import to the domain, because "that is how it is done here already".

> 🤔 **Predict first:** the rule "the domain does not import adapters" can be checked without running the program. What is it enough to read in the files for that?

## The solution: a rule that runs

It is enough to read the `import` lines. The [`ast`](https://docs.python.org/3/library/ast.html) module parses a file into a tree that shows who imports whom. The rule becomes a table: which layer may know about which layers.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Change["the agent's change"] --> Behaviour{"behaviour tests"}
    Behaviour -->|"pass"| Structure{"structure test"}
    Structure -->|"a violation + a hint"| Fix["the agent fixes it itself"]
    Fix --> Behaviour
    Structure -->|"clean"| Review["a human reads the change"]

    class Change,Fix step
    class Behaviour,Structure decision
    class Review success
```

```python
import ast

ALLOWED = {                                     # a layer: which layers it may know about
    "domain": set(),
    "services": {"domain"},
    "adapters": {"domain", "services"},
}
HINT = {
    "domain": "The domain knows nothing about the outside world: return an event or accept a port, and wire the adapter in bootstrap.",
    "services": "A service does not import adapters: accept the dependency as an argument.",
}


def layer_violations(root, package="cafe"):
    problems = []
    for file in sorted((root / package).rglob("*.py")):
        layer = file.relative_to(root / package).parts[0]
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            else:
                continue
            for name in names:
                parts = name.split(".")
                if parts[0] == package and len(parts) > 1 and parts[1] != layer and parts[1] not in ALLOWED[layer]:
                    place = f"{file.relative_to(root).as_posix()}:{node.lineno}"
                    problems.append(f"{place}: {layer} → {name}. {HINT[layer]}")
    return problems


for problem in layer_violations(root):
    print(problem)
```

```text
cafe/domain/order.py:2: domain → cafe.adapters. The domain knows nothing about the outside world: return an event or accept a port, and wire the adapter in bootstrap.
```

The message says not only "where" but also "what to do". This is deliberate: an agent will read it, and a good hint in the error text becomes an instruction for it at the very moment it is needed. Now the agent fixes the change: the service accepts `notify` as an argument, and the domain imports nothing again.

```python
write("cafe/domain/order.py", """
    class Order:
        def __init__(self, ref):
            self.ref, self.paid = ref, False

        def pay(self):
            self.paid = True
""")
write("cafe/services/pay.py", """
    from cafe.adapters import telegram
    from cafe.domain.order import Order

    def pay_order(ref, notify=telegram.send):
        order = Order(ref)
        order.pay()
        notify(f"{order.ref} is paid")
        return order
""")
for problem in layer_violations(root):
    print(problem)
print("the behaviour test passed:", feature_test())
```

```text
cafe/services/pay.py:2: services → cafe.adapters. A service does not import adapters: accept the dependency as an argument.
the behaviour test passed: ['A-17 is paid']
```

> 🤔 **Predict first:** the agent removed the import from the domain and moved it to the service. The behaviour is the same. Can this be considered a fix?

No, and the structure test showed it: the agent took the shortest path and broke the neighbouring rule. Without the check, this change would have looked like a neat fix. The third attempt: the service gets `notify` from outside, and `bootstrap` wires the adapter.

```python
write("cafe/services/pay.py", """
    from cafe.domain.order import Order

    def pay_order(ref, notify):
        order = Order(ref)
        order.pay()
        notify(f"{order.ref} is paid")
        return order
""")
write("cafe/bootstrap.py", """
    from functools import partial

    from cafe.adapters import telegram
    from cafe.services import pay

    pay_order = partial(pay.pay_order, notify=telegram.send)
""")
ALLOWED["bootstrap.py"] = {"domain", "services", "adapters"}    # the only place that knows everyone
print("violations:", len(layer_violations(root)))

for name in [name for name in sys.modules if name.startswith("cafe")]:
    del sys.modules[name]
from cafe import bootstrap
from cafe.adapters import telegram
print(bootstrap.pay_order("A-17").paid, telegram.sent)

import shutil
shutil.rmtree(root)
```

```text
violations: 0
True ['A-17 is paid']
```

A thirty-line test did what a paragraph in the README did not: it stopped the change twice and both times said where to go.

## A ready-made tool: import-linter

Our test does not see `from cafe import adapters`, relative imports or chains through third modules. For a real project take [import-linter](https://import-linter.readthedocs.io/en/stable/): you describe the rules in a settings file, and the command `lint-imports` checks them. Here is the same contract for the first version of the project (the folders have an `__init__.py`). The layers are listed from top to bottom: a higher one may import a lower one, and not the other way round.

```ini
[importlinter]
root_package = cafe

[importlinter:contract:layers]
name = The domain knows nothing about services and adapters
type = layers
layers =
    cafe.adapters
    cafe.services
    cafe.domain
```

The output of `lint-imports` (import-linter 2.18, without the banner at the start):

```text
Analyzed 7 files, 2 dependencies.
---------------------------------

The domain knows nothing about services and adapters BROKEN

Contracts: 0 kept, 1 broken.


----------------
Broken contracts
----------------

The domain knows nothing about services and adapters
----------------------------------------------------

cafe.domain is not allowed to import cafe.adapters:

- cafe.domain.order -> cafe.adapters.telegram (l.1)
```

The command exits with code 1, so CI stops such a change. If you want to write the rules as ordinary pytest tests, look at [pytest-archon](https://github.com/jwbargsten/pytest-archon).

## Where a rule lives

| Where it is written | What it is for an agent | Example |
|---|---|---|
| README, AGENTS.md, the prompt | advice: it may miss or disregard it | "the domain does not import adapters" |
| a test, a linter, a type check | a fact: the command failed, here is the line and a hint | `lint-imports`, `pytest`, `mypy` |
| CI and branch protection | a limit: without a green check the change does not reach `main` | a required check in the repository |

Those who build such tools write about the same thing. The Claude Code documentation: "Claude stops when the work looks done", and its advice for a rule that must not be broken: "turn it into a hook or a deny rule" ([source](https://code.claude.com/docs/en/best-practices)). The OpenAI team that ran a large project with agents calls it "promote the rule into code", and writes the messages of its linters so that they tell the agent how to fix the problem ([source](https://openai.com/index/harness-engineering/)). This is the experience of two companies on their own projects, not a study.

There is a measurement too, so far as a preprint. In [SlopCodeBench](https://arxiv.org/abs/2603.24755), agents extended their own solutions many times, and the code structure got worse in 77% of the cases; explicit quality guidance improved the starting state but, in the authors' words, "without affecting degradation rates". That is, text gives a good start, and text does not hold the structure.

## What to write in AGENTS.md then

[AGENTS.md](https://agents.md/) is an ordinary Markdown file in the root of the repository that coding agents read ("A simple, open format for guiding coding agents"). The first wish is to describe the whole architecture in it. Researchers from ETH Zurich tested this: context files, in their words, "does not generally improve task success rates, while increasing inference cost by over 20% on average" ([preprint](https://arxiv.org/abs/2602.11988)). The agent reads the structure from the code by itself. The file keeps what is not in the code: commands and traps.

```markdown
# Smachno

## Checks (run all of them before you say "done")
- `pytest -q`
- `lint-imports`
- `mypy cafe`

## Traps
- We store money in kopiykas, as an integer. Do not use `float` for money.
- Tests do not go to the network: Telegram and payments are replaced in `tests/fakes.py`.
- Do not edit database migrations, add a new one.
```

Not a word about layers here: `lint-imports` is responsible for them, and it reports a violation more precisely than any paragraph.

## What else helps an agent (and a human)

These are practitioners' observations, not proven facts; test them on your own project.

- **Fast checks behind one command.** An agent runs them after every change; a ten-minute check it runs once at the end.
- **Explicit dependencies.** Code that shows what came from where is easier to read in pieces. That is why the [Composition Root](composition_root.md) and ports help: you do not have to read the adapters to understand a service.
- **Types at the boundaries.** A type check catches an invented argument before a test does.
- **One folder per part of the domain.** An agent reads less unrelated code, and the rules for that part can live next to it.

## When you do not need it

- A one-file script: there are no layers and nothing to check.
- A project you are still feeling your way through. Let the structure settle first, then fix it with rules; a structure fixed too early is hard to change.

## Check your understanding

<details markdown="1">
<summary>The behaviour tests were green although the architecture was broken. Why did they not notice?</summary>

They check *what* the program does, not *how* its parts depend on one another. The payment worked wherever the import was placed. Dependencies are checked by a separate kind of test.

</details>

<details markdown="1">
<summary>Why does the structure test message contain a hint on how to fix the problem?</summary>

Without it the agent knows only that the import is forbidden and looks for the shortest way round: for example, it moves the import to the neighbouring layer. The hint shows the right direction at the moment when the agent is already looking at the problem.

</details>

<details markdown="1">
<summary>Why is <code>bootstrap.py</code> allowed to import all the layers?</summary>

Someone has to connect the ports to the adapters, and it is better for that to be one known place. The rule is not "nobody knows about adapters" but "only the composition point knows about them".

</details>

**Change one requirement.** The project gets a layer `api` that may call services but not adapters directly. What do you add to `ALLOWED` and to the import-linter contract?

**What comes next.** Rules protect a structure that is already there. [Refactoring step by step](../refactoring/smachno_taxi.md) shows how to reach it from code that came out "however it came out".

<!-- links -->

## Related pages and links

- **In this book:** [Composition Root](composition_root.md) · [Clean architecture: layers, ports, adapters](../foundations/clean_architecture.md) · [Agent tools](agent_tools.md) · [Architecture patterns together](all_together.md)
- **Documentation:** [import-linter](https://import-linter.readthedocs.io/en/stable/) · [pytest-archon](https://github.com/jwbargsten/pytest-archon) · [`ast`](https://docs.python.org/3/library/ast.html) · [AGENTS.md](https://agents.md/)
- **Read more:** [Harness engineering (OpenAI)](https://openai.com/index/harness-engineering/) · [Harness engineering (Birgitta Böckeler)](https://martinfowler.com/articles/harness-engineering.html) · [Agentic coding recommendations (Armin Ronacher)](https://lucumr.pocoo.org/2025/6/12/agentic-coding/) · [Evaluating AGENTS.md (ETH Zurich)](https://arxiv.org/abs/2602.11988)
