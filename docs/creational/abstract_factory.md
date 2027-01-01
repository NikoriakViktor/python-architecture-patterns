---
title: "Патерн Абстрактна фабрика (Abstract Factory) на Python"
description: "Патерн Абстрактна фабрика (Abstract Factory) на Python: приклад з оплатою і чеками двох банків, UML, код і коротша версія зі словником."
---

# Патерн Абстрактна фабрика (Abstract Factory) на Python

## Четвер. Обидві перевірки зелені { #b7 }

На столі Анни лежало пів аркуша з великими літерами B7. Вона вже потягнулася по телефон, щоб набрати Тараса.

— [Коробка поїхала ще вчора](factory_method.md#partner), — сказала Соломія. — Це я собі копію лишила. Можна на звороті писати?

Марта Петрівна попросила їх перевірити, чи зможуть два склади обмінюватися наліпками. Для проби взяли дві умовні схеми розміщення товару. На обох були і сьомий, і дванадцятий проходи, у кожному по двадцять полиць.

— Дай мені адресу будь-якої полиці, — попросила Соломія.

— Сьомий прохід, дванадцята полиця.

На звороті B7 з’явилося **7/12**.

— Ось наліпка північного складу. А ось що прочитав би сканер південного.

На екрані стояло «Прохід 12. Полиця 7».

— Зламався зчитувач, — сказала Анна. — Хоча стривай. Агент же перевірив обидві частини.

Вона розгорнула результати. Північний друк для сьомого проходу й дванадцятої полиці дав `7/12`. Збіглося зі зразком. Південний зчитувач отримав `7/12` і повернув дванадцятий прохід, сьому полицю. Теж збіглося зі зразком.

— Поміняю цифри місцями у зчитувачі.

— А їхні власні наліпки?

Анна написала на полях `12/7`. Закреслила зміну. Спробувала поміняти цифри в друці. Тепер перестав сходитися північний зразок.

— Мені навіть нема кому повернути роботу на виправлення. Обоє зробили саме те, що я просила. А Тарас уже пішов би шукати нашу коробку в інший кінець складу.

> Затули назви складів. Чи можна з самого напису «7/12» дізнатися, куди йти? Якого запитання бракує в обох перевірках?

Соломія дістала з шухляди дві зв’язки ключів і поклала перед Анною.

— Минулої п’ятниці ти відчиняла комірчину. Котрий ключ?

— З білою ниткою.

— А я вчора перевірила той, що з синьою. Повертається як по маслу.

— У своїх дверях, — сказала Анна.

Вона зняла з аркуша дві канцелярські скріпки. Під одну поклала північний зразок друку й інструкцію до північного зчитувача. Під другу — південну пару.

— Я обидва рази питала «Чи працює?» А треба було ще спитати «З чим?» Дивись. Нехай людина в південному складі отримала нашу наліпку. Яку інструкцію їй даси?

Соломія простягнула руку до південної пари. Спинилась.

— Хто друкував?

— О! Оце й треба знати. Де стоїть сканер, мені байдуже. Якщо він уміє читати обидва формати, я виберу для нього правила того, хто надрукував наліпку.

Анна намалювала навколо кожної пари прямокутник.

— Учора я просила зробити одну наліпку. Сьогодні виберу один формат і вже в нього попрошу дві речі. Чим надрукувати і чим прочитати.

Це **Абстрактна фабрика (Abstract Factory)**. Обидві фабрики вміють створити наліпку й зчитувач. Кожна добирає їх за своєю домовленістю про порядок чисел. Код, який ними користується, знає лише два спільні методи.

### Куди підуть із цією наліпкою?

У вправі програмний зчитувач можна налаштувати. Назви складів умовні. На вході й на виході пара чисел завжди означає **(прохід, полиця)**. На папері порядок залежить від формату. Перед запуском передбач усі три рядки. Чому третій не спричинить помилки Python?

```python
class Label:
    def __init__(self, shelf_first):
        self.shelf_first = shelf_first

    def encode(self, aisle, shelf):
        if self.shelf_first:
            return f"{shelf}/{aisle}"
        return f"{aisle}/{shelf}"


class Reader:
    def __init__(self, shelf_first):
        self.shelf_first = shelf_first

    def decode(self, code):
        x, y = map(int, code.split("/"))
        return (y, x) if self.shelf_first else (x, y)


class North:
    def create_label(self):
        return Label(shelf_first=False)

    def create_reader(self):
        return Reader(shelf_first=False)


class South:
    def create_label(self):
        return Label(shelf_first=True)

    def create_reader(self):
        return Reader(shelf_first=True)


def check_route(factory, aisle, shelf):
    label = factory.create_label()
    reader = factory.create_reader()
    code = label.encode(aisle, shelf)
    return code, reader.decode(code)


for factory, expected in [(North(), "7/12"), (South(), "12/7")]:
    code, location = check_route(factory, 7, 12)
    assert code == expected
    assert location == (7, 12)
    print(code, location)

wrong = South().create_reader()
print(wrong.decode("7/12"))
```

```text
7/12 (7, 12)
12/7 (7, 12)
(12, 7)
```

— А тепер дай агенту адресу «сьомий прохід, сьома полиця», — попросила Анна.

— Збігається навіть із чужим зчитувачем!

— От і маємо ще одну зелену перевірку, якою я б учора задовольнилась.

**Зіпсуй одну фабрику.** У `South.create_reader` зміни `True` на `False`. Яка перевірка зупинить програму? Потім зміни й `South.create_label` так само. Обидві частини знову розуміють одна одну. Навіщо досі потрібен зразок `12/7` від складу?

<details markdown="1">
<summary>Що помітила Анна</summary>

Одна підміна псує відновлену адресу. Дві однакові підміни можуть відновити адресу правильно, але надрукувати її всупереч зовнішній домовленості. Тому перевіряємо і текст за незалежним зразком, і результат читання. Одна фабрика зменшує кількість місць, де можна переплутати частини. Помилитися можна й у самій фабриці.

</details>

Марта Петрівна повернулася з двома аркушами.

— А в мене конверт без підпису. Всередині оце ваше «7/12». Куди мені йти?

Анна поклала аркуші поруч.

— Поки що нікуди. Треба уточнити, хто друкував. А на нових наліпках я б надрукувала ще й позначку формату. Якщо її немає і джерело невідоме, ми просто вгадуємо.

### Чи завжди потрібна родина?

— А чай і карта з [вівторкового обіду](../foundations/four_questions.md#composition)? — Соломія вже тримала третю скріпку.

— Тарас бере карту без чаю. Ти чай без карти. Скріпку віддай.

**Перевір себе на інших прикладах.**

- У фотомайстерні два розміри відбитків і дві рамки з відповідними пазами. Що вибереш один раз? Чи залежить від цього колір рамки?
- Один прилад записує рівень води в сантиметрах, інший — у метрах. Обидва передали число `125`. Що має знати програма читання? Як перевіриш її на відомій висоті 1,25 м?
- У понеділок фотомайстерня працювало тільки з одним розміром. Чи варто вже тоді створювати дві фабрики?

<details markdown="1">
<summary>Звір свої рішення</summary>

Розмір відбитка має відповідати отвору рамки. Колір можна вибрати окремо. Для того самого рівня перевір, що 125 см і 1,25 м після перерахунку дають 1,25 м. Самого числа 125 замало. За єдиного фіксованого розміру можна створити обидві частини напряму.

</details>

Для двох порядків чисел достатньо й однієї функції, що повертає узгоджену пару. Тут класи показують ролі патерна. Додай третій формат — і старі фабрики можна залишити в спокої. Додай обов’язковий третій продукт, наприклад засіб перевірки формату, — і змінити доведеться кожну.

## Зі старого зошита Анни. Чий це чек?

У вправі кожен умовний провайдер видає власне підтвердження. Назви банків — позначки в навчальному прикладі. Код лише складає рядки. Справжніх платежів немає.

Друга функція має зручне значення за замовчуванням. Перед запуском скажи, якому банку належатиме чек.

```python
def charge(amount, bank="mono"):
    return f"{bank}: списано {amount} грн"


def receipt(amount, bank="mono"):
    return f"чек {bank} на {amount} грн"


print(charge(320, "privat"), "|", receipt(320))
```

```text
privat: списано 320 грн | чек mono на 320 грн
```

> 🤔 **Як думаєш:** гроші списав один банк, а чек видав інший, і Python не заперечив. Скільки разів у коді треба не забути назву банку? Як зробити, щоб її обирали **один раз**?

Платіж і чек утворюють пару. Якщо обирати їх окремо, рано чи пізно пара розпадеться. Тож оберемо відразу того, хто створює **всю пару**.

## Один об'єкт створює всю родину

```python
class MonoPayment:
    def charge(self, amount):
        return f"mono: списано {amount} грн"


class MonoReceipt:
    def render(self, amount):
        return f"🐈 чек monobank на {amount} грн"


class PrivatPayment:
    def charge(self, amount):
        return f"privat24: списано {amount} грн"


class PrivatReceipt:
    def render(self, amount):
        return f"чек ПриватБанку на {amount} грн"


class MonoFactory:
    def create_payment(self):
        return MonoPayment()

    def create_receipt(self):
        return MonoReceipt()


class PrivatFactory:
    def create_payment(self):
        return PrivatPayment()

    def create_receipt(self):
        return PrivatReceipt()


def checkout(factory, amount):            # не знає жодного банку
    payment = factory.create_payment()
    receipt = factory.create_receipt()    # та сама фабрика
    return f"{payment.charge(amount)} | {receipt.render(amount)}"


print(checkout(MonoFactory(), 175))
print(checkout(PrivatFactory(), 320))
```

> 🤔 **Як думаєш:** що заважає функції `checkout` взяти платіж monobank, а чек ПриватБанку?

```text
mono: списано 175 грн | 🐈 чек monobank на 175 грн
privat24: списано 320 грн | чек ПриватБанку на 320 грн
```

<details markdown="1">
<summary>Перевір себе</summary>

`checkout` отримує одну фабрику. Перевір, що обидва її методи справді повертають продукти одного провайдера. Спробуй підставити `MonoReceipt()` у `PrivatFactory` і подивись, чи помітить це Python.

</details>

У цьому прикладі провайдера обирають один раз. За сумісність обох продуктів відповідає конкретна фабрика.

## Коротше, коли родина проста

Класи з одним методом у Python часто зайві. Для готових пар функцій підійде словник. Він показує той самий принцип вибору родини без створення нових об’єктів продуктів.

```python
BANKS = {
    "mono": {"charge": lambda a: f"mono: списано {a} грн",
             "receipt": lambda a: f"чек monobank на {a} грн"},
    "privat": {"charge": lambda a: f"privat24: списано {a} грн",
               "receipt": lambda a: f"чек ПриватБанку на {a} грн"},
}


# банк обрано один раз
def pay(bank, amount):
    return f"{bank['charge'](amount)} | {bank['receipt'](amount)}"


print(pay(BANKS["privat"], 320))
```

```text
privat24: списано 320 грн | чек ПриватБанку на 320 грн
```

## Абстрактна фабрика: ролі й схема

| Картка | |
|---|---|
| **Намір** | Створювати **родини** пов'язаних об'єктів, які мають підходити один до одного |
| **Задача в «Смачно + Таксі»** | Платіжні провайдери: для monobank потрібні *і* платіж, *і* чек саме monobank; змішати платіж mono з чеком Приват — помилка |
| **Учасники** | `AbstractFactory` (інтерфейс: `create_payment`, `create_receipt`); `ConcreteFactory` (MonoFactory, PrivatFactory); `AbstractProduct` ×2; `ConcreteProduct` для кожної родини |
| **Коли брати** | є кілька «наборів», і об'єкти з різних наборів не можна змішувати (провайдери, теми UI, бази даних) |
| **Коли не брати** | продукт один — це Factory Method або проста фабрика |
| **Пітонічно** | фабрика може бути модулем чи словником функцій: `PROVIDERS["mono"]["payment"]()` |

**Канонічна структура GoF** — ролі, як їх називають у книгах:

```mermaid
classDiagram
    class Client
    class AbstractFactory {
        <<interface>>
        +create_product_a() AbstractProductA
        +create_product_b() AbstractProductB
    }
    class AbstractProductA {
        <<interface>>
    }
    class AbstractProductB {
        <<interface>>
    }
    Client ..> AbstractFactory
    Client ..> AbstractProductA
    Client ..> AbstractProductB
    AbstractFactory <|.. ConcreteFactory1
    AbstractFactory <|.. ConcreteFactory2
    AbstractProductA <|.. ProductA1
    AbstractProductA <|.. ProductA2
    AbstractProductB <|.. ProductB1
    AbstractProductB <|.. ProductB2
    ConcreteFactory1 ..> ProductA1
    ConcreteFactory1 ..> ProductB1
    ConcreteFactory2 ..> ProductA2
    ConcreteFactory2 ..> ProductB2
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    class ProviderFactory {
        <<interface>>
        +create_payment() Payment
        +create_receipt() Receipt
    }
    class MonoFactory
    class PrivatFactory
    class Payment {
        <<interface>>
        +charge(amount) str
    }
    class Receipt {
        <<interface>>
        +render(amount) str
    }
    ProviderFactory <|.. MonoFactory
    ProviderFactory <|.. PrivatFactory
    Payment <|.. MonoPayment
    Payment <|.. PrivatPayment
    Receipt <|.. MonoReceipt
    Receipt <|.. PrivatReceipt
    MonoFactory ..> MonoPayment
    MonoFactory ..> MonoReceipt
    PrivatFactory ..> PrivatPayment
    PrivatFactory ..> PrivatReceipt
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>З'явився третій банк. Чи зміниться <code>checkout</code>?</summary>

Ні. Потрібні два нові продукти й одна фабрика з тими самими методами.

</details>

<details markdown="1">
<summary>Тепер кожен банк мусить уміти ще й повернення коштів. Що змінюється?</summary>

Усі фабрики: кожній потрібен `create_refund`. Додати нову родину легко, а новий вид продукту дорого. Це головна ціна патерну.

</details>

<details markdown="1">
<summary>Чим це відрізняється від фабричного методу?</summary>

Фабричний метод дозволяє підкласу змінити крок створення. Абстрактна фабрика об’єднує створення сумісних продуктів. Для цього вона й сама може використовувати фабричні методи.

</details>

**Зміни одну вимогу.** Олена хоче заплатити через monobank, а чек отримати на пошту від самого «Смачно». Чи це нова родина, чи привід роз'єднати пару?

**Далі.** Фабрика віддає об'єкт одразу. А якщо його складають частинами, поки клієнт обирає страви: [будівельник](builder.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Фабричний метод (Factory Method) на Python: приклад](factory_method.md) · [Патерн Будівельник (Builder) на Python: приклад і UML](builder.md) · [Factory Method чи Abstract Factory: порівняння на Python](comparison.md)
- **Python Fundamentals:** [Патерн 2: Function Factory (Фабрика функцій)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_02_factory/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/abstract-factory)
