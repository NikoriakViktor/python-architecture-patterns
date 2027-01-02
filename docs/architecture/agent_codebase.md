---
title: "AGENTS.md і import-linter: архітектура для AI-агентів"
description: "Агент написав робочий код і зламав шари. Як перенести правила архітектури з README у тест структури та import-linter і що писати в AGENTS.md."
---

# AGENTS.md і import-linter: архітектура для AI-агентів

У навчальному репозиторії Анна доручає агентові завдання: «після оплати надішли повідомлення в Telegram». За хвилину код готовий, тести зелені. Максим відкриває зміну і бачить у першому рядку `domain/order.py` імпорт адаптера Telegram. «У README ж написано, що домен не знає про адаптери», каже Анна. «Написано», погоджується Максим. «А хто це перевіряє?»

Анна поклала поруч зелений звіт і відкритий файл.

— Повідомлення надійшло, усі тести зелені. Чому я не можу прийняти зміну? Який саме тест мав упасти?

> Уяви, що Telegram завтра зникне. Який файл не повинен навіть помітити його відсутності?

— Доменний модуль. Перевірю напрям імпортів окремим тестом і навмисно поверну заборонений імпорт, щоб побачити червоне.

**Коротко.** Агент зупиняється, коли робота *виглядає* зробленою. Правило, записане лише текстом, він може не помітити або вирішити, що воно сюди не стосується. Тому правила архітектури переносять туди, де їх виконує машина: у тест структури, лінтер імпортів, перевірку в CI. Це корисно й без агентів, але з ними стає необхідним, бо коду пишеться більше, ніж людина встигає прочитати.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу. Вони створюють маленький проєкт у тимчасовій теці й наприкінці її видаляють.

## Наївна спроба: правило в README

Проєкт має три шари, як у [розділі про Composition Root](composition_root.md): `domain` (правила), `services` (сценарії), `adapters` (зовнішній світ). Нижче його створено таким, яким його лишив агент.

```python
import importlib
import pathlib
import sys
import tempfile
import textwrap

sys.dont_write_bytecode = True
root = pathlib.Path(tempfile.mkdtemp())
sys.path.insert(0, str(root))


def write(path, code):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(textwrap.dedent(code))


write("cafe/adapters/telegram.py", """
    sent = []

    def send(text):
        sent.append(text)
""")
write("cafe/domain/order.py", """
    from cafe.adapters import telegram          # зміна агента

    class Order:
        def __init__(self, ref):
            self.ref, self.paid = ref, False

        def pay(self):
            self.paid = True
            telegram.send(f"{self.ref} оплачено")
""")
write("cafe/services/pay.py", """
    from cafe.domain.order import Order

    def pay_order(ref):
        order = Order(ref)
        order.pay()
        return order
""")


def feature_test():                             # тест поведінки: чи працює оплата
    for name in [name for name in sys.modules if name.startswith("cafe")]:
        del sys.modules[name]
    importlib.invalidate_caches()
    from cafe.adapters import telegram
    from cafe.services.pay import pay_order
    assert pay_order("A-17").paid
    return telegram.sent


print("тест поведінки пройшов:", feature_test())
```

```text
тест поведінки пройшов: ['A-17 оплачено']
```

Агент не схибив у тому, що в нього перевіряли: оплата працює, повідомлення надіслано. Зламалося інше. Тепер `Order` не можна створити в тесті без Telegram, а наступна зміна додасть у домен ще один імпорт, бо «тут так уже роблять».

> 🤔 **Як думаєш:** правило «домен не імпортує адаптери» можна перевірити, не запускаючи програму. Що для цього досить прочитати у файлах?

## Рішення: правило, яке запускається

Досить прочитати рядки `import`. Модуль [`ast`](https://docs.python.org/3/library/ast.html) розбирає файл на дерево, і з нього видно, хто кого імпортує. Правило стає таблицею: який шар про які шари може знати.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Change["зміна агента"] --> Behaviour{"тести поведінки"}
    Behaviour -->|"пройшли"| Structure{"тест структури"}
    Structure -->|"порушення + підказка"| Fix["агент виправляє сам"]
    Fix --> Behaviour
    Structure -->|"чисто"| Review["людина читає зміну"]

    class Change,Fix step
    class Behaviour,Structure decision
    class Review success
```

```python
import ast

ALLOWED = {                                     # шар: про які шари він може знати
    "domain": set(),
    "services": {"domain"},
    "adapters": {"domain", "services"},
}
HINT = {
    "domain": "Домен не знає про зовнішній світ: поверни подію або прийми порт, а адаптер підключи в bootstrap.",
    "services": "Сервіс не імпортує адаптери: прийми залежність аргументом.",
}


def layer_violations(root, package="cafe"):
    problems = []
    for file in sorted((root / package).rglob("*.py")):
        layer = file.relative_to(root / package).parts[0]
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            else:
                continue
            for name in names:
                parts = name.split(".")
                if parts[0] == package and len(parts) > 1 and parts[1] != layer and parts[1] not in ALLOWED[layer]:
                    place = f"{file.relative_to(root).as_posix()}:{node.lineno}"
                    problems.append(f"{place}: {layer} → {name}. {HINT[layer]}")
    return problems


for problem in layer_violations(root):
    print(problem)
```

```text
cafe/domain/order.py:2: domain → cafe.adapters. Домен не знає про зовнішній світ: поверни подію або прийми порт, а адаптер підключи в bootstrap.
```

Повідомлення каже не лише «де», а й «що робити». Це зроблено навмисно: його читатиме агент, і добра підказка в тексті помилки стає для нього вказівкою саме в ту мить, коли вона потрібна. Тепер агент виправляє зміну: сервіс приймає `notify` аргументом, а домен знову нічого не імпортує.

```python
write("cafe/domain/order.py", """
    class Order:
        def __init__(self, ref):
            self.ref, self.paid = ref, False

        def pay(self):
            self.paid = True
""")
write("cafe/services/pay.py", """
    from cafe.adapters import telegram
    from cafe.domain.order import Order

    def pay_order(ref, notify=telegram.send):
        order = Order(ref)
        order.pay()
        notify(f"{order.ref} оплачено")
        return order
""")
for problem in layer_violations(root):
    print(problem)
print("тест поведінки пройшов:", feature_test())
```

```text
cafe/services/pay.py:2: services → cafe.adapters. Сервіс не імпортує адаптери: прийми залежність аргументом.
тест поведінки пройшов: ['A-17 оплачено']
```

> 🤔 **Як думаєш:** агент прибрав імпорт із домену й переніс його в сервіс. Поведінка та сама. Чи можна це вважати виправленням?

Ні, і тест структури це показав: агент пішов найкоротшим шляхом і порушив сусіднє правило. Без перевірки ця зміна виглядала б як акуратне виправлення. Третя спроба: сервіс отримує `notify` ззовні, а адаптер підключає `bootstrap`.

```python
write("cafe/services/pay.py", """
    from cafe.domain.order import Order

    def pay_order(ref, notify):
        order = Order(ref)
        order.pay()
        notify(f"{order.ref} оплачено")
        return order
""")
write("cafe/bootstrap.py", """
    from functools import partial

    from cafe.adapters import telegram
    from cafe.services import pay

    pay_order = partial(pay.pay_order, notify=telegram.send)
""")
ALLOWED["bootstrap.py"] = {"domain", "services", "adapters"}    # єдине місце, що знає всіх
print("порушень:", len(layer_violations(root)))

for name in [name for name in sys.modules if name.startswith("cafe")]:
    del sys.modules[name]
from cafe import bootstrap
from cafe.adapters import telegram
print(bootstrap.pay_order("A-17").paid, telegram.sent)

import shutil
shutil.rmtree(root)
```

```text
порушень: 0
True ['A-17 оплачено']
```

Тест на тридцять рядків зробив те, чого не зробив абзац у README: двічі зупинив зміну й обидва рази сказав, куди рухатися.

## Готовий інструмент: import-linter

Наш тест не бачить `from cafe import adapters`, відносних імпортів і ланцюжків через треті модулі. Для справжнього проєкту візьми [import-linter](https://import-linter.readthedocs.io/en/stable/): правила описують у файлі налаштувань, а перевіряє їх команда `lint-imports`. Ось той самий контракт для першої версії проєкту (у теках є `__init__.py`). Шари перелічено згори донизу: вищий може імпортувати нижчий, а навпаки ні.

```ini
[importlinter]
root_package = cafe

[importlinter:contract:layers]
name = Домен не знає про сервіси й адаптери
type = layers
layers =
    cafe.adapters
    cafe.services
    cafe.domain
```

Вивід `lint-imports` (import-linter 2.18, без заставки на початку):

```text
Analyzed 7 files, 2 dependencies.
---------------------------------

Домен не знає про сервіси й адаптери BROKEN

Contracts: 0 kept, 1 broken.


----------------
Broken contracts
----------------

Домен не знає про сервіси й адаптери
------------------------------------

cafe.domain is not allowed to import cafe.adapters:

- cafe.domain.order -> cafe.adapters.telegram (l.1)
```

Команда завершується з кодом 1, тож CI зупинить таку зміну. Якщо хочеш писати правила як звичайні тести pytest, подивися на [pytest-archon](https://github.com/jwbargsten/pytest-archon).

## Де живе правило

| Де записано | Що це для агента | Приклад |
|---|---|---|
| README, AGENTS.md, промпт | порада: може не помітити або знехтувати | «домен не імпортує адаптери» |
| тест, лінтер, перевірка типів | факт: команда впала, ось рядок і підказка | `lint-imports`, `pytest`, `mypy` |
| CI та захист гілки | межа: без зеленої перевірки зміна не потрапить у `main` | обов'язкова перевірка в репозиторії |

Про те саме пишуть ті, хто будує такі інструменти. Документація Claude Code: «Claude stops when the work looks done» і порада щодо правила, яке не можна порушувати: «turn it into a hook or a deny rule» ([джерело](https://code.claude.com/docs/en/best-practices)). Команда OpenAI, яка вела великий проєкт силами агентів, називає це «promote the rule into code», а повідомлення своїх лінтерів пише так, щоб вони давали агентові вказівку, як виправити ([джерело](https://openai.com/index/harness-engineering/)). Це досвід двох компаній на власних проєктах, а не дослідження.

Є й вимірювання, поки що у вигляді препринту. У [SlopCodeBench](https://arxiv.org/abs/2603.24755) агенти багато разів дописували власні рішення, і структура коду погіршувалась у 77% випадків; явні вказівки щодо якості покращували початковий стан, але, за словами авторів, «without affecting degradation rates». Тобто текстом можна добре почати, а втримати структуру текстом не вдається.

## Що тоді писати в AGENTS.md

[AGENTS.md](https://agents.md/) — це звичайний Markdown-файл у корені репозиторію, який читають агенти для написання коду («A simple, open format for guiding coding agents»). Перше бажання — описати в ньому всю архітектуру. Дослідники з ETH Zurich це перевірили: файли з контекстом, за їхніми словами, «does not generally improve task success rates, while increasing inference cost by over 20% on average» ([препринт](https://arxiv.org/abs/2602.11988)). Структуру агент прочитає з коду сам. У файлі лишають те, чого в коді немає: команди й пастки.

```markdown
# Смачно

## Перевірки (запусти всі перед тим, як сказати «готово»)
- `pytest -q`
- `lint-imports`
- `mypy cafe`

## Пастки
- Гроші зберігаємо в копійках, цілим числом. `float` для грошей не використовуй.
- Тести не ходять у мережу: Telegram і платежі підмінено в `tests/fakes.py`.
- Міграції бази не редагуй, додавай нову.
```

Про шари тут ані слова: за них відповідає `lint-imports`, і він скаже про порушення точніше за будь-який абзац.

## Що ще допомагає агентові (і людині)

Це спостереження практиків, а не доведені факти; перевіряй їх на своєму проєкті.

- **Швидкі перевірки однією командою.** Агент запускає їх після кожної зміни; перевірку на десять хвилин він запустить раз наприкінці.
- **Явні залежності.** Код, де видно, що звідки прийшло, легше читати шматками. Саме тому [Composition Root](composition_root.md) і порти допомагають: щоб зрозуміти сервіс, не треба читати адаптери.
- **Типи на межах.** Перевірка типів ловить вигаданий аргумент раніше за тест.
- **Одна тека на одну частину предметної області.** Агент читає менше стороннього, і правила для цієї частини можна тримати поруч із нею.

## Коли це зайве

- Скрипт на один файл: шарів немає, перевіряти нічого.
- Проєкт, який ти ще шукаєш навпомацки. Спершу дай структурі скластися, потім закріплюй її правилами; зарано закріплена структура заважає її змінити.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Тести поведінки були зелені, хоча архітектуру зламано. Чому вони цього не помітили?</summary>

Вони перевіряють, *що* робить програма, а не *як* її частини залежать одна від одної. Оплата працювала за будь-якого розташування імпорту. Залежності перевіряє окремий вид тестів.

</details>

<details markdown="1">
<summary>Навіщо в повідомленні тесту структури підказка, як виправити?</summary>

Без неї агент знає лише, що імпорт заборонено, і шукає найкоротший обхід: наприклад, переносить імпорт у сусідній шар. Підказка показує потрібний напрямок саме тоді, коли агент уже дивиться на проблему.

</details>

<details markdown="1">
<summary>Чому <code>bootstrap.py</code> дозволено імпортувати всі шари?</summary>

Хтось має з'єднати порти з адаптерами, і краще, щоб це було одне відоме місце. Правило не «ніхто не знає про адаптери», а «про них знає лише точка складання».

</details>

**Зміни одну вимогу.** У проєкті з'являється шар `api`, який може викликати сервіси, але не адаптери напряму. Що додаси в `ALLOWED` і в контракт import-linter?

**Далі.** Правила бережуть структуру, яка вже є. Як дійти до неї з коду, що склався «як вийшло», показує [рефакторинг крок за кроком](../refactoring/smachno_taxi.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Composition Root](composition_root.md) · [Чиста архітектура: шари, порти, адаптери](../foundations/clean_architecture.md) · [Інструменти агента](agent_tools.md) · [Архітектурні патерни разом](all_together.md)
- **Документація:** [import-linter](https://import-linter.readthedocs.io/en/stable/) · [pytest-archon](https://github.com/jwbargsten/pytest-archon) · [`ast`](https://docs.python.org/3/library/ast.html) · [AGENTS.md](https://agents.md/)
- **Додатково:** [Harness engineering (OpenAI)](https://openai.com/index/harness-engineering/) · [Harness engineering (Birgitta Böckeler)](https://martinfowler.com/articles/harness-engineering.html) · [Agentic coding recommendations (Armin Ronacher)](https://lucumr.pocoo.org/2025/6/12/agentic-coding/) · [Evaluating AGENTS.md (ETH Zurich)](https://arxiv.org/abs/2602.11988)
