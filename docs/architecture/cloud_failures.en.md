---
title: "Retry, Health Check and Backup in Python: Cloud Failures"
description: "What to do when a database, a zone or a region is unavailable: timeouts and retries with jitter in Python, liveness and readiness, a tested PostgreSQL backup."
---

# Retry, Health Check and Backup in Python: Cloud Failures

Anna and Maksym simulate an outage on the test copy of Smachno. In the exercise it’s Friday evening and the till is silent. Maksym opens the provider's status page: "we are observing an increased error rate". Nobody touched the code. "So we just wait?" asks Iryna. "That depends on what we did before Friday," answers Maksym.

Anna was reaching for Retry.

“Every till wants to retry at once. Could we make the worst minute even worse?”

> Plot ten retries after the same signal. Where does a queue form?

“I’ll cap attempts and spread them out. For payments I’ll first check whether retrying is safe. Data loss needs a separate recovery drill.”

**In short.** The cloud fails at every level: a copy, a zone, a managed service, a whole region. A short failure is treated with a **timeout** and a few **retries with a random pause**. A long one is survived if part of the application can work without the broken dependency. And the loss of a region is survived only with a **backup that somebody has already restored**.

The plain Python examples can be run. The backup experiment was done on PostgreSQL 18 in Docker, and its output is real.

## What exactly fails

| Level | What really happened | What helps |
|---|---|---|
| Managed service | AWS, October 2025: a [bug in DNS automation](https://aws.amazon.com/message/101925/) made DynamoDB unavailable, and the other services took more than 14 hours to recover | timeouts, working without optional dependencies |
| Zone | Google Cloud, London, October 2026: [power was lost](https://status.cloud.google.com/incidents/Xs2XTHzAVC9YnafnPyzj), the generators did not start, more than 6 hours of failure | copies in several zones and spare capacity |
| Region | AWS, Bahrain, 2026: physical damage, and data that lived only there [could not be restored](https://health.aws.amazon.com/health/status) | a backup in another region |
| Configuration | Cloudflare, November 2025: a [broken file](https://blog.cloudflare.com/18-november-2025-outage/) spread across the whole network | gradual rollout, fast rollback |

In London the neighbouring zones suffered too: the load of everyone who had lost their own zone rushed into them. Remember this detail, it is about to return in our own code.

## The naive attempt: it failed, so try again

The till calls the API, the API calls the menu service, which calls the database. The developer of each layer decided: "three attempts, just in case".

> **Predict first:** the database is down. How many queries will it receive from one press of a button if there are three layers? And if there are five?

```python
def calls_to_database(layers, tries=3):
    calls = 0

    def request(layer):
        nonlocal calls
        if layer == 0:                          # we reached the database, and it is down
            calls += 1
            raise ConnectionError
        for attempt in range(tries):
            try:
                return request(layer - 1)
            except ConnectionError:
                if attempt == tries - 1:
                    raise

    try:
        request(layers)
    except ConnectionError:
        return calls


for layers in (1, 3, 5):
    print("layers:", layers, "queries to the database:", calls_to_database(layers))
```

```text
layers: 1 queries to the database: 3
layers: 3 queries to the database: 27
layers: 5 queries to the database: 243
```

Not 15 but 243: attempts multiply. A database that has almost got up takes the blow and goes down again. The [AWS library](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) gives the same number, 243. Hence the first rule: **one layer retries**, and the rest pass the error up at once.

### Everyone retried at the same instant

The second trap is in time. A thousand tills lost the connection at once, and each waits exactly 1, 2, 4 and 8 seconds. Let us count the biggest rush within a tenth of a second:

```python
import random
from collections import Counter


def busiest_moment(jitter, clients=1000):
    rnd = random.Random(1)
    hits = Counter()
    for _ in range(clients):
        moment = 0.0
        for attempt in range(4):
            longest = 2 ** attempt              # 1, 2, 4, 8 seconds
            moment += rnd.uniform(0, longest) if jitter else longest
            hits[int(moment * 10)] += 1
    return max(hits.values())


print("equal pauses:", busiest_moment(jitter=False))
print("random pauses:", busiest_moment(jitter=True))
```

```text
equal pauses: 1000
random pauses: 155
```

Pauses of equal length relieved nothing: the tills simply agreed to strike together. A random pause (**jitter**) scattered them in time, and the worst moment became more than six times lighter.

## The solution: a time limit, one layer, a random pause

```python
import random
import time


def retry(operation, tries=3, base=0.2, longest=2.0, sleep=time.sleep):
    for attempt in range(tries):
        try:
            return operation()
        except TimeoutError:
            if attempt == tries - 1:
                raise                           # out of attempts, the error goes up
            sleep(random.uniform(0, min(longest, base * 2 ** attempt)))


answers = iter([TimeoutError(), TimeoutError(), "menu"])


def load_menu():
    answer = next(answers)
    if isinstance(answer, Exception):
        raise answer
    return answer


pauses = []
print(retry(load_menu, sleep=pauses.append), "after pauses:", len(pauses))
```

```text
menu after pauses: 2
```

In a project such a function usually comes from a library, for example [tenacity](https://tenacity.readthedocs.io/en/latest/). What surrounds it matters more:

1. **A timeout on every network call.** Without it a call does not fail, it hangs and holds a thread. There is nothing to retry.
2. **Retry only what is safe to do twice.** A timeout does not mean "not done": the answer may have been lost after the payment went through. This is where you need an [idempotency key](worker_failures.md).
3. **Do not retry a client error.** Code 400 will not become 200 on the third attempt.

You may also meet the advice to add a [circuit breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker), which stops the calls for a while. AWS warns that such modes are [difficult to test](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/). Start with the three points above.

## The health check that finishes off the healthy

The platform asks the application: "are you alive?" Anna writes an honest check: a query to the database. The database disappears for a minute, all copies answer "no", and the platform restarts every healthy copy. Now both the database and the application are down.

There are really two questions, and their answers differ:

| Question | What it checks | If "no" |
|---|---|---|
| **liveness**: would a restart help? | only the process itself | restart it |
| **readiness**: should requests come here now? | the process and its required dependencies | send nothing, but do not kill it |

```py
@app.get("/live")
def live():
    return {"status": "ok"}                     # it answered, so the process is not stuck


@app.get("/ready")
def ready(db: Annotated[Session, Depends(get_session)]):
    db.execute(text("SELECT 1"))                # no database: an error, requests go elsewhere
    return {"status": "ok"}
```

A restart will not repair somebody else's database. That is why [Microsoft recommends](https://learn.microsoft.com/en-us/azure/architecture/patterns/health-endpoint-monitoring) shallow checks for liveness. The names come from [Kubernetes](https://kubernetes.io/docs/concepts/workloads/pods/probes/), but the questions are the same everywhere. Before you give a platform the address of a check, find out what it does after the answer "no".

## How much failure are we allowed

An application cannot be more reliable than the things it cannot work without. Availabilities **multiply**. The numbers below are made up:

```python
from math import prod

minutes = 30 * 24 * 60
needs = {"platform": 0.9995, "database": 0.9995, "login by a third party": 0.999, "our code": 0.999}


def downtime(parts):
    return round((1 - prod(parts.values())) * minutes)


print("all required:", downtime(needs), "min a month")
del needs["login by a third party"]             # those already logged in work without it
print("without one:", downtime(needs), "min a month")
```

```text
all required: 129 min a month
without one: 86 min a month
```

We did not buy a single server, we only stopped depending on somebody else's login in every request. Walk through your dependencies with the question "what will a person see if this is missing?":

- the e-mail was not sent → put it in a [queue](monolith_workers.md), accept the order;
- the exchange rate is unavailable → show the last known one with its date;
- search is down → show the menu by category;
- the database is down → an honest "try again in a few minutes", not an empty menu.

Promise little. 99.9% allows about 43 minutes of downtime a month, and for a cafe that is already a good goal.

## The backup that does not exist

Maksym set up a nightly backup of the database. The script finishes successfully every night, and a file with the date appears. Then the database was renamed, and the script was not:

> **Predict first:** `pg_dump` did not find the database. Which exit code will the scheduler see?

```bash
pg_dump -U cafe cafe_prod | gzip > backup.sql.gz; echo "code: $?"
ls -l backup.sql.gz | awk '{print $5}'
gunzip -c backup.sql.gz | wc -c
```

```text
pg_dump: error: … FATAL:  database "cafe_prod" does not exist
code: 0
20
0
```

Zero, that is "success". The shell reports the code of the **last** command in the pipeline, and `gzip` honestly compressed emptiness into 20 bytes. A month of green nightly reports and not one backup.

In Bash `set -o pipefail` cures this. It is simpler to remove the pipeline: the custom format of [`pg_dump`](https://www.postgresql.org/docs/current/app-pgdump.html) compresses by itself.

“What if I print the exit code?” Anna asked. “Then the scheduler sees the exit code of the print command. I need the script itself to fail. And I want yesterday’s copy to survive.”

Save this as `backup.sh`. In a practice directory, run `bash backup.sh cafe_prod` with the obsolete name and then `bash backup.sh cafe`. Check `echo $?` immediately after each run. Only a successful dump replaces the previous file.

```bash
set -e
tmp=$(mktemp ./cafe.dump.XXXXXX)
trap 'rm -f "$tmp"' EXIT
pg_dump -U cafe -Fc -f "$tmp" "${1:?database name required}"
mv "$tmp" cafe.dump
```

“And if it exits with zero, can I get the orders back?” Anna chose a fresh database for the rehearsal. Run this on a test server with permission to create databases. Stop if `cafe_check` already exists. Compare the result with the same query on the source at backup time.

```bash
set -e
createdb -U cafe cafe_check
pg_restore -U cafe -d cafe_check --exit-on-error cafe.dump
psql -U cafe -d cafe_check -Atc "SELECT count(*), sum(total), max(at AT TIME ZONE 'UTC') FROM orders"
```

```text
main:      200000|5900000|2026-12-25 23:59:00
restored:  200000|5900000|2026-12-25 23:59:00
```

Three numbers matched: the rows, the sum of money and the time of the last order. Now there is a backup. Google's book on reliability says it briefly: no one really wants to make backups, [what people really want are restores](https://sre.google/sre-book/data-integrity/).

### Two questions for Iryna

There are many technical settings here, but they begin with two answers from the owner:

- **How much time worth of orders can we lose?** This is the [RPO](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/business-continuity-plan-bcp.html). A nightly backup means "up to a day". If that is too much, you need a [continuous archive of the log](https://www.postgresql.org/docs/current/continuous-archiving.html) in PostgreSQL; managed databases often offer it ready-made.
- **How long can we be out of work?** This is the RTO. It is not guessed but measured: time it from "there is no server" to the first order.

And one question for yourself: **where is the backup?** On the same server, it disappears together with it. In the same region, remember Bahrain. Under the same account, the same break-in or the same mistake will delete it. So one backup has to be in another place and under separate access.

## The minimum for a small team

| When | What |
|---|---|
| today | a timeout on every network call; a database backup outside the server |
| this week | retries in one layer with a random pause; separate `/live` and `/ready` |
| once a quarter | restore the backup on an empty server, time it, compare the numbers, write down the date |
| when downtime is expensive | a second zone for the database and the application |

## When this is too much

A second region that works at the same time as the first makes you decide which of the two databases is right. For a cafe that costs more than an evening without a till. A paper notepad next to the till is a recovery plan too, and a tested one.

## Check your understanding

<details markdown="1">
<summary>The till retries a request three times, and the API retries the database query three times. Which change is enough?</summary>

Keep the retries in one layer, otherwise there are nine queries. Usually the one who retries is the one who knows whether it is safe to do the operation twice. For an order the till also sends an idempotency key.

</details>

<details markdown="1">
<summary>Why is a database check in liveness more dangerous than no checks at all?</summary>

Without checks a short database failure would give errors for as long as the failure lasts. With it the platform restarts all the copies, and after the database returns people still wait for them to start, while the database gets a wave of new connections.

</details>

<details markdown="1">
<summary>The managed database makes backups every day. Why have one more?</summary>

Managed backups live with the same provider, often in the same region and under the same access. They save you from a disk failure or a mistaken `DELETE`, but not from losing the region or the account.

</details>

**Change one requirement.** The till must accept orders even when there is no internet at all. Where does the order live then, who gives it a number, and what happens when the connection returns?

**What comes next.** Every line of defence has a price. Let us count [how much the cloud costs](cloud_cost.md) and how to record the decision.

<!-- links -->

## Related pages and links

- **In this book:** [Why a task ran twice](worker_failures.md) · [Events and the outbox](domain_events.md) · [Migrations without downtime](schema_evolution.md) · [Where to run the application](where_to_run.md)
- **Documentation:** [pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html) · [pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html) · [tenacity](https://tenacity.readthedocs.io/en/latest/)
- **Read more:** [AWS: timeouts, retries, jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) · [Google SRE: cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) · [Google SRE: data integrity](https://sre.google/sre-book/data-integrity/) · [AWS: availability arithmetic](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/availability.html)
