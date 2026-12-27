---
title: "Adapter, Decorator, Proxy, Facade: у чому різниця"
description: "Чим відрізняються Adapter, Decorator, Proxy і Facade: чотири обгортки навколо одного об'єкта на Python, таблиця, схема вибору й просте правило."
---

# Adapter, Decorator, Proxy, Facade: у чому різниця

**Коротко.** Дивись на інтерфейс і на мету. Адаптер змінює інтерфейс. Декоратор лишає його й додає поведінку. Проксі лишає його й вирішує, чи пускати виклик. Фасад дає новий простий інтерфейс до кількох об'єктів одразу.

На рев'ю Анна пише: «Це декоратор». Максим відповідає: «Ні, це проксі». Обидва дивляться на той самий клас: він тримає інший об'єкт і викликає його метод. Хто має рацію?

> 🤔 **Як думаєш:** форма в них справді однакова. На що треба подивитися, щоб їх розрізнити?

## Чотири обгортки навколо однієї кухні

Візьмімо один об'єкт і загорнімо його чотири рази. Зверни увагу не на форму, а на те, що робить метод `cook`.

```python
class Kitchen:
    def cook(self, dish):
        return f"{dish}: готово"


class OldOven:                                  # чужий клас з іншим інтерфейсом
    def start(self, code, minutes):
        return f"#{code}, {minutes} хв"


class OvenAdapter:
    """Adapter: перекладає виклик на чужу мову."""
    CODES = {"croissant": (7, 12)}

    def __init__(self, oven):
        self.oven = oven

    def cook(self, dish):
        return self.oven.start(*self.CODES[dish])


class WithGift:
    """Decorator: завжди викликає кухню й додає своє."""
    def __init__(self, inner):
        self.inner = inner

    def cook(self, dish):
        return self.inner.cook(dish) + " + печиво"


class OpenHours:
    """Proxy: вирішує, чи дійде виклик до кухні."""
    def __init__(self, inner, is_open):
        self.inner, self.is_open = inner, is_open

    def cook(self, dish):
        return self.inner.cook(dish) if self.is_open else "зачинено"


class Counter:
    """Facade: один простий метод замість кількох об'єктів."""
    def __init__(self, kitchen, oven):
        self.kitchen, self.oven = kitchen, oven

    def breakfast(self):
        return [self.kitchen.cook("latte"), self.oven.cook("croissant")]


kitchen, oven = Kitchen(), OvenAdapter(OldOven())
print("Adapter:  ", oven.cook("croissant"))
print("Decorator:", WithGift(kitchen).cook("latte"))
print("Proxy:    ", OpenHours(kitchen, is_open=False).cook("latte"))
print("Facade:   ", Counter(kitchen, oven).breakfast())
```

```text
Adapter:   #7, 12 хв
Decorator: latte: готово + печиво
Proxy:     зачинено
Facade:    ['latte: готово', '#7, 12 хв']
```

## Уся різниця в одній таблиці

Adapter, Decorator, Proxy і Facade мають однакову форму — об'єкт тримає інший і перенаправляє виклики. Відрізняє їх **мета**:

| Патерн | Інтерфейс обгортки | Навіщо обгортка | Скільки об'єктів усередині | Хто створює внутрішній об'єкт |
|---|---|---|---|---|
| **Adapter** | **інший**, ніж у загорнутого | узгодити несумісні інтерфейси | один | зазвичай передають ззовні |
| **Decorator** | **той самий** | **додати** поведінку; обгортки складаються в ланцюжок | один (у ланцюжку — по одному) | клієнт, під час роботи |
| **Proxy** | **той самий** | **контролювати доступ**: кеш, права, лінивість | один | часто сам проксі |
| **Facade** | **новий, простіший** | сховати складність | **багато** (підсистема) | сам фасад |
| **Bridge** | — | розділити дві осі змін | один (реалізація) | передають ззовні |
| **Composite** | той самий, що в дітей | однаково працювати з деревом | багато (діти) | клієнт будує дерево |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q1{"обгортаєш<br>кілька класів?"}
    Q2{"інтерфейс<br>змінюється?"}
    Q3{"додаєш поведінку<br>чи контролюєш доступ?"}
    FA["Facade"]
    AD["Adapter"]
    DE["Decorator"]
    PR["Proxy"]
    Q1 -- так --> FA
    Q1 -- ні --> Q2
    Q2 -- так --> AD
    Q2 -- ні --> Q3
    Q3 -- додаю --> DE
    Q3 -- контролюю --> PR

    class Q1,Q2,Q3 decision
    class FA,AD,DE,PR success
```

## Decorator чи Proxy: чи може обгортка відмовити

Цю пару плутають найчастіше, бо інтерфейс в обох той самий.

> 🤔 **Як думаєш:** обидві обгортки можна вкласти одна в одну. Чи отримає клієнт печиво, коли кафе зачинене? Чи залежить це від порядку?

```python
print(OpenHours(WithGift(kitchen), is_open=False).cook("latte"))
print(WithGift(OpenHours(kitchen, is_open=False)).cook("latte"))
```

```text
зачинено
зачинено + печиво
```

Залежить. У другому рядку декоратор чесно додав печиво до відмови. Тому обгортку, яка вирішує, чи пускати далі, зазвичай ставлять ззовні.

Коротке правило: **Decorator додає до результату, Proxy керує доступом до об'єкта**. Кеш, перевірка прав і відкладене створення — це Proxy, навіть якщо в Python їх записано через `@`. Синтаксис `@decorator` і патерн Decorator — різні речі, докладніше в [розділі про декоратор](decorator.md).

## Adapter чи Facade

Обидва дають новий інтерфейс. Adapter робить це тому, що клієнт **уже чекає** на метод `cook`, а піч має лише `start`. Facade сам придумує зручний метод `breakfast`, якого ніхто не вимагав. Запитай, звідки взявся інтерфейс: його вимагає клієнт — Adapter, його вигадали для зручності — Facade.

## Adapter чи Bridge

Adapter з'являється **після**: два готові класи не пасують один до одного. Bridge закладають **наперед**, коли видно дві осі змін, наприклад вид повідомлення й канал доставки. Докладніше в розділі [Міст (Bridge)](bridge.md).

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Обгортка рахує, скільки разів викликали кухню, і завжди передає виклик далі. Що це?</summary>

Decorator: інтерфейс той самий, виклик проходить завжди, додано лише лічильник. Якби після десятого виклику вона відмовляла, це вже був би Proxy.

</details>

<details markdown="1">
<summary>Ти загортаєш платіжну бібліотеку, щоб код викликав твій метод <code>pay</code>. Adapter чи Facade?</summary>

Якщо інтерфейс `pay` уже описано у твоєму застосунку і його мають інші платіжні системи, це Adapter. Якщо ти просто сховав п'ять викликів бібліотеки за одним, це Facade.

</details>

<details markdown="1">
<summary>Анна й Максим сперечалися про клас, який повторює запит, коли мережа не відповіла. Хто мав рацію?</summary>

Анна. Виклик завжди доходить до справжнього об'єкта, обгортка лише додає поведінку. Якби клас вирішував не викликати його зовсім, рацію мав би Максим.

</details>

**Зміни одну вимогу.** Обгортка `WithGift` має давати печиво лише до 11:00. Це досі декоратор чи вже проксі?

**Далі.** Об'єкти створено й складено. Лишилося домовитися, хто що робить і хто кому каже: [поведінкові патерни](../behavioral/index.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Адаптер (Adapter) на Python: приклад і UML](adapter.md) · [Патерн Декоратор на Python: обгортки і різниця з @decorator](decorator.md) · [Патерн Проксі (Proxy, Заступник) на Python: кеш і доступ](proxy.md) · [Який патерн проєктування обрати: таблиця від проблеми](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Патерн 3: Decorator (Декоратор)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_decorator/)
