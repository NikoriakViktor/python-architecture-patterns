---
title: "Monolith vs Microservices: FastAPI, Celery and Redis Example"
description: "Monolith or microservices: how to move long work out of a web request into a queue, a 202 response, a Celery worker in Docker and when to split."
---

# Monolith vs Microservices: FastAPI, Celery and Redis Example

In a recording of an old Smachno outage, Iryna clicks “Report for the year”. The browser spins its wheel and a minute later shows an error. During that same minute the till cannot record a single order. "We need microservices," says Anna. "Possibly," answers Maksym. "And what exactly do you want to split: the work or the application?"

Anna drew a boundary between two processes. The arrow marked “waiting” crossed it.

“Even with two services the till will wait if it still needs the file. What can I give Iryna right now?”

> At the cleaners, do you get the clean coat immediately or a ticket?

“A job number. First record the job durably. A separate process can prepare the report. I’ll check the till takes another order meanwhile.”

**In short.** Long work is moved out of the web request: the API records the job, puts a message in a **queue** and answers at once, and a separate process, a **worker**, does the counting. The code, the database and the release stay shared, so this is still a **monolith**; it just runs as several types of processes. A **microservice** begins where a part has to be released separately and owns its own data.

The first example runs on the standard library. The full application with Docker Compose is in the folder [`examples/cafe_workers`](https://github.com/NikoriakViktor/python-architecture-patterns/tree/main/examples/cafe_workers), and the output comes from running it.

## The naive attempt: count inside the request

```python
import asyncio
import time


async def report():
    time.sleep(0.3)                             # a long calculation


async def order(started):
    return round(time.perf_counter() - started, 1)


async def main():
    started = time.perf_counter()
    slow = asyncio.create_task(report())
    quick = asyncio.create_task(order(started))
    print("the till waited:", await quick, "s")
    await slow


asyncio.run(main())
```

```text
the till waited: 0.3 s
```

The till was not counting anything, but it waited for the whole report: there is one event loop for everybody. In FastAPI the same happens with any long call inside `async def`. A route declared with a plain `def` is run by FastAPI in [a separate thread](https://fastapi.tiangolo.com/async/), and the till comes back to life.

But this does not help Iryna. Her request still takes a minute, and between her and the server stand the browser, the proxy and the platform, each with its own limit of patience. Heroku, for example, cuts a request off if the first byte of the response has not arrived [within 30 seconds](https://devcenter.heroku.com/articles/limits).

> 🤔 **Predict first:** does Iryna really need to keep the connection open while the report is being counted? What does she need to get at once?

## The second attempt: a background task in the same process

At once she needs only a number: "accepted, report no. 1". FastAPI has `BackgroundTasks` for this: the response goes out immediately, and the function runs after it. Let us check what happens when an update is released in the middle of the work. The task takes 15 seconds, and the container is stopped with the default 10 seconds to finish.

```text
response 202
start A-17
bonuses in db: 0
```

The client got "accepted", the work began and vanished. There is no record of it anywhere, so nobody will ever find out. The [FastAPI documentation](https://fastapi.tiangolo.com/tutorial/background-tasks/) recommends `BackgroundTasks` for small things, and tools like Celery for heavy computation.

## The solution: a queue and a worker

```mermaid
sequenceDiagram
    participant I as Iryna
    participant A as API
    participant D as PostgreSQL
    participant Q as Redis
    participant W as worker
    I->>A: POST /reports
    A->>D: a row in reports, pending
    A->>Q: build_report(1)
    A-->>I: 202, /reports/1
    W->>Q: take the task
    W->>D: done, total
    I->>A: GET /reports/1
    A->>D: read the status
    A-->>I: done, 305
```

The use case knows nothing about HTTP or the queue:

```py
# app/reports.py
def request_report(day: str) -> int:
    with connect() as db:                       # leaving the with block commits
        row = db.execute("INSERT INTO reports (day) VALUES (%s) RETURNING id", (day,)).fetchone()
    return row[0]


def build_report(report_id: int) -> None:
    ...                                         # a long calculation
    with connect() as db:
        db.execute("""
            UPDATE reports SET status = 'done', total = (
                SELECT coalesce(sum(amount), 0) FROM sales WHERE sales.day = reports.day)
            WHERE id = %s""", (report_id,))
```

The route and the Celery task are two thin [entrances](service_layer.md) to it:

```py
# app/main.py
@app.post("/reports", status_code=202)
def create_report(data: ReportIn, response: Response):
    report_id = reports.request_report(data.day.isoformat())    # first a row in the database, commit
    worker.build_report.delay(report_id)                        # then a message in the queue
    response.headers["Location"] = f"/reports/{report_id}"
    return {"id": report_id, "status": "pending"}
```

```py
# app/worker.py
@app.task(default_retry_delay=10)
def build_report(report_id: int) -> None:
    reports.build_report(report_id)
```

Three decisions here are not accidental.

- **First the database, then the queue.** The other way round, the worker could take the task before the row appears.
- **The message holds only a number.** The data is in the database, where it is fresh and exists once.
- **The status of the report is in PostgreSQL, not in Celery.** The queue knows about the message, but it is the application that has to know about the report.

If the process crashes exactly between the database and the queue, the row stays `pending` forever. The cure is an [outbox](domain_events.md) or a simple periodic job that sends old `pending` rows again.

### One image, different commands

```yaml
services:
  api:
    image: cafe-workers:dev                     # CMD from the Dockerfile: fastapi run
    ports: ["127.0.0.1:8000:8000"]

  worker:
    image: cafe-workers:dev                     # the same image
    command: ["celery", "-A", "app.worker", "worker", "-c", "2", "-l", "warning"]
    environment: {REMAP_SIGTERM: SIGQUIT}       # soft shutdown, see the next chapter
    stop_grace_period: 30s
    mem_limit: 384m
```

The database, Redis and the migration are described in the full file.

Run the following in `examples/cafe_workers` with Bash, curl and Python 3. Use the ID from the response. The sample below shows a fresh database. On the first poll you may already see `running` or `done`.

```bash
set -e
docker compose up -d --build
url=http://127.0.0.1:8000
curl -fsS --retry 20 --retry-connrefused --retry-delay 1 "$url/openapi.json" -o /dev/null
reply=$(curl -fsS -D /dev/stderr "$url/reports" -H 'content-type: application/json' -d '{"day":"2026-12-01"}')
echo "$reply"
id=$(python3 -c 'import json, sys; print(json.load(sys.stdin)["id"])' <<< "$reply")
done_flag=0
for attempt in {1..30}; do
    report=$(curl -fsS "$url/reports/$id")
    echo "$report"
    if python3 -c 'import json, sys; sys.exit(json.load(sys.stdin)["status"] != "done")' <<< "$report"; then
        done_flag=1
        break
    fi
    sleep 1
done
test "$done_flag" = 1
```

Selected lines from one run follow.

```text
HTTP/1.1 202 Accepted
location: /reports/1

{"id":1,"status":"pending"}
{"id":1,"status":"pending","total":null}
{"id":1,"status":"done","total":305}
```

The code [202](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3) means "accepted but not done yet". After that the page asks for the status every few seconds. More reports need more workers: `docker compose up -d --scale worker=3`, and the API is not touched.

## So are these microservices already?

> 🤔 **Predict first:** we have five containers. How many applications do we have?

One. What to count is not containers but what is **released together**. James Lewis and Martin Fowler describe microservices as small services that run in their own processes and are [deployed independently](https://martinfowler.com/articles/microservices.html). In our case a change to the `reports` table affects both the API and the worker, so they are released as one version.

| | One process | Monolith with workers | Microservices |
|---|---|---|---|
| Code | one | one | each has its own |
| Database | one | one | each has its own |
| Release | together | together | separately |
| Add power to one part | no | yes | yes |
| A change across the boundary | a function call | a function call | a contract and two versions |
| Data from two parts | `JOIN` | `JOIN` | a network request or a copy |

The middle column has no settled name of its own, so we say it plainly: a monolith with several types of processes. Large systems are built this way too. In [GitLab](https://docs.gitlab.com/development/architecture/) the Puma web server and the background job processor Sidekiq are parts of one application with a shared PostgreSQL and Redis.

In practice there are intermediate forms too. In [GeoHydroAI](https://geohydroai.org/), a platform by the author of this book with flood maps and forecasts for the rivers of Ukraine, the site answers at once, and separate processes and services do the heavy data processing.

The worst option lies in between: a **distributed monolith**, where there are many services but they have to be released at the same time. It has the price of microservices without their benefit.

## When to really split

Start not from the name but from the pain, and take the cheapest step that removes it.

| Pain | First step |
|---|---|
| requests are slow | move the work to a worker |
| long tasks hold up short ones | a separate queue and a separate worker |
| the worker needs heavy libraries | a second image from the same code, the same release |
| a different machine is needed, for example with a GPU | the same worker on it, with its own queue |
| two teams wait for each other's releases | module boundaries checked by tests, and then a separate service |
| a part has different requirements for security or availability | a separate service with its own data |

Only the last two rows lead to microservices. Fowler also names the [prerequisites](https://martinfowler.com/bliki/MicroservicePrerequisites.html): create a server quickly, see failures, deploy quickly. Without them ten services are ten places where something has silently broken.

Splitting starts with the data, not with the network. While two services write to the same tables, they are tied more tightly than by a function call: a [shared database](https://microservices.io/patterns/data/shared-database.html) forces you to agree on every schema change. So first give the part its own tables and remove the `JOIN` across the boundary. If the pain is gone after that, you may not need to go further.

A single PostgreSQL server is not a verdict here. A part can have its own data on a shared server too: [separate tables, a schema or a database](https://microservices.io/patterns/data/database-per-service.html) for each service, and a separate role that cannot see what belongs to others. What stays shared is the capacity and the failure of the server, but not the schema.

### What the famous stories do not prove

- **Amazon Prime Video** moved a video monitoring tool from many cloud functions into one process and [cut infrastructure costs by more than 90%](https://web.archive.org/web/20230504060528/https://www.primevideotech.com/video-streaming/scaling-up-the-prime-video-audio-video-monitoring-service-and-reducing-costs-by-90). This is one tool, not the whole of Prime Video. The components stayed the same, and the way they communicate changed: a good example of what [ports](../foundations/clean_architecture.md) are for.
- **Segment** merged more than 140 services [into one](https://www.twilio.com/en-us/blog/developers/best-practices/goodbye-microservices) and named the price honestly: a failure of one part now affects the rest.
- **Shopify**, on the contrary, [moved the storefront](https://shopify.engineering/how-shopify-reduced-storefront-response-times-rewrite) into a separate application for the sake of speed.

All three are large companies. We found no stories of small teams with measurements, so these numbers should not be carried over to your own project.

## When even a worker is too much

If the work takes less than a second, do it in the request. If a schedule starts it once a day, `cron` and a script with [the same use case](service_layer.md) are enough. A queue adds Redis, one more process and new kinds of failures, which are the subject of the next chapter.

## Check your understanding

<details markdown="1">
<summary>Why does the route create the row in the database before <code>delay()</code> and not after?</summary>

The worker may take the message instantly. If the row is not there yet, the `UPDATE` changes nothing, and the report stays `pending`.

</details>

<details markdown="1">
<summary>The API and the worker are in two repositories, but they write to the same tables and are released together. Are these microservices?</summary>

No, this is a distributed monolith. Two repositories added work and gave no independence: a schema change still has to be agreed on.

</details>

<details markdown="1">
<summary>During an update the new API is already sending tasks while the old worker is still running. What should you remember?</summary>

The arguments of a task are a contract, even in a monolith: the queue may hold messages from the previous version. A new argument is first added as optional, just like a column in a [migration without downtime](schema_evolution.md).

</details>

**Change one requirement.** Iryna wants to see the percentage of completion. Where should it be stored, and who updates it?

**What comes next.** The worker works. Time to kill it and see [what happens to the task](worker_failures.md).

<!-- links -->

## Related pages and links

- **In this book:** [Docker: one image](docker_image.md) · [Service Layer](service_layer.md) · [Events and the outbox](domain_events.md) · [Patterns of distributed systems](distributed_and_ui.md)
- **News Hub (FastAPI):** [Мікросервіси: коли варто](https://nikoriak.dev/news_hub/10_docker_and_ci/microservices/) (in Ukrainian)
- **Notes Chat App (Django):** [Django Tasks and Celery](https://nikoriak.dev/notes_chat_app/en/06_application_architecture/django_tasks_full/)
- **Documentation:** [Celery](https://docs.celeryq.dev/en/stable/) · [FastAPI: background tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/) · [Docker Compose](https://docs.docker.com/compose/)
- **Read more:** [Microservices (Lewis, Fowler)](https://martinfowler.com/articles/microservices.html) · [Don't start with a monolith (Tilkov)](https://martinfowler.com/articles/dont-start-monolith.html) · [Asynchronous Request-Reply](https://learn.microsoft.com/en-us/azure/architecture/patterns/asynchronous-request-reply)
