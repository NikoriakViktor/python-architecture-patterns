---
title: "Патерн Інтерпретатор (Interpreter) на Python: мова правил"
description: "Патерн Інтерпретатор (Interpreter) на Python: маленька мова правил, дерево виразів і обчислення без eval. Приклад і UML."
---

# Патерн Інтерпретатор (Interpreter) на Python: мова правил

**Коротко.** Інтерпретатор описує маленьку мову класами: кожне правило – це вузол дерева з методом `evaluate`. Так умови акцій можна писати текстом і не випускати нову версію програми. Для великої граматики бери готовий парсер, а не цей патерн.

Щотижня Ірина вигадує нову акцію: «уночі, якщо сума понад 500», «уночі для vip». Щоразу Анна дописує функцію й викочує нову версію.

```python
def promo_1(order):
    return order["ніч"] and order["сума"] > 500


def promo_2(order):
    return order["ніч"] and order["vip"]


# третю Ірина попросила в п'ятницю ввечері
PROMOS = [promo_1, promo_2]
order = {"ніч": True, "сума": 620, "vip": False}
print([promo(order) for promo in PROMOS])
```

```text
[True, False]
```

> 🤔 **Як думаєш:** функції працюють, але пише їх лише програміст. Ірина вже вміє сказати правило словами. З яких цеглинок складено всі її акції?

Їх небагато: порівняння, «і», «або». Якщо дати кожній цеглинці свій клас, правило стане **даними**, які Ірина вводить у формі, а програма обчислює.

## Правило як дерево

Дерево виразу `ніч і (сума > 500 або vip)`:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    A["And"] --> N["Var ніч"]
    A --> O["Or"]
    O --> G["Greater"]
    O --> V["Var vip"]
    G --> S["Var сума"]
    G --> C["Const 500"]

    class A,O,G decision
    class N,V,S,C success
```

```python
class Var:
    def __init__(self, name):
        self.name = name

    def evaluate(self, ctx):
        return ctx[self.name]


class Const:
    def __init__(self, value):
        self.value = value

    def evaluate(self, ctx):
        return self.value


class Greater:
    def __init__(self, left, right):
        self.left, self.right = left, right

    def evaluate(self, ctx):
        return self.left.evaluate(ctx) > self.right.evaluate(ctx)


class And:
    def __init__(self, *parts):
        self.parts = parts

    def evaluate(self, ctx):
        return all(p.evaluate(ctx) for p in self.parts)


class Or:
    def __init__(self, *parts):
        self.parts = parts

    def evaluate(self, ctx):
        return any(p.evaluate(ctx) for p in self.parts)


def parse(text):                          # крихітний парсер: «a і b», «a або b», «x > n»
    if " і " in text:
        return And(*(parse(p) for p in text.split(" і ")))
    if " або " in text:
        return Or(*(parse(p) for p in text.split(" або ")))
    if " > " in text:
        left, right = text.split(" > ")
        return Greater(Var(left), Const(int(right)))
    return Var(text)


rule = parse("ніч і сума > 500 або vip")  # тут, на відміну від Python, «або» зв'язує сильніше: ніч і (сума>500 або vip)
for ctx in ({"ніч": True, "сума": 620, "vip": False},
            {"ніч": True, "сума": 200, "vip": True},
            {"ніч": False, "сума": 900, "vip": True}):
    print(ctx, "→", rule.evaluate(ctx))
```

> 🤔 **Як думаєш:** сума лише 200, але клієнт має статус vip, і зараз ніч. Чи спрацює акція?

```text
{'ніч': True, 'сума': 620, 'vip': False} → True
{'ніч': True, 'сума': 200, 'vip': True} → True
{'ніч': False, 'сума': 900, 'vip': True} → False
```

<details markdown="1">
<summary>Перевір себе</summary>

Так. У дужках `або`, тож вистачає vip, а ніч теж справджується.

</details>

Класи, що описують і обчислюють маленьку мову, звуться **інтерпретатором**. Це той самий [компонувальник](../structural/composite.md), лише замість ціни вузли повертають правду або неправду.

## Інтерпретатор: ролі й схема

| Картка | |
|---|---|
| **Намір** | Описати граматику маленької мови класами й обчислювати речення цієї мови, обходячи дерево |
| **Задача в «Смачно + Таксі»** | Маркетологи пишуть умови промоакцій самі: `ніч і (сума > 500 або vip)`. Не хочемо міняти код на кожну акцію |
| **Учасники** | `Expression` (інтерфейс `evaluate(context)`); `TerminalExpression` (лист: змінна чи число); `NonterminalExpression` (`And`, `Or`, `Greater` — містять інші вирази); `Context` (значення змінних) |
| **Коли брати** | маленька стабільна мова: правила знижок, фільтри пошуку, формули в таблицях, запити |
| **Коли не брати** | граматика велика — бери парсер-генератор (`lark`) чи готову мову (JSON-правила, SQL) |
| **Пітонічно** | модуль `ast` уже робить це для Python; дерево виразів — це Composite з методом `evaluate` |
| **Шар** | сутності (правила) |

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Expression {
        <<interface>>
        +evaluate(context)
    }
    class TerminalExpression {
        +evaluate(context)
    }
    class NonterminalExpression {
        -list~Expression~ parts
        +evaluate(context)
    }
    Client ..> Context
    Client --> Expression
    Expression <|.. TerminalExpression
    Expression <|.. NonterminalExpression
    NonterminalExpression o-- Expression
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Що дав би для третього клієнта звичайний Python: <code>night and total > 500 or vip</code>?</summary>

`True`. У Python `and` зв'язує сильніше, тож vip вистачило б і вдень. Наша мова має інші правила, і про це треба сказати маркетологам.

</details>

<details markdown="1">
<summary>Маркетолог помилився в назві змінної. Коли це стане видно?</summary>

Аж під час обчислення: `ctx[self.name]` кине `KeyError`. Краще перевіряти назви одразу в `parse`.

</details>

<details markdown="1">
<summary>Чому б просто не викликати <code>eval</code>?</summary>

`eval` виконає будь-який код Python, який хтось упише в правило. Наше дерево вміє лише порівняння, «і» та «або».

</details>

**Зміни одну вимогу.** Ірина хоче умову «не vip». Який один клас додати, і що змінити в `parse`?

**Далі.** Дерево обходять рекурсією. А як обійти будь-яку колекцію, не знаючи її будови: [ітератор](iterator.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Компонувальник (Composite) на Python: дерево об'єктів](../structural/composite.md) · [Патерн Відвідувач (Visitor) на Python і singledispatch](visitor.md)
- **Python Fundamentals:** [Рекурсія, «розділяй і володарюй», перебір з поверненням](https://nikoriak.dev/python-fundamentals/03_functions/10_recursion/)
- **Документація Python:** [`ast`](https://docs.python.org/3/library/ast.html)
