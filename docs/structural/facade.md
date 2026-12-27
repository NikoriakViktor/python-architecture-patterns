---
title: "Патерн Фасад (Facade) на Python: приклад і UML"
description: "Патерн Фасад (Facade) на Python: один простий вхід до складної підсистеми. Приклад з оформленням замовлення, UML і межі фасаду."
---

# Патерн Фасад (Facade) на Python: приклад і UML

**Коротко.** Фасад дає один простий метод замість кількох викликів у правильному порядку. Сайт і бот викликають той самий `place_order`, а кроки живуть в одному місці. Стеж, щоб фасад лише керував кроками, а не став класом, який робить усе.

Замовити можна на сайті й у Telegram-боті. Бота писали пізніше, і кроки оформлення Анна перенесла по пам'яті.

```python
def order_from_site(log):
    log.append("склад: зарезервувати")
    log.append("оплата: списати")
    log.append("кухня: готувати")


def order_from_bot(log):
    log.append("оплата: списати")
    log.append("кухня: готувати")


site, bot = [], []
order_from_site(site)
order_from_bot(bot)
print("бот пропустив:", set(site) - set(bot))
```

```text
бот пропустив: {'склад: зарезервувати'}
```

> 🤔 **Як думаєш:** бот бере гроші за борщ, якого вже немає. Наступним буде мобільний застосунок. Хто має знати правильний порядок кроків?

Не сайт і не бот. Їм потрібна одна дія: «оформити замовлення». Нехай порядок знає хтось один, а всі інші просять його.

## Одні двері до п'яти підсистем

```python
class Stock:
    def reserve(self, dishes):
        print("склад: зарезервовано", ", ".join(dishes))


class Payments:
    def charge(self, customer, amount):
        print(f"оплата: {customer} −{amount} грн")


class Kitchen:
    def cook(self, dishes):
        print("кухня: готуємо", len(dishes), "страв")


class Drivers:
    def assign(self):
        return "Тарас"


class OrderFacade:
    def __init__(self):
        self.stock, self.payments = Stock(), Payments()
        self.kitchen, self.drivers = Kitchen(), Drivers()

    def place_order(self, customer, dishes, amount):   # один вхід
        self.stock.reserve(dishes)
        self.payments.charge(customer, amount)
        self.kitchen.cook(dishes)
        driver = self.drivers.assign()
        return f"замовлення прийнято, везе {driver}"


print(OrderFacade().place_order("Олена", ["борщ", "узвар"], 155))
```

> 🤔 **Як думаєш:** банк відхилив оплату, і `charge` кинув виняток. Що на цей момент уже встигло статися?

```text
склад: зарезервовано борщ, узвар
оплата: Олена −155 грн
кухня: готуємо 2 страв
замовлення прийнято, везе Тарас
```

<details markdown="1">
<summary>Перевір себе</summary>

Страви зарезервовано на складі, а кухня ще не почала готувати. Резерв так і залишиться, якщо фасад сам його не зніме.

</details>

Простий вхід до складної системи зветься **фасадом**. Він нічого не вміє сам, зате знає, кого й коли покликати.

## Фасад: ролі й схема

| Картка | |
|---|---|
| **Намір** | Дати один простий вхід у складну підсистему |
| **Задача в «Смачно + Таксі»** | Оформлення замовлення торкається складу ресторану, оплати, кухні, пошуку водія й сповіщень. Кнопка «Замовити», бот і API мають робити це однаково й не знати про п'ять підсистем |
| **Учасники** | `Facade` (знає, кого й у якому порядку викликати); класи підсистеми (працюють і без фасаду); клієнт (знає лише фасад) |
| **Коли брати** | кілька клієнтів повторюють ту саму послідовність викликів; треба сховати складність бібліотеки |
| **Коли не брати** | фасад перетворюється на «божественний об'єкт», який робить усе й знає все — розділи на кілька |
| **Пітонічно** | модуль або функція сервісного шару: `place_order(...)` (розділ [«Архітектурні патерни на Python: Repository, DDD, CQRS та інші»](../architecture/index.md), Service Layer) |

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Client
    class Facade {
        +operation()
    }
    Client --> Facade
    Facade --> SubsystemA
    Facade --> SubsystemB
    Facade --> SubsystemC
```

**У «Смачно + Таксі»:**

```mermaid
sequenceDiagram
    actor К as Клієнт
    participant F as OrderFacade
    participant S as Stock
    participant P as Payments
    participant K as Kitchen
    participant D as Drivers
    К->>F: place_order("Олена", ["борщ"], 120)
    activate F
    F->>S: reserve(["борщ"])
    F->>P: charge("Олена", 120)
    F->>K: cook(["борщ"])
    F->>D: assign()
    D-->>F: "Тарас"
    F-->>К: "замовлення прийнято, везе Тарас"
    deactivate F
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Після оплати треба ще надіслати SMS. Скільки місць зміниться, якщо замовляють через сайт, бот і API?</summary>

Одне: `place_order`. Усі три клієнти викликають фасад.

</details>

<details markdown="1">
<summary>Чи заборонено викликати <code>Kitchen</code> напряму?</summary>

Ні. Фасад дає зручний вхід, але не замикає підсистему.

</details>

<details markdown="1">
<summary>Як помітити, що фасад став «божественним об'єктом»?</summary>

Його змінюють з різних причин: сьогодні оплата, завтра звіти, потім графік водіїв. Розділи його за сценаріями.

</details>

**Зміни одну вимогу.** Банк відхилив оплату. Допиши у `place_order` скасування резерву. Чи доведеться міняти бота?

**Далі.** Фасад ховає складність. Наступний патерн ховає повтори в пам'яті: [легковаговик](flyweight.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Адаптер (Adapter) на Python: приклад і UML](adapter.md) · [Service Layer на Python: сервісний шар із прикладом](../architecture/service_layer.md) · [Adapter, Decorator, Proxy, Facade: у чому різниця](comparison.md)
- **Python Fundamentals:** [Патерн: фасад — Dispatcher](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_facade/)
- **Notes Chat App (Django):** [Django Services — Шар бізнес-логіки](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_services_full/)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/facade)
