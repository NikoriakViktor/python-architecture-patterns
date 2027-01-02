---
title: "Моноліт чи мікросервіси: приклад із FastAPI, Celery, Redis"
description: "Моноліт чи мікросервіси: як винести довгу роботу з вебзапиту в чергу, відповідь 202, воркер Celery у Docker і коли справді ділити застосунок."
---

# Моноліт чи мікросервіси: приклад із FastAPI, Celery, Redis

У записі старого збою «Смачно» Ірина натискає «Звіт за рік». Браузер крутить коліщатко, а через хвилину показує помилку. За ту саму хвилину каса не може записати жодного замовлення. «Треба мікросервіси», каже Анна. «Можливо», відповідає Максим. «А що саме ти хочеш розділити: роботу чи застосунок?»

Анна провела межу між двома процесами. Стрілка очікування перетинала її.

— Розділю на два сервіси, а каса й далі чекатиме, якщо мусить дочекатися файлу. Що я можу віддати Ірині вже зараз?

> У пральні тобі одразу повертають чисте пальто чи дають номер?

— Номер роботи. Спочатку надійно запишу завдання. Звіт підготує окремий процес. Перевірю, чи каса приймає наступне замовлення тим часом.

**Коротко.** Довгу роботу виносять із вебзапиту: API записує завдання, кладе повідомлення в **чергу** й одразу відповідає, а рахує окремий процес, **воркер**. Код, база й випуск лишаються спільними, тож це досі **моноліт**, просто він працює кількома типами процесів. **Мікросервіс** починається там, де частину треба випускати окремо й вона володіє власними даними.

Перший приклад працює на стандартній бібліотеці. Повний застосунок із Docker Compose лежить у теці [`examples/cafe_workers`](https://github.com/NikoriakViktor/python-architecture-patterns/tree/main/examples/cafe_workers), вивід узято з його запуску.

## Наївна спроба: порахувати у запиті

```python
import asyncio
import time


async def report():
    time.sleep(0.3)                             # довгий розрахунок


async def order(started):
    return round(time.perf_counter() - started, 1)


async def main():
    started = time.perf_counter()
    slow = asyncio.create_task(report())
    quick = asyncio.create_task(order(started))
    print("каса чекала:", await quick, "с")
    await slow


asyncio.run(main())
```

```text
каса чекала: 0.3 с
```

Каса нічого не рахувала, але чекала весь звіт: цикл подій один на всіх. У FastAPI те саме станеться з будь-яким довгим викликом усередині `async def`. Маршрут, оголошений звичайним `def`, FastAPI виконає в [окремому потоці](https://fastapi.tiangolo.com/async/), і каса оживе.

Та Ірині це не допоможе. Її запит усе одно триває хвилину, а посередині стоять браузер, проксі й платформа, і кожен має власну межу терпіння. Наприклад, Heroku обриває запит, якщо перший байт відповіді не прийшов [за 30 секунд](https://devcenter.heroku.com/articles/limits).

> 🤔 **Як думаєш:** Ірині справді потрібно тримати з'єднання відкритим, поки рахується звіт? Що їй треба отримати одразу?

## Друга спроба: фонова задача в тому самому процесі

Одразу їй потрібен лише номер: «прийнято, звіт №1». У FastAPI для цього є `BackgroundTasks`: відповідь іде одразу, а функція виконується після неї. Перевіримо, що буде, коли посеред роботи вийде оновлення. Задача триває 15 секунд, контейнер зупиняють із типовими 10 секундами на завершення.

```text
response 202
start A-17
bonuses in db: 0
```

Клієнт отримав «прийнято», робота почалася й зникла. Записів про неї немає ніде, тому ніхто й не дізнається. [Документація FastAPI](https://fastapi.tiangolo.com/tutorial/background-tasks/) радить `BackgroundTasks` для дрібниць, а для важких обчислень — інструменти на кшталт Celery.

## Рішення: черга й воркер

```mermaid
sequenceDiagram
    participant I as Ірина
    participant A as API
    participant D as PostgreSQL
    participant Q as Redis
    participant W as воркер
    I->>A: POST /reports
    A->>D: рядок reports, pending
    A->>Q: build_report(1)
    A-->>I: 202, /reports/1
    W->>Q: взяти задачу
    W->>D: done, total
    I->>A: GET /reports/1
    A->>D: прочитати стан
    A-->>I: done, 305
```

Сценарій нічого не знає про HTTP і чергу:

```py
# app/reports.py
def request_report(day: str) -> int:
    with connect() as db:                       # вихід із with робить commit
        row = db.execute("INSERT INTO reports (day) VALUES (%s) RETURNING id", (day,)).fetchone()
    return row[0]


def build_report(report_id: int) -> None:
    ...                                         # довгий розрахунок
    with connect() as db:
        db.execute("""
            UPDATE reports SET status = 'done', total = (
                SELECT coalesce(sum(amount), 0) FROM sales WHERE sales.day = reports.day)
            WHERE id = %s""", (report_id,))
```

Маршрут і задача Celery — два тонкі [вхідні адаптери](service_layer.md) до нього:

```py
# app/main.py
@app.post("/reports", status_code=202)
def create_report(data: ReportIn, response: Response):
    report_id = reports.request_report(data.day.isoformat())    # спершу рядок у базі, commit
    worker.build_report.delay(report_id)                        # потім повідомлення в чергу
    response.headers["Location"] = f"/reports/{report_id}"
    return {"id": report_id, "status": "pending"}
```

```py
# app/worker.py
@app.task(default_retry_delay=10)
def build_report(report_id: int) -> None:
    reports.build_report(report_id)
```

Три рішення тут не випадкові.

- **Спершу база, потім черга.** Навпаки воркер міг би взяти задачу раніше, ніж з'явиться рядок.
- **У повідомленні лише номер.** Дані лежать у базі, де вони свіжі й одні.
- **Стан звіту в PostgreSQL, а не в Celery.** Черга знає про повідомлення, а про звіт має знати застосунок.

Якщо процес впаде точно між базою й чергою, рядок лишиться `pending` назавжди. Від цього рятує [outbox](domain_events.md) або проста періодична задача, яка знову надсилає старі `pending`.

### Один образ, різні команди

```yaml
services:
  api:
    image: cafe-workers:dev                     # CMD з Dockerfile: fastapi run
    ports: ["127.0.0.1:8000:8000"]

  worker:
    image: cafe-workers:dev                     # той самий образ
    command: ["celery", "-A", "app.worker", "worker", "-c", "2", "-l", "warning"]
    environment: {REMAP_SIGTERM: SIGQUIT}       # м'яка зупинка, див. наступний розділ
    stop_grace_period: 30s
    mem_limit: 384m
```

База, Redis і міграція описані в повному файлі.

Запускай у теці `examples/cafe_workers` з Bash, curl і Python 3. Бери номер із відповіді. Нижче приклад для порожньої бази. На момент першої перевірки стан уже може бути `running` або `done`.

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

Ось кілька рядків з одного запуску.

```text
HTTP/1.1 202 Accepted
location: /reports/1

{"id":1,"status":"pending"}
{"id":1,"status":"pending","total":null}
{"id":1,"status":"done","total":305}
```

Код [202](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3) означає «прийнято, але ще не зроблено». Далі сторінка питає стан раз на кілька секунд. Більше звітів — більше воркерів: `docker compose up -d --scale worker=3`, і API при цьому не чіпають.

## То це вже мікросервіси?

> 🤔 **Як думаєш:** у нас п'ять контейнерів. Скільки в нас застосунків?

Один. Рахувати треба не контейнери, а те, що **випускають разом**. Джеймс Льюїс і Мартін Фаулер описують мікросервіси як малі служби, що працюють у власних процесах і [розгортаються незалежно](https://martinfowler.com/articles/microservices.html). У нас зміна таблиці `reports` зачіпає і API, і воркер, тому їх випускають однією версією.

| | Один процес | Моноліт із воркерами | Мікросервіси |
|---|---|---|---|
| Код | один | один | у кожного свій |
| База | одна | одна | у кожного своя |
| Випуск | разом | разом | окремо |
| Додати потужності одній частині | ні | так | так |
| Зміна через межу | виклик функції | виклик функції | договір і дві версії |
| Дані з двох частин | `JOIN` | `JOIN` | запит мережею або копія |

Окремої усталеної назви для середнього стовпця немає, тому кажемо просто: моноліт із кількома типами процесів. Так побудовано й великі системи. У [GitLab](https://docs.gitlab.com/development/architecture/) вебсервер Puma й обробник фонових задач Sidekiq — частини одного застосунку зі спільними PostgreSQL і Redis.

На практиці трапляються й проміжні форми. У [GeoHydroAI](https://geohydroai.org/), платформі автора цієї книги з картами затоплень і прогнозами для річок України, сайт відповідає одразу, а важку обробку даних роблять окремі процеси й служби.

Найгірший варіант посередині — **розподілений моноліт**: служб багато, а випускати їх доводиться одночасно. Він має ціну мікросервісів і не має їхньої користі.

## Коли справді ділити

Почни не з назви, а з болю, і бери найдешевший крок, який його знімає.

| Біль | Перший крок |
|---|---|
| запити повільні | винести роботу у воркер |
| довгі задачі затримують короткі | окрема черга й окремий воркер |
| воркеру потрібні важкі бібліотеки | другий образ із того самого коду, той самий випуск |
| потрібна інша машина, наприклад із GPU | той самий воркер на ній, зі своєю чергою |
| дві команди чекають на випуски одна одної | межі модулів, які перевіряють тести, а потім окремий сервіс |
| частина має інші вимоги до безпеки чи доступності | окремий сервіс із власними даними |

Лише останні два рядки ведуть до мікросервісів. Фаулер називає й [передумови](https://martinfowler.com/bliki/MicroservicePrerequisites.html): швидко створити сервер, бачити збої, швидко викочувати. Без них десять служб — це десять місць, де щось мовчки зламалося.

Ділити починають із даних, а не з мережі. Поки дві служби пишуть в одні таблиці, вони зв'язані міцніше, ніж викликом функції: [спільна база](https://microservices.io/patterns/data/shared-database.html) змушує погоджувати кожну зміну схеми. Тож спершу дай частині власні таблиці й забери `JOIN` через межу. Якщо після цього болю вже немає, далі можна не йти.

Один сервер PostgreSQL при цьому не вирок. Власні дані можна мати й на спільному сервері: [окремі таблиці, схема або база](https://microservices.io/patterns/data/database-per-service.html) для кожної служби й окрема роль, яка не бачить чужого. Спільними лишаються потужність і збій сервера, але не схема.

### Чого не доводять відомі історії

- **Amazon Prime Video** переніс інструмент моніторингу відео з багатьох хмарних функцій в один процес і [скоротив витрати на інфраструктуру більш ніж на 90%](https://web.archive.org/web/20230504060528/https://www.primevideotech.com/video-streaming/scaling-up-the-prime-video-audio-video-monitoring-service-and-reducing-costs-by-90). Це один інструмент, а не весь Prime Video. Компоненти лишилися ті самі, змінився спосіб зв'язку між ними: добрий приклад того, навіщо [порти](../foundations/clean_architecture.md).
- **Segment** звів понад 140 служб [в одну](https://www.twilio.com/en-us/blog/developers/best-practices/goodbye-microservices) і чесно назвав ціну: збій однієї частини тепер зачіпає решту.
- **Shopify** навпаки, [виніс вітрину](https://shopify.engineering/how-shopify-reduced-storefront-response-times-rewrite) магазину в окремий застосунок заради швидкості.

Усі три — великі компанії. Історій невеликих команд із вимірами ми не знайшли, тож переносити ці числа на свій проєкт не варто.

## Коли й воркер зайвий

Якщо робота триває менше секунди, зроби її в запиті. Якщо її раз на добу запускає розклад, досить `cron` і скрипта з [тим самим сценарієм](service_layer.md). Черга додає Redis, ще один процес і нові види збоїв, про які наступний розділ.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому маршрут створює рядок у базі до <code>delay()</code>, а не після?</summary>

Воркер може взяти повідомлення миттєво. Якщо рядка ще немає, `UPDATE` нічого не змінить, а звіт так і лишиться `pending`.

</details>

<details markdown="1">
<summary>API і воркер лежать у двох репозиторіях, але пишуть в одні таблиці й випускаються разом. Це мікросервіси?</summary>

Ні, це розподілений моноліт. Два репозиторії додали роботи, а незалежності не дали: зміну схеми все одно треба погоджувати.

</details>

<details markdown="1">
<summary>Під час оновлення новий API вже надсилає задачі, а працює ще старий воркер. Що треба пам'ятати?</summary>

Аргументи задачі — це договір, навіть у моноліті: у черзі можуть лежати повідомлення попередньої версії. Новий аргумент спершу додають як необов'язковий, як і стовпець у [міграції без простою](schema_evolution.md).

</details>

**Зміни одну вимогу.** Ірина хоче бачити відсоток готовності. Де його зберігати і хто його оновлює?

**Далі.** Воркер працює. Час його вбити й подивитися, [що станеться із задачею](worker_failures.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Docker: один образ](docker_image.md) · [Service Layer](service_layer.md) · [Події й outbox](domain_events.md) · [Патерни розподілених систем](distributed_and_ui.md)
- **News Hub (FastAPI):** [Мікросервіси: коли варто](https://nikoriak.dev/news_hub/10_docker_and_ci/microservices/)
- **Notes Chat App (Django):** [Фонові задачі в Django](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_tasks_full/)
- **Документація:** [Celery](https://docs.celeryq.dev/en/stable/) · [FastAPI: фонові задачі](https://fastapi.tiangolo.com/tutorial/background-tasks/) · [Docker Compose](https://docs.docker.com/compose/)
- **Додатково:** [Microservices (Lewis, Fowler)](https://martinfowler.com/articles/microservices.html) · [Don't start with a monolith (Tilkov)](https://martinfowler.com/articles/dont-start-monolith.html) · [Asynchronous Request-Reply](https://learn.microsoft.com/en-us/azure/architecture/patterns/asynchronous-request-reply)
