---
title: "Патерн Міст (Bridge) на Python: дві осі без зайвих класів"
description: "Патерн Міст (Bridge) на Python: два незалежні напрями змін без вибуху підкласів. Приклад зі сповіщеннями, UML і композиція."
---

# Патерн Міст (Bridge) на Python: дві осі без зайвих класів

**Коротко.** Міст розділяє дві речі, які змінюються незалежно, наприклад вид повідомлення й канал доставки, на дві ієрархії та з'єднує їх композицією. Замість класу на кожне поєднання маєш додавання: новий канал – один клас. Якщо напрям змін один, міст зайвий.

«Смачно» пише клієнтам у Telegram і надсилає SMS. На кожне сполучення є свій клас, так було найшвидше.

```python
class OrderReadyTelegram:
    def send(self, customer):
        return f"telegram @{customer}: замовлення вже їде"


class OrderReadySMS:
    def send(self, customer):
        return f"sms {customer}: замовлення готове"


print(OrderReadyTelegram().send("olena"))
print(OrderReadySMS().send("олена"))

# готове, промо, водій прибув
kinds, channels = 3, 3
print("класів:", kinds * channels, "| разом з Viber:", kinds * (channels + 1))
```

```text
telegram @olena: замовлення вже їде
sms олена: замовлення готове
класів: 9 | разом з Viber: 12
```

> 🤔 **Як думаєш:** Ірина змінила текст у Telegram, а в SMS лишився старий. Додали Viber, і треба ще три класи. Скільки в назві `OrderReadyTelegram` окремих думок?

Дві: **що** сказати і **чим** доставити. Вони міняються незалежно, тож нехай і живуть окремо, а з'єднає їх одне посилання.

## Дві осі, один зв'язок між ними

```python
class Telegram:
    def deliver(self, customer, text):
        return f"telegram @{customer}: {text}"


class SMS:
    def deliver(self, customer, text):
        return f"sms {customer}: {text[:20]}…"      # SMS коротші


class Notification:
    def __init__(self, channel):
        self.channel = channel                      # міст до другої ієрархії

    def send(self, customer):
        return self.channel.deliver(customer, self.text(customer))


class OrderReady(Notification):
    def text(self, customer):
        return f"{customer}, ваше замовлення вже їде до вас!"


class Promo(Notification):
    def text(self, customer):
        return "−20% на піцу до неділі"


print(OrderReady(Telegram()).send("olena"))
print(OrderReady(SMS()).send("олена"))
print(Promo(Telegram()).send("taras"))
```

> 🤔 **Як думаєш:** є 3 види сповіщень і 4 канали. Скільки класів треба через наслідування, а скільки через міст?

```text
telegram @olena: olena, ваше замовлення вже їде до вас!
sms олена: олена, ваше замовлен…
telegram @taras: −20% на піцу до неділі
```

<details markdown="1">
<summary>Перевір себе</summary>

Через наслідування 3 × 4 = 12. Через міст 3 + 4 = 7 і спільний `Notification`.

</details>

Посилання `self.channel` і є **мостом**. Замість множення `3 × 4` тепер додавання `3 + 4`.

## Міст: ролі й схема

| Картка | |
|---|---|
| **Намір** | Розділити дві незалежні осі змін на дві ієрархії й з'єднати їх композицією |
| **Задача в «Смачно + Таксі»** | Сповіщення бувають різних видів (замовлення готове, промо, водій прибув) і йдуть різними каналами (Telegram, SMS, e-mail). Через наслідування треба 3 × 3 = 9 класів, а кожен новий канал додає ще 3 |
| **Учасники** | `Abstraction` (вид сповіщення; тримає посилання на реалізацію); `RefinedAbstraction` (конкретний вид); `Implementor` (інтерфейс каналу); `ConcreteImplementor` (Telegram, SMS) |
| **Коли брати** | класи множаться по двох осях («вид × платформа», «фігура × рендерер»); реалізацію треба перемикати під час роботи |
| **Коли не брати** | вісь змін лише одна |
| **Пітонічно** | та сама композиція; канал може бути навіть функцією `send(text)` |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph BAD ["наслідування: 3 × 3 = 9 класів"]
        direction LR
        A1["ReadyTelegram"] ~~~ A2["ReadySMS"] ~~~ A3["ReadyEmail"]
        B1["PromoTelegram"] ~~~ B2["PromoSMS"] ~~~ B3["PromoEmail"]
    end
    subgraph GOOD ["міст: 3 + 3 = 6 класів"]
        direction LR
        N["види сповіщень<br>Ready · Promo · Arrived"] -- "має канал" --> C["канали<br>Telegram · SMS · Email"]
    end
    BAD ~~~ GOOD

    class A1,A2,A3,B1,B2,B3 error
    class N,C success
```

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Abstraction {
        -Implementor impl
        +operation()
    }
    class Implementor {
        <<interface>>
        +operation_impl()
    }
    Abstraction <|-- RefinedAbstraction
    Abstraction o-- Implementor : міст
    Implementor <|.. ConcreteImplementorA
    Implementor <|.. ConcreteImplementorB
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    direction LR
    class Notification {
        -Channel channel
        +send(customer)
        +text(customer)* str
    }
    class OrderReady
    class Promo
    class Channel {
        <<interface>>
        +deliver(customer, text) str
    }
    Notification <|-- OrderReady
    Notification <|-- Promo
    Notification o-- Channel
    Channel <|.. Telegram
    Channel <|.. SMS
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Додаємо e-mail. Які класи сповіщень зміняться?</summary>

Жоден. Потрібен один клас `Email` з методом `deliver`.

</details>

<details markdown="1">
<summary>Чому текст обрізає <code>SMS</code>, а не <code>OrderReady</code>?</summary>

Обмеження довжини належить каналу. Якби його знав вид сповіщення, перевірка повторилася б у кожному виді.

</details>

<details markdown="1">
<summary>Чим міст відрізняється від стратегії, якщо код схожий?</summary>

Наміром. Стратегія замінює один алгоритм, а міст розводить дві осі, кожна з яких росте сама.

</details>

**Зміни одну вимогу.** Промо можна надсилати лише вдень, а сповіщення про замовлення завжди. На якій осі живе це правило?

**Далі.** Тут об'єкт тримає один інший. А коли всередині цілого дерево: [компонувальник](composite.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Стратегія (Strategy) на Python: приклад замість if/elif](../behavioral/strategy.md) · [Патерн Адаптер (Adapter) на Python: приклад і UML](adapter.md) · [Принципи ООП у Python: приклади, композиція і наслідування](../foundations/oop_principles.md)
- **Python Fundamentals:** [Патерн: композиція замість успадкування — ComposedDelivery](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_composition/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/bridge)
