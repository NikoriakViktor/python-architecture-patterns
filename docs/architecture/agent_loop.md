---
title: "Як створити AI-агента на Python без фреймворка"
description: "Як створити AI-агента на Python без фреймворка: цикл на сорок рядків, інструменти, ліміт кроків, помилки як дані, пауза для людини."
---

# Як створити AI-агента на Python без фреймворка

Під час тесту бот підтримки «Смачно» відповів уявній клієнтці: «Повернення 155 грн оформлено». Олена чекає на гроші третій день. Анна дивиться в базу: жодного повернення немає. «Бот не збрехав навмисно», каже вона. «Він і не міг нічого зробити», відповідає Максим. «Він уміє лише писати текст. Хто мав натиснути кнопку?»

Анна шукала в розмові номер операції. Були тільки сума й обіцянка.

— Дати боту кнопку? Тоді як відрізнити прохання її натиснути від підтвердження, що гроші повернулися?

> Пригадай номер квитанції. Хто може видати його після реальної операції?

— Тільки сервіс. Дочекаюся підтвердження людини, передам запит і звірю результат. Якщо відповідь загубиться, позначу результат невідомим.

**Коротко.** Агент — це модель, яка викликає інструменти в циклі заради мети. За визначенням Саймона Віллісона: «An LLM agent runs tools in a loop to achieve a goal» ([джерело](https://simonwillison.net/2025/Sep/18/agents/)). Сама модель нічого не виконує: вона повертає прохання, а виконує його твій код. Тому цикл, ліміти й права — це звичайна програма, яку пишеш ти.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу. Замість справжньої моделі тут підставна, яка відповідає за сценарієм, тож ключ API не потрібен. Як сховати модель за портом, пояснює [попередній розділ](llm_port.md).

## Наївна спроба: модель «робить» текстом

```python
refunds = []


def scripted(*replies):                         # підставна модель: видає відповіді по черзі
    replies = list(replies)
    return lambda history: replies.pop(0)


def support_bot(model, text):
    return model([("user", text)])              # один виклик, відповідь одразу клієнту


model = scripted("Перепрошую за холодний суп! Повернення 155 грн оформлено.")
print(support_bot(model, "Суп у A-17 холодний, поверніть гроші"))
print("повернень у базі:", len(refunds))
```

```text
Перепрошую за холодний суп! Повернення 155 грн оформлено.
повернень у базі: 0
```

Текст переконливий, а в базі нуль. Модель не має рук: вона продовжує текст, і «оформлено» для неї просто правдоподібне слово.

> 🤔 **Як думаєш:** що модель має повернути замість речення, щоб програма могла справді щось зробити? І що програма має повернути моделі після цього?

## Цикл: прохання, виконання, результат

Модель відповідає одним із двох способів: текстом для людини або **проханням викликати інструмент**. Інструмент — це звичайна функція. Програма виконує її, дописує результат в історію і питає модель знову.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    User["повідомлення клієнта"] --> Ask["запитати модель"]
    Ask --> Kind{"що повернула?"}
    Kind -->|"текст"| Done["відповідь клієнту"]
    Kind -->|"прохання про інструмент"| Limit{"ліміт кроків?"}
    Limit -->|"вичерпано"| Stop["зупинка, до людини"]
    Limit -->|"ще є"| Run["код виконує інструмент"]
    Run -->|"результат в історію"| Ask

    class User,Ask,Run step
    class Kind,Limit decision
    class Done success
    class Stop error
```

```python
from dataclasses import dataclass


@dataclass
class ToolCall:                                 # прохання моделі: назва й аргументи
    name: str
    args: dict


class StepLimit(Exception):
    pass


def run_agent(model, tools, history, max_steps=5):
    for step in range(max_steps):
        reply = model(history)
        if not isinstance(reply, ToolCall):
            history.append(("assistant", reply))
            return reply                        # текст: агент закінчив
        history.append(("call", reply.name, reply.args))
        if reply.name not in tools:
            result = f"error: немає інструмента {reply.name}"
        else:
            try:
                result = tools[reply.name](**reply.args)
            except Exception as error:          # помилка стає даними для моделі
                result = f"error: {error}"
        history.append(("result", reply.name, result))
    raise StepLimit(f"зупинено після {max_steps} кроків")


ORDERS = {"A-17": {"status": "доставлено", "total": 155}}


def order_status(ref):
    if ref not in ORDERS:
        raise LookupError(f"немає замовлення {ref}")
    return ORDERS[ref]["status"]


TOOLS = {"order_status": order_status}

model = scripted(ToolCall("order_status", {"ref": "A-17"}),
                 "Замовлення A-17 уже доставлено.")
history = [("user", "Де моє A-17?")]
print(run_agent(model, TOOLS, history))
for entry in history:
    print("  ", entry)
```

```text
Замовлення A-17 уже доставлено.
   ('user', 'Де моє A-17?')
   ('call', 'order_status', {'ref': 'A-17'})
   ('result', 'order_status', 'доставлено')
   ('assistant', 'Замовлення A-17 уже доставлено.')
```

Статус узято з `ORDERS`, а не вигадано. Модель лише вирішила, *що* спитати, і сформулювала відповідь. Документація Claude описує той самий поділ: «The model never runs anything on its own» ([джерело](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works)).

## Три речі, які підуть не так

> 🤔 **Як думаєш:** модель просить інструмент, якого не існує. Потім питає про замовлення, якого немає. Потім зациклюється й питає те саме знову і знову. У якому з трьох випадків програма має впасти?

```python
model = scripted(ToolCall("delete_all_orders", {}),
                 ToolCall("order_status", {"ref": "A-71"}),
                 "Не знаходжу замовлення A-71. Перевірте, будь ласка, номер.")
history = [("user", "Де моє A-71?")]
print(run_agent(model, TOOLS, history))
for entry in history[1:-1]:
    print("  ", entry)

calls = []
stuck = lambda history: calls.append(1) or ToolCall("order_status", {"ref": "A-17"})
try:
    run_agent(stuck, TOOLS, [("user", "Де моє A-17?")])
except StepLimit as error:
    print("StepLimit:", error, "| викликів моделі:", len(calls))
```

```text
Не знаходжу замовлення A-71. Перевірте, будь ласка, номер.
   ('call', 'delete_all_orders', {})
   ('result', 'delete_all_orders', 'error: немає інструмента delete_all_orders')
   ('call', 'order_status', {'ref': 'A-71'})
   ('result', 'order_status', 'error: немає замовлення A-71')
StepLimit: зупинено після 5 кроків | викликів моделі: 5
```

Лише в третьому. Вигаданий інструмент і неіснуюче замовлення — це звичайні помилки, і модель може на них зреагувати, якщо побачить їх текст. А от цикл без кінця модель сама не зупинить: кожен виклик коштує грошей, тож межу ставить код.

Умови зупинки, які варто мати в кожному циклі:

| Умова | Навіщо |
|---|---|
| модель повернула текст | звичайне завершення |
| ліміт кроків | проти зациклення |
| бюджет токенів чи грошей | довгий запуск не має коштувати скільки завгодно |
| модель відмовилась або відповідь обрізано | інакше програма прочитає пів відповіді |
| потрібне рішення людини | дії, які не можна скасувати |

Бібліотеки мають різні типові ліміти, і в деяких ліміту немає взагалі. Тому задавай його явно.

## Пауза для людини, яка переживає перезапуск

Повернення грошей не можна скасувати, тож Ірина хоче підтверджувати кожне. Модель просить `refund`, цикл зупиняється й чекає. Чекати, можливо, доведеться до ранку, а сервер за цей час перезапустять.

> 🤔 **Як думаєш:** що саме треба зберегти, щоб після перезапуску агент продовжив із того самого місця?

```python
import json

NEEDS_APPROVAL = {"refund"}


def refund(ref):
    refunds.append((ref, ORDERS[ref]["total"]))
    return f"повернено {ORDERS[ref]['total']} грн"


TOOLS["refund"] = refund


def run_with_approval(model, tools, history, approved=False, max_steps=5):
    for step in range(max_steps):
        last = history[-1]
        if last[0] == "call":                   # в історії є прохання без результату
            name, args = last[1], last[2]
            if name in NEEDS_APPROVAL and not approved:
                return "чекає на людину"
            history.append(("result", name, tools[name](**args)))
            approved = False
            continue
        reply = model(history)
        if not isinstance(reply, ToolCall):
            history.append(("assistant", reply))
            return reply
        history.append(("call", reply.name, reply.args))
    raise StepLimit(f"зупинено після {max_steps} кроків")


history = [("user", "Суп у A-17 холодний, поверніть гроші")]
print(run_with_approval(scripted(ToolCall("refund", {"ref": "A-17"})), TOOLS, history))
print("повернень:", len(refunds))

saved = json.dumps(history, ensure_ascii=False)             # у базу; сервер перезапускається
print(saved)

history = [tuple(entry) for entry in json.loads(saved)]     # ранок: Ірина натиснула «Підтвердити»
model = scripted("Перепрошую за суп! Повернення 155 грн оформлено.")
print(run_with_approval(model, TOOLS, history, approved=True))
print("повернень:", refunds)
```

```text
чекає на людину
повернень: 0
[["user", "Суп у A-17 холодний, поверніть гроші"], ["call", "refund", {"ref": "A-17"}]]
Перепрошую за суп! Повернення 155 грн оформлено.
повернень: [('A-17', 155)]
```

Останнє речення таке саме, як у наївній версії, але тепер за ним стоїть запис у базі. Увесь стан агента — це список подій. Його можна покласти в базу, прочитати в іншому процесі й продовжити: об'єкт моделі зранку був уже інший. У розділі про [події](domain_events.md) записана подія переживала збій; тут зі списку подій відновлюють увесь стан. Такий прийом називають [event sourcing](https://martinfowler.com/eaaDev/EventSourcing.html).

Тут лишилася діра, і вона важлива: якщо сервер упаде *після* повернення грошей, але *до* запису результату в історію, після перезапуску цикл поверне гроші вдруге. Закриває її ідемпотентний інструмент, і це тема [наступного розділу](agent_tools.md).

## Справжня модель: той самий цикл

Цей блок потребує ключа API, тому тут його не запущено. Це скорочений цикл із [документації Claude](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview). Порівняй його з `run_agent`: `stop_reason == "tool_use"` відповідає нашій перевірці `isinstance(reply, ToolCall)`.

Встанови `anthropic`. У змінних середовища `ANTHROPIC_API_KEY` і `ANTHROPIC_MODEL` задай ключ і назву доступної тобі моделі. Сервіс може стягувати плату за запити.

```py
import os
import anthropic

client = anthropic.Anthropic()
tools = [{
    "name": "order_status",
    "description": "Повертає статус замовлення кафе за його номером, наприклад A-17.",
    "input_schema": {"type": "object", "properties": {"ref": {"type": "string"}}, "required": ["ref"]},
}]
messages = [{"role": "user", "content": "Де моє A-17?"}]

for step in range(5):                                       # ліміт кроків
    response = client.messages.create(model=os.environ["ANTHROPIC_MODEL"], max_tokens=16000, tools=tools, messages=messages)
    if response.stop_reason == "end_turn":
        print("".join(b.text for b in response.content if b.type == "text"))
        break
    if response.stop_reason != "tool_use":                  # обрізано, відмова: нічого не виконуємо
        raise RuntimeError(f"stopped early: {response.stop_reason}")
    messages.append({"role": "assistant", "content": response.content})
    results = []
    for block in response.content:
        if block.type == "tool_use":
            try:
                if block.name != "order_status":
                    raise ValueError(f"Unknown tool: {block.name}")
                content, failed = order_status(**block.input), False
            except Exception as error:
                content, failed = str(error), True
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": content, "is_error": failed})
    messages.append({"role": "user", "content": results})   # усі результати одним повідомленням
else:
    raise StepLimit("зупинено після 5 кроків")
```

## Агент чи звичайна функція?

Цикл потрібен не завжди. Стаття Anthropic [«Building effective agents»](https://www.anthropic.com/engineering/building-effective-agents) розрізняє два види систем: **workflows**, де «LLMs and tools are orchestrated through predefined code paths», і **agents**, де моделі «dynamically direct their own processes and tool usage». І радить шукати найпростіше рішення: «finding the simplest solution possible, and only increasing complexity when needed».

| Ситуація | Що взяти |
|---|---|
| кроки відомі наперед: розібрати намір, знайти замовлення, відповісти | звичайна функція з одним-двома викликами моделі, як у [попередньому розділі](llm_port.md) |
| кроків наперед не знаєш: «з'ясуй, чому замовлення запізнилося» | цикл з інструментами |
| помилка дорога й непомітна | функція; або цикл із паузою для людини |

Статтю можна прочитати й очима цієї книги. Це наше зіставлення, не твердження авторів: послідовні виклики моделі схожі на [Pipeline](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_04_pipeline/), вибір гілки за наміром на [Strategy](../behavioral/strategy.md), а модель, що роздає завдання помічникам, на [Mediator](../behavioral/mediator.md).

**Один агент чи кілька?** Починай з одного. Кілька агентів витрачають у рази більше токенів, а докази їхньої переваги — це внутрішні вимірювання компаній на власних задачах. Anthropic у [розборі своєї дослідницької системи](https://www.anthropic.com/engineering/multi-agent-research-system) сама пояснює більшу частину результату кількістю витрачених токенів. Незалежного відтворюваного порівняння ми не знайшли.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому помилку інструмента повертають моделі текстом, а не кидають винятком далі?</summary>

Модель часто може виправитися сама: спитати інший номер чи перепросити. Виняток обірвав би розмову. Винятком лишається те, що модель виправити не може: вичерпаний ліміт.

</details>

<details markdown="1">
<summary>Де в <code>run_with_approval</code> записано, що повернення потребує підтвердження: у промпті чи в коді?</summary>

У коді, у множині `NEEDS_APPROVAL`. Прохання в промпті модель може проігнорувати або клієнт може її переконати. Перевірку в коді не переконаєш.

</details>

<details markdown="1">
<summary>Історія зберігається як JSON. Що з цього випливає для результатів інструментів?</summary>

Вони мають бути простими даними: рядки, числа, словники. Об'єкт `Order` чи з'єднання з базою в історію не покладеш, і це добре: модель однаково бачить лише текст.

</details>

**Зміни одну вимогу.** Повернення до 100 грн Ірина дозволяє без підтвердження. Де з'явиться ця умова, і чи дізнається про неї модель?

**Далі.** Цикл готовий, але він виконає будь-яке прохання, навіть чуже й повторне. Хто має право просити й що буде від повтору, вирішують [інструменти](agent_tools.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [LLM за портом](llm_port.md) · [Інструменти агента: вхід, права, ідемпотентність](agent_tools.md) · [Події предметної області](domain_events.md) · [Команда (Command)](../behavioral/command.md) · [Стан (State)](../behavioral/state.md)
- **Документація:** [How tool use works (Claude API)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works) · [Tool use overview](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
- **Додатково:** [Building effective agents (Anthropic)](https://www.anthropic.com/engineering/building-effective-agents) · [12-Factor Agents](https://github.com/humanlayer/12-factor-agents) · [Simon Willison: agents](https://simonwillison.net/2025/Sep/18/agents/)
