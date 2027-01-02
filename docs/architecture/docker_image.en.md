---
title: "Dockerfile for Python: Image, Layers and Secrets Explained"
description: "Docker for Python: why a container if there is venv, the order of layers in a Dockerfile, secrets, data and stopping a container. Real output."
---

# Dockerfile for Python: Image, Layers and Secrets Explained

On Anna’s laptop the practice reporting service works. On the server it crashes: the Python version there is different and a system library is missing. "But I deployed the same code," says Anna. "The code is the same," agrees Maksym. "And what else does it need to start?"

Anna opened the dependency list. The missing library wasn’t there.

“I pinned the Python packages. Why is a clean machine missing something I never installed?”

> Lend Solomiia only the project directory. What stays behind on your laptop?

“The interpreter and system libraries. I’ll specify how to build the environment and try the same image on both machines.”

**In short.** An application is more than its code: it needs an interpreter, packages and system libraries. An **image** gathers all of this into one unchanging file that starts the same way on a laptop, in CI and on a server. Settings and data do not go into the image: they come from outside.

The full example is in the folder [`examples/cafe_workers`](https://github.com/NikoriakViktor/python-architecture-patterns/tree/main/examples/cafe_workers). The outputs on this page come from runs on 26 December 2026; the times on your machine will differ.

## The naive attempt: `git pull` on the server

The first way to update a server is obvious: log in to it, pull the code and install the missing packages.

```bash
git pull
pip install -r requirements.txt
systemctl restart cafe
```

It works while there is one server and while someone remembers what is installed on it. Then come questions with no answer. Which Python version is there? Who installed `libpq`, and when? If the new version is broken, how do you bring back yesterday's one together with yesterday's packages?

> 🤔 **Predict first:** `venv` isolates Python packages. What does it not isolate?

The interpreter, the system libraries and the file system. A container isolates those. But a container shares the operating system kernel with its host, and one line is enough to see it:

```bash
uname -r; grep PRETTY /etc/os-release
docker run --rm python:3.14-slim sh -c 'uname -r; grep PRETTY /etc/os-release'
```

```text
6.6.87.2-microsoft-standard-WSL2
PRETTY_NAME="Ubuntu 24.04.3 LTS"
6.6.87.2-microsoft-standard-WSL2
PRETTY_NAME="Debian GNU/Linux 13 (trixie)"
```

The system is different, the kernel is the same.

| | Python packages | Interpreter and libraries | Kernel |
|---|---|---|---|
| `venv` | its own | shared | shared |
| container | its own | its own | shared |
| virtual machine | its own | its own | its own |

That is why a container is lighter than a virtual machine, but its wall is thinner too. [NIST](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-190.pdf) says directly that containers do not give as clear a security boundary as virtual machines.

## The solution: build once, run everywhere

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Code["code + Dockerfile"] -->|"CI builds once"| Image["image"]
    Image --> Test["tests"]
    Test --> Stage["staging"]
    Stage -->|"the same image"| Prod["server"]
    Env["environment variables"] --> Stage
    Env --> Prod

    class Code,Test step
    class Image decision
    class Stage,Prod success
    class Env warning
```

The image is not rebuilt for each environment: otherwise what reaches the server is not what was checked. The difference between environments lives in variables: the database address, the keys, the log level. This is a rule of the [Twelve-Factor App](https://12factor.net/build-release-run): a release is a build plus configuration. Going back is simple too: start the previous image, if the [database schema](schema_evolution.md) is still compatible with it.

## The order of lines costs half a minute

Both Dockerfiles give the same 410 MB image. Only the order differs.

```dockerfile
FROM python:3.14-slim
WORKDIR /srv
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
```

```dockerfile
FROM python:3.14-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
```

> 🤔 **Predict first:** you change one line in `app/main.py` and build again. Which of the two will install all the packages from scratch?

| Order | Build after changing one line |
|---|---|
| all the code first, then the packages | **31.4 s** |
| the packages first, then the code | **1.5 s** |

Every instruction creates a **layer**. If a layer has changed, all the following ones are built again ([documentation](https://docs.docker.com/build/cache/invalidation/)). In the first version a change in the code also resets the layer with the packages. Hence a short rule: what changes rarely goes higher.

Here is the whole Dockerfile from the example:

```dockerfile
FROM python:3.14-slim

WORKDIR /srv
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

USER nobody
CMD ["fastapi", "run", "app/main.py", "--port", "8000"]
```

`USER nobody` takes administrator rights away from the process inside the container. The base image is `slim`, not `alpine`: the page of the [Python image](https://hub.docker.com/_/python) warns that Alpine has a different C library (musl), and some ready-made packages will not work on it.

## What does not go into an image

### Secrets

Anna passed a token as a build argument, and deleted the file with the key in the next command. Is anything left in the image?

```dockerfile
FROM python:3.14-slim
ARG TOKEN
COPY key.txt /tmp/key.txt
RUN echo "using $TOKEN" > /dev/null && rm /tmp/key.txt
```

Save this Dockerfile in a new, empty directory. Use only the dummy value below. Before inspecting the history, build the image in that directory.

```bash
printf '%s\n' demo-token > key.txt
docker build --build-arg TOKEN=demo-token -t cafe:sec .
docker history --no-trunc --format '{{.CreatedBy}}' cafe:sec | head -2
```

```text
RUN |1 TOKEN=demo-token /bin/sh -c echo "using $TOKEN" > /dev/null && rm /tmp/key.txt # buildkit
COPY key.txt /tmp/key.txt # buildkit
```

The token is visible in the history. The deleted file is still there too: it was taken out of the previous layer in a `docker save` archive, and inside was the same `demo-secret`. Layers are only added, so `rm` hides a file and does not erase it. For the build there are [secret mounts](https://docs.docker.com/build/building/secrets/), for running there are environment variables or the platform's secret store.

### Data

```bash
docker run --rm --name cafe python:3.14-slim sh -c 'echo order-1 > /srv/orders.txt; cat /srv/orders.txt'
docker run --rm --name cafe python:3.14-slim cat /srv/orders.txt
```

```text
order-1
cat: /srv/orders.txt: No such file or directory
```

Every update creates a new container, and everything written in the old one disappears. So the database lives in a volume (`volume`) or in a managed service, and uploaded files live in [object storage](data_layers.md). A container should be something you do not mind deleting.

## You need to know how to stop a container

During an update `docker stop` sends the process SIGTERM: "finish what you are doing". If it has not exited in 10 seconds, SIGKILL arrives ([documentation](https://docs.docker.com/reference/cli/docker/container/stop/)).

> 🤔 **Predict first:** what will happen to a job that counts a report for fifteen seconds?

It will be cut off. For a web server ten seconds are usually enough, for background work often not; how to live with this is shown in the chapter ["Celery and Redis: Why a Task Is Lost or Runs Twice"](worker_failures.md). Two things are worth doing right now:

- Write `CMD` as a list: `["fastapi", "run", …]`. A line without brackets is started through `/bin/sh -c`, and the shell does not pass the signal on ([reference](https://docs.docker.com/reference/dockerfile/#entrypoint)).
- Look at the exit code. `137` means the process was killed by force: it did not stop in time or took too much memory.

## One process, one container

The web server, the background worker and the migration can have **one image and different commands**. Then they are restarted and scaled separately, and the version of the code in them is always the same. Several containers on one server are described with [Docker Compose](https://docs.docker.com/compose/how-tos/production/), and for a small product this is often enough.

A migration is run as a separate step, not when the web server starts: if three copies start, they will begin to change the schema at the same time. The Django team answered such a report with the advice to migrate [from one instance only](https://code.djangoproject.com/ticket/30490).

## When Docker is unnecessary

- A script that you run yourself on your own machine: `venv` is enough.
- A platform that builds the application itself from a repository: there is an image, but it is made for you.
- A learning project with nothing to deliver yet.

## Check your understanding

<details markdown="1">
<summary>Why can't you build one image for staging and another for the server from the same code?</summary>

New versions of the packages or of the base image could have come out between the two builds. One thing was checked and another was started. That is why you build once and tell the environments apart by variables.

</details>

<details markdown="1">
<summary>Anna deleted the file with the password using <code>RUN rm</code>. Why does the password have to be changed?</summary>

The file stayed in the previous layer, and anyone who has the image can read it. Deleting in a new layer erases nothing in the old one.

</details>

<details markdown="1">
<summary>The database container was deleted, but the data survived. Where was it?</summary>

In a volume, which lives apart from the container. But a volume is not a backup: if the disk fails, the volume is gone too.

</details>

**Change one requirement.** The report service needs a heavy 500 MB library, and the web server does not. One image or two? What do you lose in each case?

**What comes next.** The image is there. Now let us decide [how many processes to start from it](monolith_workers.md) and whether these are already microservices.

<!-- links -->

## Related pages and links

- **In this book:** [Monolith, workers or microservices](monolith_workers.md) · [Migrations without downtime](schema_evolution.md) · [Composition Root: where settings are wired](composition_root.md)
- **Notes Chat App (Django):** [Docker: the basics](https://nikoriak.dev/notes_chat_app/en/11_deployment/deploy_14_docker_basics_full/) · [Docker Compose](https://nikoriak.dev/notes_chat_app/en/11_deployment/deploy_15_docker_compose_full/)
- **Documentation:** [Dockerfile: best practices](https://docs.docker.com/build/building/best-practices/) · [uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/) · [FastAPI in containers](https://fastapi.tiangolo.com/deployment/docker/)
- **Read more:** [The Twelve-Factor App](https://12factor.net/) · [NIST SP 800-190](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-190.pdf)
