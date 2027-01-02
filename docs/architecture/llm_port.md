---
title: "LLM у застосунку на Python: порт, тести, перевірка відповіді"
description: "Як підключити мовну модель до застосунку на Python: порт, перевірка відповіді на межі, підставна модель у тестах і перший eval без ключа API."
---

# LLM у застосунку на Python: порт, тести, перевірка відповіді

Для вправи із Соломією Анна склала вигадані звернення за зразком давніх повідомлень у підтримку «Смачно»: «де моє A-17?», «передумав, не треба». Ірина хоче, щоб програма сама розбирала, чого людина хоче. Анна за вечір підключає мовну модель, і демо працює. Наступного дня те саме повідомлення дає три різні результати. «Ти викликаєш щось, чого не контролюєш», каже Максим. «Що ти робиш з усім іншим, чого не контролюєш?»

Анна тричі прочитала те саме звернення.

— Я можу вимагати точну фразу, але клієнтка має право написати «передумала». Як перевіряти правило, якщо навіть вхід щоразу інший?

> Поклади поруч три відповіді моделі. Яке одне рішення мусить залишитися за програмою, навіть якщо модель вгадала намір?

— Модель запропонує намір. Право скасувати перевірить наш код. У тесті підставлю по черзі правильну, хибну й незрозумілу відповіді.

**Коротко.** Мовна модель — така сама зовнішня залежність, як база чи Telegram, тільки ще й недетермінована. Її ховають за портом, її відповідь перевіряють на межі, а рішення лишають коду.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу. Вони працюють без ключа API й без мережі.

## Наївна спроба: виклик моделі посеред сценарію

Щоб приклад запускався без мережі, замість справжнього виклику тут функція з трьома відповідями. Усі три типові для моделі, якій не задали схему.

```python
import json

REPLIES = iter([
    '{"intent": "status", "order_ref": "A-17"}',
    'Звісно! Ось результат:\n{"intent": "status", "order_ref": "A-17"}',
    '{"intent": "refund_approved", "order_ref": "A-71"}',
])


def call_model(prompt):                         # у житті тут запит у мережу
    return next(REPLIES)


def handle_message(text):
    reply = call_model("Визнач намір клієнта і номер замовлення. Відповідай JSON.\n" + text)
    data = json.loads(reply)
    return f"{data['intent']} → {data['order_ref']}"


for attempt in range(3):
    try:
        print(handle_message("Де моє замовлення A-17?"))
    except json.JSONDecodeError as error:
        print("JSONDecodeError:", error)
```

```text
status → A-17
JSONDecodeError: Expecting value: line 1 column 1 (char 0)
refund_approved → A-71
```

Одне повідомлення, три результати:

1. Правильний.
2. Модель додала ввічливе речення, і `json.loads` упав.
3. Найгірший: JSON правильний, а зміст ні. Такого наміру в нас немає, такого замовлення теж, але програма повірила.

І ще одне: тест цієї функції ходить у мережу, коштує грошей і сьогодні зелений, а завтра червоний.

> 🤔 **Як думаєш:** у розділі про [Composition Root](composition_root.md) Telegram сховали за портом `Notifier`. Що тут є «адаптером», а що «портом»? І хто має вирішувати, чи існує замовлення A-71: модель чи програма?

## Рішення: порт, дані на межі й перевірка

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Text["повідомлення клієнта"] --> Service["route_message<br>сценарій"]
    Service -->|"classify(text)"| Port["Classifier<br>порт"]
    Port --> Real["адаптер моделі"]
    Port --> Fake["ScriptedClassifier<br>для тестів"]
    Real -->|"текст відповіді"| Parse["parse_ticket<br>перевірка на межі"]
    Parse -->|"Ticket"| Service
    Service --> Rules["правила в коді:<br>чи існує замовлення"]

    class Text,Real,Fake step
    class Service warning
    class Port,Parse decision
    class Rules success
```

Спершу дані. Модель повертає текст, а сценарію потрібен об'єкт із відомими значеннями. Між ними стоїть одна функція, яка або будує `Ticket`, або чесно каже, що не вийшло.

```python
from dataclasses import dataclass
from enum import Enum
from typing import Protocol


class Intent(Enum):                             # закритий перелік: іншого наміру не буває
    STATUS = "status"
    CANCEL = "cancel"
    COMPLAINT = "complaint"
    OTHER = "other"


@dataclass(frozen=True)
class Ticket:                                   # дані на межі, не об'єкт предметної області
    intent: Intent
    order_ref: str | None


class BadModelOutput(Exception):
    pass


def parse_ticket(reply: str) -> Ticket:
    try:
        data = json.loads(reply)
        return Ticket(Intent(data["intent"]), data.get("order_ref"))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise BadModelOutput(f"{type(error).__name__}: {error}") from error


class Classifier(Protocol):                     # порт
    def classify(self, text: str) -> Ticket: ...


class ScriptedClassifier:                       # підставна модель: відповідає за сценарієм
    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = []

    def classify(self, text):
        self.calls.append(text)
        return parse_ticket(self.replies.pop(0))
```

Тепер сценарій. Він знає лише порт, а все, що стосується замовлень, перевіряє сам.

```python
ORDERS = {"A-17": "готується"}


def route_message(text, classifier: Classifier, orders):
    try:
        ticket = classifier.classify(text)
    except BadModelOutput as error:
        return f"до людини ({error})"
    if ticket.intent is Intent.OTHER or ticket.order_ref is None:
        return "до людини"
    if ticket.order_ref not in orders:          # модель пропонує, код перевіряє
        return f"до людини (замовлення {ticket.order_ref} не існує)"
    if ticket.intent is Intent.STATUS:
        return f"{ticket.order_ref}: {orders[ticket.order_ref]}"
    return f"{ticket.intent.value}: передано сервісу для {ticket.order_ref}"


model = ScriptedClassifier(
    '{"intent": "status", "order_ref": "A-17"}',
    'Звісно! Ось результат:\n{"intent": "status", "order_ref": "A-17"}',
    '{"intent": "refund_approved", "order_ref": "A-71"}',
    '{"intent": "cancel", "order_ref": "A-71"}',
)
for attempt in range(4):
    print(route_message("Де моє замовлення A-17?", model, ORDERS))
```

```text
A-17: готується
до людини (JSONDecodeError: Expecting value: line 1 column 1 (char 0))
до людини (ValueError: 'refund_approved' is not a valid Intent)
до людини (замовлення A-71 не існує)
```

Ті самі погані відповіді, але жодна не пройшла далі межі. Вигаданий намір відсіяв `Intent`, вигадане замовлення відсіяв словник `orders`. У кожному сумнівному випадку повідомлення йде до людини: це нудно, зате безпечно.

## Тест без мережі

```python
fake = ScriptedClassifier('{"intent": "cancel", "order_ref": "A-17"}')
assert route_message("Скасуйте A-17", fake, ORDERS) == "cancel: передано сервісу для A-17"
assert fake.calls == ["Скасуйте A-17"]
print("ok")
```

```text
ok
```

Тест швидкий, безплатний і щоразу дає той самий результат.

> 🤔 **Як думаєш:** цей тест зелений. Чи каже він щось про те, як добре справжня модель розуміє клієнтів?

Ні. Відповідь моделі ми написали самі. Тест перевіряє **наш код навколо моделі**: розбір, правила, маршрути. Чи добрі самі відповіді, перевіряє інший інструмент.

## Eval: виміряй, перш ніж платити

**Eval** — це набір справжніх прикладів із правильними відповідями й число: скільки з них класифікатор розібрав правильно. Порт дає тут несподівану користь: за ним може стояти не лише модель. Спершу поміряймо найдешевший варіант, кілька `if` за ключовими словами.

```python
class KeywordClassifier:                        # третій адаптер: без моделі взагалі
    def classify(self, text):
        words = {word.strip("?,.!").lower() for word in text.split()}
        ref = next((word.strip("?,.!") for word in text.split() if word.startswith("A-")), None)
        if words & {"скасуйте", "скасувати"}:
            return Ticket(Intent.CANCEL, ref)
        if words & {"де", "коли"}:
            return Ticket(Intent.STATUS, ref)
        return Ticket(Intent.OTHER, ref)


CASES = [                                       # справжні повідомлення з журналу підтримки
    ("Де моє замовлення A-17?", Intent.STATUS),
    ("Скасуйте A-17, будь ласка", Intent.CANCEL),
    ("A-17 їде вже годину, це нормально?", Intent.STATUS),
    ("Передумав, A-17 не треба", Intent.CANCEL),
    ("Суп у A-17 холодний!", Intent.COMPLAINT),
]


def evaluate(classifier, cases):
    failed = [text for text, expected in cases if classifier.classify(text).intent is not expected]
    return len(cases) - len(failed), failed


passed, failed = evaluate(KeywordClassifier(), CASES)
print(f"{passed}/{len(CASES)}")
for text in failed:
    print("  ✗", text)
```

```text
2/5
  ✗ A-17 їде вже годину, це нормально?
  ✗ Передумав, A-17 не треба
  ✗ Суп у A-17 холодний!
```

Тепер є число, яке модель має перевершити, і список повідомлень, на яких прості правила ламаються. Якби результат був 5 із 5, модель була б не потрібна. Ту саму функцію `evaluate` потім запускають зі справжнім адаптером: це вже коштує грошей, тому її запускають не на кожен коміт, а перед зміною промпту чи моделі.

| | Тест | Eval |
|---|---|---|
| Що перевіряє | наш код навколо моделі | якість відповідей моделі |
| Модель | підставна | справжня |
| Результат | пройшов або ні | частка: 4 з 5, 92% |
| Коли запускати | на кожен коміт | перед зміною промпту чи моделі |
| Звідки приклади | пишемо самі | зі справжніх повідомлень і справжніх помилок |

## Справжній адаптер

Цей блок потребує ключа API, тому тут його не запущено й виводу немає. Він показує, що в програмі змінюється лише один клас. Приклад написано для [Anthropic SDK](https://platform.claude.com/docs/en/build-with-claude/structured-outputs); з іншим постачальником зміниться тільки тіло методу.

Встанови `anthropic`. У змінних середовища `ANTHROPIC_API_KEY` і `ANTHROPIC_MODEL` задай ключ і назву доступної тобі моделі. Сервіс може стягувати плату за запити.

```py
import os
from typing import Literal

import anthropic
import pydantic


class TicketSchema(pydantic.BaseModel):         # схема для моделі
    intent: Literal["status", "cancel", "complaint", "other"]
    order_ref: str | None


class ClaudeClassifier:
    def __init__(self, client: anthropic.Anthropic, model: str):
        self.client, self.model = client, model

    def classify(self, text: str) -> Ticket:
        try:
            response = self.client.messages.parse(
                model=self.model,
                max_tokens=16000,
                system="Визнач намір клієнта кафе і номер замовлення, якщо він є.",
                messages=[{"role": "user", "content": text}],
                output_format=TicketSchema,
            )
        except pydantic.ValidationError as error:
            raise BadModelOutput(str(error)) from error
        if response.stop_reason != "end_turn":  # обрізано, відмова тощо
            raise BadModelOutput(f"stop_reason={response.stop_reason}")
        result = response.parsed_output
        return Ticket(Intent(result.intent), result.order_ref)


# bootstrap.py: єдине місце, що знає про постачальника
classifier = ClaudeClassifier(anthropic.Anthropic(), model=os.environ["ANTHROPIC_MODEL"])
```

Три речі, які варто помітити:

- **Схема гарантує форму, а не правду.** Модель поверне один із чотирьох намірів, але ніхто не обіцяє, що це правильний намір і що замовлення існує. Перевірка в `route_message` лишається.
- **`stop_reason` перевіряють до того, як читати результат.** Відповідь може бути обрізана або модель може відмовитися.
- **Назва моделі живе в `bootstrap`.** Моделі змінюються щокілька місяців; актуальний перелік дивись у [документації](https://platform.claude.com/docs/en/about-claude/models/overview).

## Що лишається в коді

| Питання | Хто відповідає |
|---|---|
| Чого хоче людина в цьому тексті? | модель |
| Чи існує таке замовлення? | репозиторій |
| Чи можна його скасувати? | `Order.cancel()`, як у розділі про [Service Layer](service_layer.md) |
| Скільки грошей повернути? | код, ніколи не модель |
| Як сформулювати відповідь клієнту? | модель, із фактами від коду |

Цю межу можна назвати «детерміноване ядро, модель в оболонці». Це наша назва, за аналогією з «функціональне ядро, імперативна оболонка» з [огляду частини](index.md): правила й гроші в ядрі, а модель тлумачить текст на вході й формулює його на виході.

## Коли це зайве

- Одноразовий скрипт, який раз розбирає сто відгуків. Виклич модель напряму й переглянь результат очима.
- Задачу розв'язують кілька `if`. Eval вище якраз показує, чи це так.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому <code>Ticket</code> названо «даними на межі», а не об'єктом предметної області?</summary>

Його зміст запропонувала модель, і йому ще не можна вірити. Об'єкт предметної області, як-от `Order`, з'являється лише після того, як код знайшов замовлення в базі й перевірив правила.

</details>

<details markdown="1">
<summary>Навіщо <code>ScriptedClassifier</code> запам'ятовує <code>calls</code>?</summary>

Щоб тест міг перевірити, що саме сценарій надіслав моделі. Наприклад, що туди не потрапили телефон чи адреса клієнта.

</details>

<details markdown="1">
<summary>Eval зі справжньою моделлю показав 4 із 5. Наступного запуску 5 із 5, хоча нічого не змінювали. Що робити?</summary>

Модель недетермінована, тож одного запуску мало. Збільш набір прикладів і запускай кожен кілька разів: тоді видно, що є шумом, а що зміною.

</details>

**Зміни одну вимогу.** Ірина хоче новий намір: «змінити адресу». Які рядки зміняться, і що з eval покаже, чи стало краще?

**Далі.** Тут модель лише тлумачила текст, а кроки вибирав код. Що буде, коли наступний крок обирає сама модель, показує [цикл агента](agent_loop.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Цикл агента: модель, інструменти й ліміти](agent_loop.md) · [Composition Root](composition_root.md) · [Repository: база за портом](repository.md)
- **Документація:** [Structured outputs (Claude API)](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Pydantic](https://docs.pydantic.dev/latest/) · [тестування в Pydantic AI](https://ai.pydantic.dev/testing/)
- **Додатково:** [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) · [LLM Evals FAQ (Hamel Husain, Shreya Shankar)](https://hamel.dev/blog/posts/evals-faq/)
