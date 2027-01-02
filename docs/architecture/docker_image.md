---
title: "Docker для Python: Dockerfile, образ і контейнер"
description: "Docker для Python: навіщо контейнер, якщо є venv, порядок шарів у Dockerfile, секрети, дані й зупинка контейнера. Приклади з реальним виводом."
---

# Docker для Python: Dockerfile, образ і контейнер

На ноутбуці Анни навчальний сервіс звітів працює. На сервері він падає: там інша версія Python і немає системної бібліотеки. «Я ж виклала той самий код», каже Анна. «Код той самий», погоджується Максим. «А що ще потрібно, щоб він запустився?»

Анна відкрила список залежностей. Потрібної бібліотеки там не було.

— Я зафіксувала Python-пакети. Чому чистій машині бракує того, чого я навіть не встановлювала?

> На хвилину позич Соломії саму теку проєкту. Що залишиться на твоєму ноутбуці?

— Інтерпретатор і системні бібліотеки. Запишу, як зібрати середовище, і спробую запустити той самий образ на двох машинах.

**Коротко.** Застосунок складається не лише з коду: йому потрібні інтерпретатор, пакети й системні бібліотеки. **Образ** збирає це все в один незмінний файл, який однаково запускається на ноутбуці, у CI та на сервері. Налаштування й дані в образ не кладуть: вони приходять ззовні.

Повний приклад лежить у теці [`examples/cafe_workers`](https://github.com/NikoriakViktor/python-architecture-patterns/tree/main/examples/cafe_workers). Виводи на сторінці взято із запусків 26 грудня 2026 року; час на твоїй машині буде іншим.

## Наївна спроба: `git pull` на сервері

Перший спосіб оновити сервер очевидний: зайти на нього, забрати код і доставити пакети.

```bash
git pull
pip install -r requirements.txt
systemctl restart cafe
```

Він працює, поки сервер один і поки хтось пам'ятає, що на ньому встановлено. Далі з'являються питання без відповіді. Яка там версія Python? Хто ставив `libpq` і коли? Якщо нова версія зламалася, як повернути вчорашню разом з учорашніми пакетами?

> 🤔 **Як думаєш:** `venv` ізолює пакети Python. Чого він не ізолює?

Інтерпретатора, системних бібліотек і файлової системи. Їх ізолює контейнер. А ядро операційної системи в контейнера спільне з хостом, і це видно одним рядком:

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

Система інша, ядро те саме.

| | Пакети Python | Інтерпретатор і бібліотеки | Ядро |
|---|---|---|---|
| `venv` | свої | спільні | спільне |
| контейнер | свої | свої | спільне |
| віртуальна машина | свої | свої | своє |

Тому контейнер легший за віртуальну машину, але й стіна в нього тонша. [NIST](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-190.pdf) прямо пише, що контейнери не дають такої чіткої межі безпеки, як віртуальні машини.

## Рішення: збираємо раз, запускаємо всюди

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Code["код + Dockerfile"] -->|"CI збирає один раз"| Image["образ"]
    Image --> Test["тести"]
    Test --> Stage["перевірка"]
    Stage -->|"той самий образ"| Prod["сервер"]
    Env["змінні середовища"] --> Stage
    Env --> Prod

    class Code,Test step
    class Image decision
    class Stage,Prod success
    class Env warning
```

Образ не перезбирають для кожного середовища: інакше на сервер поїде не те, що перевірили. Різниця між середовищами живе у змінних: адреса бази, ключі, рівень журналу. Це правило [Twelve-Factor App](https://12factor.net/build-release-run): реліз — це збірка плюс конфігурація. Повернутися назад теж просто: запустити попередній образ, якщо [схема бази](schema_evolution.md) з ним іще сумісна.

## Порядок рядків коштує пів хвилини

Обидва Dockerfile дають однаковий образ на 410 МБ. Різниця лише в порядку.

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

> 🤔 **Як думаєш:** ти змінюєш один рядок у `app/main.py` і збираєш знову. Який із двох варіантів наново встановить усі пакети?

| Порядок | Збірка після зміни одного рядка |
|---|---|
| спершу весь код, потім пакети | **31,4 с** |
| спершу пакети, потім код | **1,5 с** |

Кожна інструкція створює **шар**. Якщо шар змінився, усі наступні збирають наново ([документація](https://docs.docker.com/build/cache/invalidation/)). У першому варіанті зміна коду скидає й шар із пакетами. Правило звідси коротке: те, що міняється рідко, стоїть вище.

Ось Dockerfile із прикладу цілком:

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

`USER nobody` забирає в процесу права адміністратора всередині контейнера. Базовий образ — `slim`, а не `alpine`: сторінка [образу Python](https://hub.docker.com/_/python) попереджає, що Alpine має іншу бібліотеку C (musl), і частина готових пакетів на ньому не запрацює.

## Чого в образ не кладуть

### Секретів

Анна передала токен як аргумент збірки, а файл із ключем видалила наступною командою. Чи лишилося щось в образі?

```dockerfile
FROM python:3.14-slim
ARG TOKEN
COPY key.txt /tmp/key.txt
RUN echo "using $TOKEN" > /dev/null && rm /tmp/key.txt
```

Збережи цей Dockerfile в новій порожній теці. Використовуй лише вигадане значення з прикладу. Перед переглядом історії збери образ у цій теці.

```bash
printf '%s\n' demo-token > key.txt
docker build --build-arg TOKEN=demo-token -t cafe:sec .
docker history --no-trunc --format '{{.CreatedBy}}' cafe:sec | head -2
```

```text
RUN |1 TOKEN=demo-token /bin/sh -c echo "using $TOKEN" > /dev/null && rm /tmp/key.txt # buildkit
COPY key.txt /tmp/key.txt # buildkit
```

Токен видно в історії. Видалений файл теж на місці: з архіву `docker save` його дістали з попереднього шару, і всередині був той самий `demo-secret`. Шари лише додаються, тому `rm` ховає файл, а не стирає. Для збірки є [секретні монтування](https://docs.docker.com/build/building/secrets/), для роботи — змінні середовища або сховище секретів платформи.

### Даних

```bash
docker run --rm --name cafe python:3.14-slim sh -c 'echo order-1 > /srv/orders.txt; cat /srv/orders.txt'
docker run --rm --name cafe python:3.14-slim cat /srv/orders.txt
```

```text
order-1
cat: /srv/orders.txt: No such file or directory
```

Кожне оновлення створює новий контейнер, і все записане в старому зникає. Тож база живе в томі (`volume`) або в керованому сервісі, а завантажені файли — в [об'єктному сховищі](data_layers.md). Контейнер має бути таким, який не шкода видалити.

## Контейнер треба вміти зупинити

Під час оновлення `docker stop` надсилає процесу SIGTERM: «заверши справи». Якщо той не вийшов за 10 секунд, приходить SIGKILL ([документація](https://docs.docker.com/reference/cli/docker/container/stop/)).

> 🤔 **Як думаєш:** що станеться із завданням, яке рахує звіт п'ятнадцять секунд?

Його обірвуть. Для вебсервера десяти секунд зазвичай досить, для фонової роботи часто ні; як із цим жити, показує розділ [«Celery і Redis: чому задача зникла або виконалася двічі»](worker_failures.md). Дві речі варто зробити вже тепер:

- Писати `CMD` списком: `["fastapi", "run", …]`. Рядок без дужок запускається через `/bin/sh -c`, а оболонка сигналу далі не передає ([довідник](https://docs.docker.com/reference/dockerfile/#entrypoint)).
- Дивитися на код виходу. `137` означає, що процес убили силою: він не встиг зупинитися або забрав забагато пам'яті.

## Один процес — один контейнер

Вебсервер, фоновий обробник і міграція можуть мати **один образ і різні команди**. Тоді їх перезапускають і масштабують окремо, а версія коду в них завжди однакова. Кілька контейнерів на одному сервері описує [Docker Compose](https://docs.docker.com/compose/how-tos/production/), і для невеликого продукту цього часто досить.

Міграцію запускають окремим кроком, а не під час старту вебсервера: якщо стартують три копії, вони почнуть змінювати схему одночасно. Команда Django на таке повідомлення відповіла порадою мігрувати [лише з одного екземпляра](https://code.djangoproject.com/ticket/30490).

## Коли Docker зайвий

- Скрипт, який запускаєш ти сам на своїй машині: досить `venv`.
- Платформа, що збирає застосунок сама з репозиторію: образ є, але роблять його за тебе.
- Навчальний проєкт, де ще нема чого доставляти.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому не можна зібрати один образ для перевірки, а другий для сервера з того самого коду?</summary>

Між двома збірками могли вийти нові версії пакетів чи базового образу. Перевірили одне, а запустили інше. Тому збирають раз, а середовища розрізняють змінними.

</details>

<details markdown="1">
<summary>Анна видалила файл із паролем командою <code>RUN rm</code>. Чому пароль треба змінити?</summary>

Файл лишився в попередньому шарі, і його прочитає кожен, хто має образ. Видалення в новому шарі нічого не стирає в старому.

</details>

<details markdown="1">
<summary>Контейнер бази даних видалили, а дані збереглися. Де вони були?</summary>

У томі, який живе окремо від контейнера. Але том не є резервною копією: якщо зламається диск, зникне й він.

</details>

**Зміни одну вимогу.** Сервісу звітів потрібна важка бібліотека на 500 МБ, а вебсерверу ні. Один образ чи два? Що ти втратиш у кожному варіанті?

**Далі.** Образ є. Тепер вирішимо, [скільки процесів із нього запускати](monolith_workers.md) і чи це вже мікросервіси.

<!-- links -->

## Далі за темою

- **У цій книзі:** [Моноліт, воркери чи мікросервіси](monolith_workers.md) · [Міграції без простою](schema_evolution.md) · [Composition Root: де збирають налаштування](composition_root.md)
- **Notes Chat App (Django):** [Docker: основи](https://nikoriak.dev/notes_chat_app/11_deployment/deploy_14_docker_basics_full/) · [Docker Compose](https://nikoriak.dev/notes_chat_app/11_deployment/deploy_15_docker_compose_full/)
- **Документація:** [Dockerfile: добрі практики](https://docs.docker.com/build/building/best-practices/) · [uv у Docker](https://docs.astral.sh/uv/guides/integration/docker/) · [FastAPI у контейнерах](https://fastapi.tiangolo.com/deployment/docker/)
- **Додатково:** [The Twelve-Factor App](https://12factor.net/) · [NIST SP 800-190](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-190.pdf)
