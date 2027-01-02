---
title: "Where to Host a Python App: VPS, PaaS, Functions, Kubernetes"
description: "How to choose hosting for Django and FastAPI: a server with Docker Compose, a PaaS, on-demand containers, functions or Kubernetes. Five questions to the app."
---

# Where to Host a Python App: VPS, PaaS, Functions, Kubernetes

The practice service has a working container image and worker. All that is left is to "put it on the internet". Taras suggests functions: "you pay only for requests". Anna has heard that grown-up projects live in Kubernetes. Maksym has a server for 30 euros. Everyone names a platform, and nobody asks what the application itself can do.

Anna crossed out the platform names.

“Every option handles a short request. Where will the overnight report get stuck?”

> Follow one file from upload to morning. What must survive a process stopping?

“I’ll list runtime, storage and recovery needs, then rule out platforms that fail that scenario.”

**In short.** Platforms differ in **which work they take off your hands**: patching the system, renewing the certificate, adding copies. None of them takes away state, migrations and repeated runs. So first put five questions to the application, and only then choose a place. For a first project, one server with Docker Compose or a PaaS is usually enough.

The examples run on the standard library. Platform limits were checked against their documentation on 26 December 2026; they change, so open the links before you choose.

## The naive attempt: just add a second copy

The "Smachno" application keeps login codes in a dictionary. On a laptop it works. On a platform that adds copies by itself under load, this happens:

```python
class Copy:
    """One running copy of the application with its own memory."""

    def __init__(self):
        self.codes = {}

    def send_code(self, email):
        self.codes[email] = "4071"

    def check(self, email, code):
        return self.codes.get(email) == code


first, second = Copy(), Copy()
first.send_code("olena@example.com")                       # the request reached the first copy
print("first copy:", first.check("olena@example.com", "4071"))
print("second copy:", second.check("olena@example.com", "4071"))
```

```text
first copy: True
second copy: False
```

Olena typed the right code and was not let in. There is no error in the logs, and on the second try everything may work.

> **Predict first:** what else, besides a dictionary, will break in the same way? Think of what the application writes to disk and what it starts "by itself, every hour".

Files on the copy's disk and a schedule inside the process. Only one copy sees the file, and the file disappears together with it. And the schedule fires twice with two copies and never with zero copies.

The solution does not depend on the platform: **move state out of the process**. Data goes to PostgreSQL, files to object storage, short codes to the database or Redis, the schedule to one separate process. After that the copies are identical, and there can be as many as you like.

## What the platform takes and what it leaves

| Concern | Server + Compose | PaaS | On-demand containers | Functions | Managed Kubernetes |
|---|---|---|---|---|---|
| Examples | Hetzner, any VPS | Render, Heroku, FastAPI Cloud | Cloud Run, Fargate | AWS Lambda | GKE, EKS |
| Update the operating system | you | platform | platform | platform | shared |
| Update the base image | you | you, with your own Dockerfile | you | platform | you |
| HTTPS certificate | you | platform | platform | platform | you |
| Add copies | you | partly | platform | platform | you set the rules |
| Migrations, state, repeats | **you** | **you** | **you** | **you** | **you** |

Read the last row again. It is the same everywhere, which is why the earlier chapters on [migrations](schema_evolution.md) and [repeated tasks](worker_failures.md) are needed on any platform.

The second row is a surprise too: your own image hands its care back to you. Heroku patches its own base images, but applications with Docker [have to be rebuilt by you](https://devcenter.heroku.com/articles/dynos).

## Five questions to the application

| Question | If "yes" |
|---|---|
| Is there state on disk or in memory? | move it out first; until then only one copy on one server |
| Is there work longer than 30 seconds? | move it to a [worker](monolith_workers.md) |
| Is there a process that always runs: a worker, a schedule, a WebSocket? | functions do not fit; with containers check that they do not fall asleep |
| Is the load uneven: empty at night, a queue at lunch? | on-demand containers or a PaaS with automatic copies |
| Is there anyone to update the server and restore the database at night? | if "no", pay for a PaaS and a managed database |

Google has a similar list for Cloud Run: the application [needs no persistent local disk and is ready to run as several copies](https://docs.cloud.google.com/run/docs/fit-for-run).

### Why 30 seconds

An AWS Lambda function can run for [up to 30 minutes](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html). A five-minute report seems to fit. But a web request reaches it through API Gateway:

```python
limits = {"AWS Lambda": 30 * 60, "API Gateway (HTTP API)": 30}
report = 5 * 60

weakest = min(limits, key=limits.get)
print("the report needs:", report, "s")
print("cut off by:", weakest, "after", limits[weakest], "s")
```

```text
the report needs: 300 s
cut off by: API Gateway (HTTP API) after 30 s
```

[This limit](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-quotas.html) cannot be raised. In a chain it is the smallest limit that decides, not the largest. Heroku also waits [30 seconds](https://devcenter.heroku.com/articles/limits) for the first byte. So the rule is simple: anything longer goes to a queue, and then the application can move anywhere.

### Why copies can bring down the database

Automatic copies rescue the web part and at the same time multiply connections to the database:

```python
copies, workers, pool = 20, 4, 5
print("connections:", copies * workers * pool)
print("PostgreSQL accepts by default:", 100)
```

```text
connections: 400
PostgreSQL accepts by default: 100
```

[One hundred](https://www.postgresql.org/docs/current/runtime-config-connection.html) is the typical default of `max_connections`. So the maximum number of copies is limited straight away, before the first rush, and a shared connection pool is placed between the application and the database when needed.

## Four places and when each one fits

**One server and Docker Compose.** Docker's documentation says plainly that [the easiest way to deploy is on a single server](https://docs.docker.com/compose/how-tos/production/). The web part, the worker, Redis and the database are described in one file, and the price is known in advance. In return you update the system, watch the disk and restore the database yourself, and a server failure stops everything.

**PaaS.** You hand over code or an image and get an address with HTTPS. The worker runs as one more process of the same application. Watch the disk: on Render a service with a persistent disk [runs as one copy only and is updated with downtime](https://render.com/docs/disks). One more reason to keep files in object storage.

**On-demand containers.** The same image, with anything from zero to many copies. You pay for running time. Two consequences: the first request after sleep waits for a start, and background work after the response may freeze, because by default the processor is given only [while a request is handled](https://docs.cloud.google.com/run/docs/configuring/billing-settings).

**Functions.** Good **next to** the application: shrink a photo after upload, accept a rare webhook. A whole Django or FastAPI application can also run in functions through an adapter, but you pay with cold starts and separate solutions for WebSocket and workers.

### And Kubernetes?

It is not the top of this staircase. Kubernetes gives more control and hands back the work a PaaS took away. Even AWS writes that organisations with Kubernetes [invest in strong SRE teams](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/choosing-aws-container-service.html) that upgrade clusters often. Each version lives for [about 14 months](https://kubernetes.io/releases/patch-releases/).

It fits when there are many services and teams, when you need its API in particular, and when there are people whose job is the cluster. One Django application with a worker does not need it.

## A road, not a choice for ever

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    A["One server<br>or a PaaS"]
    B["Database and files<br>separately"]
    C["Worker and schedule<br>separately"]
    D["On-demand<br>containers"]
    E["Kubernetes"]
    A -- "a second copy is needed" --> B
    B -- "requests near 30 s" --> C
    C -- "uneven load" --> D
    C -- "many teams" --> E

    class A success
    class B,C step
    class D decision
    class E warning
```

Every arrow is labelled with an event. Until the event happens, the step is not needed. The second step is the most valuable: once state has been moved out, the application moves house almost unchanged, because the image is the same.

Going back is normal too. Prime Video [returned one tool](monolith_workers.md) from functions to a single process, because that turned out cheaper.

## When it is too early to choose

If the application is used by one family, take a free PaaS or the smallest server and stop comparing. Check only one thing: that the free plan will not delete the database. On Render it [lives for 30 days](https://render.com/docs/free).

## Check your understanding

<details markdown="1">
<summary>The application stores dish photos in the <code>media/</code> folder. Why is everything fine on one server, while after the move to Cloud Run photos disappear?</summary>

On the server the folder is on a persistent disk. In Cloud Run the file system belongs to the copy: when the copy is stopped, the files vanish, and the neighbouring copy never saw them at all. Photos belong in object storage.

</details>

<details markdown="1">
<summary>The platform adds copies by itself. Why not set the maximum to 100 "just in case"?</summary>

Each copy opens its own database connections, and the number of connections is limited. Under a rush the database goes down, and then every copy stops working. Besides, without a maximum there is no ceiling for the bill either.

</details>

<details markdown="1">
<summary>The schedule "every morning at 8:00" runs inside the web process. What happens on a platform that scales down to zero at night?</summary>

At 8:00 there is no process, and nothing starts. And with three copies the report goes out three times. A schedule must live in one separate process or in the platform's scheduler.

</details>

**Change one requirement.** Iryna wants to see new orders on the screen without reloading the page, over a WebSocket. Which of the five questions now has a different answer, and which places drop out?

**What comes next.** The place is chosen. Now imagine that it [has gone down](cloud_failures.md).

<!-- links -->

## Related pages and links

- **In this book:** [Docker: one image](docker_image.md) · [A monolith with workers](monolith_workers.md) · [Migrations without downtime](schema_evolution.md) · [How much the cloud costs](cloud_cost.md)
- **News Hub (FastAPI):** [Docker і CI](https://nikoriak.dev/news_hub/10_docker_and_ci/) (in Ukrainian)
- **Notes Chat App (Django):** [Розгортання](https://nikoriak.dev/notes_chat_app/11_deployment/) · [Render і Neon крок за кроком](https://nikoriak.dev/notes_chat_app/11_deployment/deploy_15b_render_neon/) (in Ukrainian)
- **Documentation:** [FastAPI: deployment concepts](https://fastapi.tiangolo.com/deployment/concepts/) · [Django: deployment checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/) · [Compose in production](https://docs.docker.com/compose/how-tos/production/)
