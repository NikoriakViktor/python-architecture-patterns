---
title: "Celery і Redis: чому задача зникла або виконалася двічі"
description: "Що обіцяє черга Celery з Redis: підтвердження, visibility timeout, вбитий воркер, зупинка контейнера й ідемпотентна задача. Досліди в Docker з виводом."
---

# Celery і Redis: чому задача зникла або виконалася двічі

У навчальній версії «Смачно» нараховують бонуси: 50 балів за замовлення. Нарахування робить воркер. Одного ранку Олена бачить 100 балів замість 50, а Тарас не отримав нічого. У журналі порожньо, код не змінювали. «Черга ж надійна», каже Анна. «Вона надійно робить те, що обіцяє», відповідає Максим. «А що саме вона обіцяє?»

Анна пересувала позначку підтвердження то вгору, то вниз.

— Підтверджу до запису — можу втратити бали. Після запису — можу видати двічі. Де безпечна мить?

> Уяви два однакові талони на одному столі. За яким номером зрозумієш, що подарунок уже видано?

— Запишу ключ нарахування разом із балами в одній транзакції. Тоді після повтору зможу підтвердити роботу без другого подарунка.

**Коротко.** Черга не знає, чи виконано роботу: вона знає лише, чи прийшло **підтвердження**. Підтвердити до роботи означає ризикувати втратою, після роботи — повтором. Третього варіанта немає, тому задачу роблять **ідемпотентною**: хай виконується двічі, а наслідок буде один.

Сторінка продовжує розділ [«Моноліт із воркерами»](monolith_workers.md). Перші приклади — модель на чистому Python, запускай їх згори донизу. Досліди з Celery 5.7 і Redis 8 запускає скрипт [`lab/run.py`](https://github.com/NikoriakViktor/python-architecture-patterns/tree/main/examples/cafe_workers/lab).

## Модель: черга з годинником

Redis віддає повідомлення воркеру, ховає його від інших і чекає на підтвердження. Не дочекався за **visibility timeout** — вважає воркера мертвим і віддає повідомлення знову.

```python
class Queue:
    def __init__(self, timeout):
        self.timeout, self.waiting, self.hidden = timeout, [], {}

    def take(self, now):
        for task, since in list(self.hidden.items()):       # прострочені повертаються в чергу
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
queue.waiting.append("бонус A-17")
print("хвилина 0, воркер 1:", queue.take(now=0))
print("хвилина 30, воркер 2:", queue.take(now=30))
print("хвилина 61, воркер 2:", queue.take(now=61))
```

```text
хвилина 0, воркер 1: бонус A-17
хвилина 30, воркер 2: None
хвилина 61, воркер 2: бонус A-17
```

> 🤔 **Як думаєш:** воркер 1 живий, просто задача довга. Як черга мала б відрізнити його від мертвого?

Ніяк. Для неї повільний воркер і мертвий виглядають однаково: обидва мовчать. У Celery з Redis цей час типово дорівнює [одній годині](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html).

## Дослід 1. Задача довша за visibility timeout

Тепер справжній Celery: два воркери, задача на 8 секунд, visibility timeout 5 секунд.

```text
03:13:14 w1 start A-17
03:13:19 w2 start A-17
03:13:22 w1 done  A-17, rows added: 1
03:13:29 w2 done  A-17, rows added: 1
bonuses in db: 2
```

Ось звідки в Олени 100 балів. Обидва воркери зробили все правильно. (Другий за журналом працював на дві секунди довше; на висновок це не впливає.)

Щоб дослід був коротким, перевірку прострочених повідомлень тут прискорено до секунди. Без цього [Kombu](https://github.com/celery/kombu/blob/v5.7.0/kombu/transport/redis.py), бібліотека всередині Celery, шукає їх приблизно раз на 100 секунд, тож повтор прийде трохи пізніше за сам ліміт.

Перший захист — домовитися про числа: **ліміт часу задачі менший за visibility timeout**. Тоді довгу задачу зупинить Celery, а не наздожене двійник.

```py
app.conf.update(
    task_soft_time_limit=100,
    task_time_limit=120,
    broker_transport_options={"visibility_timeout": 600},
)
```

Але повтор усе одно можливий: воркер нарахував бонус і впав за мить до підтвердження.

## Рішення: хай повторюється

Не намагаймося заборонити другий запуск. Зробімо так, щоб він нічого не змінив.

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
    task("A-17")                                # повторна доставка
print("наївна:", db.execute("SELECT sum(amount) FROM naive").fetchone()[0])
print("ідемпотентна:", db.execute("SELECT sum(amount) FROM bonuses").fetchone()[0])
```

```text
наївна: 100
ідемпотентна: 50
```

Правило «один бонус на замовлення» тепер тримає база, а не надія. Той самий дослід із Celery:

```text
03:13:12 w2 start A-17
03:13:17 w1 start A-17
03:13:20 w2 done  A-17, rows added: 1
03:13:25 w1 done  A-17, rows added: 0
bonuses in db: 1
```

Задача знову виконалася двічі. Бонус один.

Коли наслідок зовнішній (лист, платіж), унікального ключа в нашій базі мало. Тоді ключ передають далі: платіжні сервіси приймають [ключ ідемпотентності](https://docs.stripe.com/api/idempotent_requests) і самі відкидають повтор.

## Дослід 2. Вбити воркер посеред роботи

Тепер про Тараса, який не отримав нічого. Типово Celery підтверджує повідомлення **до** виконання. Прапорець `task_acks_late` переносить підтвердження на **після**.

> 🤔 **Як думаєш:** чи досить самого `task_acks_late`, щоб задача пережила будь-яке падіння?

Воркер Celery — це головний процес і процеси-виконавці під ним. Впасти може виконавець (йому забракло пам'яті) або весь контейнер.

| Що вбито | Налаштування | Що стало із задачею |
|---|---|---|
| процес-виконавець | типові | втрачена |
| процес-виконавець | `task_acks_late` | **теж втрачена** |
| процес-виконавець | `task_acks_late` + `task_retry_on_worker_lost` | повторена, бонус є |
| увесь контейнер | типові | втрачена |
| увесь контейнер | `task_acks_late` | чекає visibility timeout, потім повториться |

Другий рядок дивує найбільше. Головний процес живий, він бачить смерть виконавця, записує задачу як невдалу й підтверджує її. Тому потрібне друге налаштування.

Їх є два, і різниця між ними варта окремого досліду. Ось задача, яка щоразу вбиває власний процес, як задача, що не вміщується в пам'ять:

| Налаштування | Запусків за 15 секунд, перший прогін | Другий прогін |
|---|---|---|
| `task_reject_on_worker_lost` | **279** | **159** |
| `task_retry_on_worker_lost` | **4** | **4** |

Перше повертає повідомлення в чергу без кінця: воркер зайнятий лише тим, що помирає. Друге з'явилося в [Celery 5.7](https://docs.celeryq.dev/en/stable/history/whatsnew-5.7.html) і рахує спроби: перша й три повтори. Пауза між ними типово 180 секунд; у досліді її скорочено до двох через `default_retry_delay`.

## Дослід 3. Звичайне оновлення

Падіння — рідкість, а оновлення буває щодня. Задача триває 10 секунд, контейнер зупиняють одразу після її старту.

| Часу на зупинку | Налаштування | Код виходу | Що стало із задачею |
|---|---|---|---|
| 3 с | типові | 137 | **втрачена** |
| 3 с | `task_acks_late` | 137 | чекає visibility timeout |
| 20 с | `task_acks_late` | 0 | завершена |
| 8 с | + м'яка зупинка 3 с | 0 | **повернута в чергу** одразу |

Останній рядок — найкращий: воркер не встиг, але сам віддав задачу назад. Для цього потрібні дві речі: `worker_soft_shutdown_timeout` і змінна `REMAP_SIGTERM=SIGQUIT`, яка просить Celery саме так розуміти сигнал зупинки ([документація](https://docs.celeryq.dev/en/stable/userguide/workers.html)). І час на зупинку в Compose має бути більшим за м'яку зупинку.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Stop["сигнал зупинки"] --> Soft{"встигне за<br>м'яку зупинку?"}
    Soft -->|"так"| Done["завершена"]
    Soft -->|"ні"| Back["назад у чергу"]
    Back --> Next["новий воркер<br>почне спочатку"]
    Stop -.->|"часу забракло: SIGKILL"| Lost["втрачена або<br>чекає таймаут"]

    class Stop step
    class Soft decision
    class Done,Next success
    class Back warning
    class Lost error
```

«Почне спочатку» теж має ціну. Тому задачу на годину краще розбити на шістдесят по хвилині, наприклад [по одній на день даних](data_layers.md).

## Налаштування разом

```py
# app/worker.py
app.conf.update(
    task_ignore_result=True,                    # стан звіту живе в PostgreSQL
    task_acks_late=True,                        # підтвердити після роботи, а не до неї
    task_retry_on_worker_lost=True,             # процес убито: повторити, але не безкінечно
    worker_prefetch_multiplier=1,               # не набирати задач наперед
    task_soft_time_limit=100,
    task_time_limit=120,
    broker_transport_options={"visibility_timeout": 600},
    worker_soft_shutdown_timeout=20,            # разом зі змінною REMAP_SIGTERM=SIGQUIT
)
```

Числа мають стояти за зростанням: **ліміт задачі (120) < visibility timeout (600)** і **м'яка зупинка (20) < `stop_grace_period` (30)**. Вмикати пізнє підтвердження можна лише для ідемпотентних задач: воно міняє втрату на повтор.

### Redis як черга — не кеш

Кешу дозволяють викидати старі ключі, коли пам'ять закінчується. Якщо той самий Redis тримає й чергу, а політика — `allkeys-lru`, він може викинути й саму чергу. У пробному запуску з лімітом 8 МБ так зникли всі 500 задач, і застосунок не отримав жодної помилки. Для черги став `noeviction`, а для кешу краще завести [окремий Redis](https://redis.io/docs/latest/develop/reference/eviction/).

## Чи обов'язково Celery

Ні. Повтори й підтвердження є в кожної черги, відрізняються лише типові налаштування. Якщо база вже є PostgreSQL, а задач небагато, черга може жити в ній самій, наприклад із [Procrastinate](https://procrastinate.readthedocs.io/en/stable/). Тоді рядок звіту й задача створюються в одній транзакції, і Redis не потрібен. Для наявного проєкту на Celery дешевше виправити налаштування, ніж міняти бібліотеку.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому не можна просто поставити visibility timeout на добу?</summary>

Повторів стане менше, але якщо контейнер справді загине, задача чекатиме добу. Число вибирають за найдовшою задачею із запасом, а саму задачу обмежують лімітом часу.

</details>

<details markdown="1">
<summary>Задача надсилає лист. Чи врятує від другого листа рядок із унікальним ключем у базі?</summary>

Не повністю. Записати ключ до листа — можна втратити лист; після листа — можна надіслати двічі. Вибирають, що гірше, або користуються сервісом, який сам приймає ключ ідемпотентності.

</details>

<details markdown="1">
<summary>Після кожного оновлення воркер виходить із кодом 137. На що це вказує?</summary>

Його вбивають силою, бо він не встигає зупинитися. Порівняй тривалість задачі, м'яку зупинку й `stop_grace_period`. Той самий код буває й тоді, коли забракло пам'яті.

</details>

**Зміни одну вимогу.** Бонус за те саме замовлення тепер можна нарахувати вдруге, якщо клієнт доплатив. Яким має бути унікальний ключ?

**Далі.** Воркери вже вміють повторювати безпечно. На цьому стоїть [озеро даних із шарами](data_layers.md): кожен шар можна перебудувати.

<!-- links -->

## Далі за темою

- **У цій книзі:** [Моноліт із воркерами](monolith_workers.md) · [Подія, яка прийшла двічі](domain_events.md) · [Ідемпотентні інструменти агента](agent_tools.md) · [Docker: зупинка контейнера](docker_image.md)
- **Документація:** [Celery: задачі](https://docs.celeryq.dev/en/stable/userguide/tasks.html) · [Celery і Redis](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html) · [Celery: зупинка воркера](https://docs.celeryq.dev/en/stable/userguide/workers.html)
- **Додатково:** [Idempotent Consumer](https://microservices.io/patterns/communication-style/idempotent-consumer.html) · [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html)
