---
title: "Celery and Redis: Why a Task Is Lost or Runs Twice"
description: "What a Celery queue on Redis promises: acknowledgement, visibility timeout, a killed worker, a stopped container, an idempotent task. Docker experiments."
---

# Celery and Redis: Why a Task Is Lost or Runs Twice

The practice version of Smachno awards bonuses: 50 points per order. A worker adds them. One morning Olena sees 100 points instead of 50, and Taras has got nothing. The log is empty, the code has not changed. "But the queue is reliable," says Anna. "It reliably does what it promises," answers Maksym. "And what exactly does it promise?"

Anna kept moving the acknowledgement up and down.

“Acknowledge before writing and I can lose points. After writing and I can award them twice. Where’s the safe instant?”

> Imagine two identical vouchers. Which number tells you the gift has already been collected?

“I’ll commit the award key and points together. On redelivery I can acknowledge the work without a second gift.”

**In short.** A queue does not know whether the work is done: it only knows whether an **acknowledgement** has arrived. To acknowledge before the work is to risk a loss, after the work, a repeat. There is no third option, so the task is made **idempotent**: let it run twice, the effect will be the same as once.

This page continues the chapter ["A monolith with workers"](monolith_workers.md). The first examples are a model in plain Python: run them from top to bottom. The experiments with Celery 5.7 and Redis 8 are run by the script [`lab/run.py`](https://github.com/NikoriakViktor/python-architecture-patterns/tree/main/examples/cafe_workers/lab).

## A model: a queue with a clock

Redis gives a message to a worker, hides it from the others and waits for an acknowledgement. If none arrives within the **visibility timeout**, it considers the worker dead and gives the message out again.

```python
class Queue:
    def __init__(self, timeout):
        self.timeout, self.waiting, self.hidden = timeout, [], {}

    def take(self, now):
        for task, since in list(self.hidden.items()):       # overdue ones return to the queue
            if now - since >= self.timeout:
                self.waiting.append(task)
                del self.hidden[task]
        if not self.waiting:
            return None
        task = self.waiting.pop(0)
        self.hidden[task] = now
        return task

    def ack(self, task):
        self.hidden.pop(task, None)


queue = Queue(timeout=60)
queue.waiting.append("bonus A-17")
print("minute 0, worker 1:", queue.take(now=0))
print("minute 30, worker 2:", queue.take(now=30))
print("minute 61, worker 2:", queue.take(now=61))
```

```text
minute 0, worker 1: bonus A-17
minute 30, worker 2: None
minute 61, worker 2: bonus A-17
```

> 🤔 **Predict first:** worker 1 is alive, the task is simply long. How could the queue tell it from a dead one?

It could not. To the queue a slow worker and a dead one look the same: both are silent. In Celery with Redis this time is [one hour](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html) by default.

## Experiment 1. A task longer than the visibility timeout

Now the real Celery: two workers, a task of 8 seconds, a visibility timeout of 5 seconds.

```text
03:13:14 w1 start A-17
03:13:19 w2 start A-17
03:13:22 w1 done  A-17, rows added: 1
03:13:29 w2 done  A-17, rows added: 1
bonuses in db: 2
```

This is where Olena's 100 points came from. Both workers did everything right. (By the log the second one worked two seconds longer; it does not change the conclusion.)

To keep the experiment short, the check for overdue messages is sped up to one second here. Without that, [Kombu](https://github.com/celery/kombu/blob/v5.7.0/kombu/transport/redis.py), the library inside Celery, looks for them about once every 100 seconds, so the repeat comes a little later than the timeout itself.

The first protection is to agree on the numbers: **the time limit of a task is smaller than the visibility timeout**. Then a long task is stopped by Celery and not caught up by its double.

```py
app.conf.update(
    task_soft_time_limit=100,
    task_time_limit=120,
    broker_transport_options={"visibility_timeout": 600},
)
```

But a repeat is still possible: the worker added the bonus and crashed a moment before the acknowledgement.

## The solution: let it repeat

Let us not try to forbid the second run. Let us make it change nothing.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
    CREATE TABLE naive (order_ref TEXT, amount INTEGER);
    CREATE TABLE bonuses (order_ref TEXT PRIMARY KEY, amount INTEGER);
""")


def naive(order_ref):
    db.execute("INSERT INTO naive VALUES (?, 50)", (order_ref,))


def once(order_ref):
    db.execute("INSERT INTO bonuses VALUES (?, 50) ON CONFLICT DO NOTHING", (order_ref,))


for task in (naive, once):
    task("A-17")
    task("A-17")                                # a repeated delivery
print("naive:", db.execute("SELECT sum(amount) FROM naive").fetchone()[0])
print("idempotent:", db.execute("SELECT sum(amount) FROM bonuses").fetchone()[0])
```

```text
naive: 100
idempotent: 50
```

The rule "one bonus per order" is now held by the database and not by hope. The same experiment with Celery:

```text
03:13:12 w2 start A-17
03:13:17 w1 start A-17
03:13:20 w2 done  A-17, rows added: 1
03:13:25 w1 done  A-17, rows added: 0
bonuses in db: 1
```

The task ran twice again. There is one bonus.

When the effect is external (an email, a payment), a unique key in our database is not enough. Then the key is passed on: payment services accept an [idempotency key](https://docs.stripe.com/api/idempotent_requests) and reject the repeat themselves.

## Experiment 2. Kill the worker in the middle of the work

Now about Taras, who got nothing. By default Celery acknowledges a message **before** running it. The flag `task_acks_late` moves the acknowledgement to **after**.

> 🤔 **Predict first:** is `task_acks_late` alone enough for a task to survive any crash?

A Celery worker is a main process with pool processes under it. What crashes may be a pool process (it ran out of memory) or the whole container.

| What was killed | Settings | What happened to the task |
|---|---|---|
| a pool process | default | lost |
| a pool process | `task_acks_late` | **lost too** |
| a pool process | `task_acks_late` + `task_retry_on_worker_lost` | repeated, the bonus is there |
| the whole container | default | lost |
| the whole container | `task_acks_late` | waits for the visibility timeout, then repeats |

The second row is the most surprising. The main process is alive, it sees the death of the pool process, records the task as failed and acknowledges it. That is why a second setting is needed.

There are two such settings, and the difference between them deserves an experiment of its own. Here is a task that kills its own process every time, like a task that does not fit in memory:

| Setting | Starts in 15 seconds, first run | Second run |
|---|---|---|
| `task_reject_on_worker_lost` | **279** | **159** |
| `task_retry_on_worker_lost` | **4** | **4** |

The first returns the message to the queue endlessly: the worker is busy only with dying. The second appeared in [Celery 5.7](https://docs.celeryq.dev/en/stable/history/whatsnew-5.7.html) and counts the attempts: the first one and three retries. The pause between them is 180 seconds by default; in the experiment it is shortened to two with `default_retry_delay`.

## Experiment 3. An ordinary update

Crashes are rare, but updates may happen every day. The task takes 10 seconds, and the container is stopped right after it starts.

| Time to stop | Settings | Exit code | What happened to the task |
|---|---|---|---|
| 3 s | default | 137 | **lost** |
| 3 s | `task_acks_late` | 137 | waits for the visibility timeout |
| 20 s | `task_acks_late` | 0 | finished |
| 8 s | + soft shutdown 3 s | 0 | **returned to the queue** at once |

The last row is the best: the worker did not have enough time, but it gave the task back itself. This takes two things: `worker_soft_shutdown_timeout` and the variable `REMAP_SIGTERM=SIGQUIT`, which asks Celery to understand the stop signal in exactly this way ([documentation](https://docs.celeryq.dev/en/stable/userguide/workers.html)). And the time to stop in Compose has to be longer than the soft shutdown.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Stop["stop signal"] --> Soft{"done within the<br>soft shutdown?"}
    Soft -->|"yes"| Done["finished"]
    Soft -->|"no"| Back["back to the queue"]
    Back --> Next["a new worker<br>starts from the beginning"]
    Stop -.->|"out of time: SIGKILL"| Lost["lost or<br>waits for the timeout"]

    class Stop step
    class Soft decision
    class Done,Next success
    class Back warning
    class Lost error
```

"Starts from the beginning" has a price too. So a task of one hour is better split into sixty of one minute, for example [one per day of data](data_layers.md).

## The settings together

```py
# app/worker.py
app.conf.update(
    task_ignore_result=True,                    # the status of the report lives in PostgreSQL
    task_acks_late=True,                        # acknowledge after the work, not before it
    task_retry_on_worker_lost=True,             # the process was killed: retry, but not endlessly
    worker_prefetch_multiplier=1,               # do not grab tasks in advance
    task_soft_time_limit=100,
    task_time_limit=120,
    broker_transport_options={"visibility_timeout": 600},
    worker_soft_shutdown_timeout=20,            # together with the variable REMAP_SIGTERM=SIGQUIT
)
```

The numbers have to stand in ascending order: **task limit (120) < visibility timeout (600)** and **soft shutdown (20) < `stop_grace_period` (30)**. Late acknowledgement may be switched on only for idempotent tasks: it trades a loss for a repeat.

### Redis as a queue is not a cache

A cache is allowed to throw out old keys when memory runs out. If the same Redis also holds the queue, and the policy is `allkeys-lru`, it can throw out the queue itself. In a trial run with a limit of 8 MB all 500 tasks vanished this way, and the application did not get a single error. Set `noeviction` for the queue, and for the cache it is better to have [a separate Redis](https://redis.io/docs/latest/develop/reference/eviction/).

## Does it have to be Celery

No. Every queue has repeats and acknowledgements; only the default settings differ. If the database is already PostgreSQL and there are few tasks, the queue can live in the database itself, for example with [Procrastinate](https://procrastinate.readthedocs.io/en/stable/). Then the row of the report and the task are created in one transaction, and Redis is not needed. For an existing project on Celery it is cheaper to fix the settings than to change the library.

## Check your understanding

<details markdown="1">
<summary>Why not simply set the visibility timeout to a day?</summary>

There will be fewer repeats, but if the container really dies, the task will wait for a day. The number is chosen by the longest task with a margin, and the task itself is bounded by a time limit.

</details>

<details markdown="1">
<summary>A task sends an email. Will a row with a unique key in the database save you from a second email?</summary>

Not completely. Record the key before the email, and the email may be lost; after the email, and it may be sent twice. You choose which is worse, or use a service that accepts an idempotency key itself.

</details>

<details markdown="1">
<summary>After every update the worker exits with the code 137. What does this point to?</summary>

It is killed by force because it does not manage to stop in time. Compare the duration of the task, the soft shutdown and `stop_grace_period`. The same code also appears when memory runs out.

</details>

**Change one requirement.** A bonus for the same order may now be added a second time if the customer paid extra. What should the unique key be?

**What comes next.** The workers can already repeat safely. The [data lake with layers](data_layers.md) stands on this: every layer can be rebuilt.

<!-- links -->

## Related pages and links

- **In this book:** [A monolith with workers](monolith_workers.md) · [An event that arrived twice](domain_events.md) · [Idempotent agent tools](agent_tools.md) · [Docker: stopping a container](docker_image.md)
- **Documentation:** [Celery: tasks](https://docs.celeryq.dev/en/stable/userguide/tasks.html) · [Celery and Redis](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html) · [Celery: stopping a worker](https://docs.celeryq.dev/en/stable/userguide/workers.html)
- **Read more:** [Idempotent Consumer](https://microservices.io/patterns/communication-style/idempotent-consumer.html) · [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html)
