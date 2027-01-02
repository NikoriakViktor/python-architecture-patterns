---
title: "SOLID принципи на Python простими словами, з прикладами"
description: "SOLID принципи на прикладах Python: SRP, OCP, LSP, ISP і DIP. Який вигляд має порушення, чим воно шкодить і як його виправити."
---

# SOLID принципи на Python простими словами, з прикладами

## Четвер. Покажи, як воно виглядатиме { #thursday }

О дев’ятій Соломія надіслала Анні фотографію двох сьогоднішніх чеків. Шістдесят і сімдесят дві гривні. Обидві машини вже повернулися на склад. Дощ почався, коли Тарас зачинив за другою ворота.

*Скажіть Марті Петрівні, що ми вклалися*, — написала Анна.

*Вона знає. Це вона тримала чеки, поки я фотографувала.*

Анна придивилася. На великому пальці Марти Петрівни синіла знайома чорнильна пляма.

Зателефонувала Марта Петрівна. Соломія саме показувала їй чернетки повідомлень для координаторів громад.

— Аню, координатор отримав «360» і питає, чи це кілограми, чи гривні. У повідомленні фонду про доставку підпиши валюту. І покажи мені текст до розсилки.

— За хвилину.

Анна глянула на годинник. [Учора](what_is_a_pattern.md#wednesday) вона вже обіцяла зробити одну річ за п’ять хвилин.

— Марто Петрівно, я передзвоню, коли матиму що показати.

### Що запропонував агент

У її запиті до агента було ще одне речення. «Передбач, що згодом можуть з’явитися інші способи сповіщення».

Агент запропонував спільну службу сповіщень. Вона діставала замовлення зі сховища, готувала текст і передавала його вибраному каналу. Для SMS був один клас, для попереднього перегляду інший. Окрема фабрика за назвою каналу вибирала, який клас створити.

Анні сподобалося, що текст складається в одному місці. Після вчорашніх трьох різних розрахунків це здалося їй особливо розумним. Вона вже поставила курсор на кнопку «Прийняти», коли Марта Петрівна надіслала ще одне повідомлення.

*І ще покажи, як виглядатиме нуль, коли за доставку платить фонд, а громаді нічого доплачувати не треба.*

Анна ввела нуль у поле номера замовлення. Схаменулася.

*А яке в мене замовлення на нуль гривень?*

Ось скорочена пропозиція агента. Фабрику опустили, щоб було видно, що саме викликається. У сховищі для прикладу є лише вчорашнє замовлення № 73. За домовленістю кожен канал, який можна передати в `deliver`, має вміти передати текст адресатові.

```python
class PreviewChannel:
    def send(self, phone, text):
        raise NotImplementedError("preview")


class NotificationService:
    def __init__(self, repository, channel):
        self.repository = repository
        self.channel = channel

    def preview(self, order_id):
        amount = self.repository.load(order_id)
        return f"{amount} грн"

    def deliver(self, order_id, phone):
        return self.channel.send(phone, self.preview(order_id))


class Orders:
    def load(self, order_id):
        return {73: 90}[order_id]


service = NotificationService(Orders(), PreviewChannel())
print(service.preview(73))
try:
    service.deliver(73, "demo")
except NotImplementedError as error:
    print(type(error).__name__, error)
```

```text
90 грн
NotImplementedError preview
```

— Максиме, ти сьогодні маєш хвилину?

— Поки в мене в майстерні ріжуть скло. А що?

— Слухай, мені треба показати Марті Петрівні, як пишеться нуль гривень. Я вже шукаю, де створити несправжнє замовлення. А потім мені треба буде підставити замість справжньої розсилки щось таке, що нічого не відправляє.

— І як успіхи?

— Маю клас, у якого єдиний метод кидає помилку. Якщо його не викликати, усе працює.

Максим засміявся. Анна теж, але за хвилину їй уже було не до сміху.

— Я ж сама просила передбачити інші канали. Якщо викину все, що агент додав, завтра Марта Петрівна попросить ще й повідомлення в чаті. І я знову копіюватиму текст. Якщо залишу, то чому я не можу показати їй три літери без номера замовлення? Я вже не знаю, що тут варто зберегти.

У слухавці зашурхотів обгортковий папір.

> На хвилину відклади код. Марта Петрівна стоїть поруч. У тебе є ручка й два чисті клаптики паперу. Що треба знати, щоб виконати обидва її прохання?

— А як ти мені вчора показала, що отримає водій? — спитав Максим.

— На серветці. Номер сімдесят три, дев’яносто гривень.

— У тебе ще є та серветка?

Анна витягла її з блокнота. На звороті написала «360 грн». Нижче — «0 грн». Сфотографувала й надіслала Марті Петрівні.

Відповідь прийшла майже відразу.

*Так. Друге краще напиши «Доставку оплатив фонд». Бо я б сама подзвонила спитати, що це за нуль.*

— Максиме, вона щойно змінила вимогу.

— Мені вже можна забирати рамку?

— Забирай. Тепер подзвоню Марті Петрівні.

Анна набрала номер.

— Марто Петрівно, якщо громада нічого не платить, бо перевізник зарахував купон, теж писати, що доставку оплатив фонд?

— Ні, за купоном так і напиши, що використано купон. А коли платимо ми, напиши «Доставку оплатив фонд». Я тобі зараз знайду приклади.

Анна обвела нуль і написала поряд ще один. Учора вона вже бачила дві однакові суми в Соломіїному блокноті. Ні, у вівторок. Дивно, як давно це було.

— Дякую. Скажіть, будь ласка, де в заявці позначено, хто оплачує доставку?

### Що Анна залишила

Зі схеми вона виписала в окремий рядок «Один текст для перегляду й відправлення». Решту закреслила.

Для початкової вимоги досить суми. Після уточнення Марти Петрівни знадобилася ще й причина нульової ціни. Її має передати той, хто знає умови замовлення. Вгадувати за сумою небезпечно.

Спробуй запустити Аннин варіант окремо. Список `outbox` записує виклики замість реальної розсилки.

```python
def sms_text(amount, reason):
    if amount > 0 and reason == "customer":
        return f"{amount} грн"
    if amount == 0 and reason == "fund":
        return "Доставку оплатив фонд"
    if amount == 0 and reason == "coupon":
        return "Використано купон"
    raise ValueError("Check amount and reason")


def deliver(phone, text, send):
    send(phone, text)


outbox = []


def record(phone, text):
    outbox.append((phone, text))


amount = 360
preview = sms_text(amount, "customer")
assert preview == "360 грн"
assert sms_text(0, "fund") == "Доставку оплатив фонд"
assert sms_text(0, "coupon") == "Використано купон"
assert outbox == []
assert sum([amount, 90]) == 450

deliver("demo", preview, record)
assert outbox == [("demo", "360 грн")]
print(preview, sms_text(0, "fund"), sms_text(0, "coupon"), sep=" | ")
```

```text
360 грн | Доставку оплатив фонд | Використано купон
```

У прикладі сума — ціле число гривень. Домовилися розглядати лише три показані випадки. Спробуй `sms_text(0, "customer")`. Що ще треба з’ясувати, перш ніж обіцяти координатору, що все оплачено?

### Відповідь Анни на пропозицію агента

Соломія попросила залишити пояснення в обговоренні змін до розсилки фонду. Анна написала «Занадто складно». Перечитала. Видалила.

> Відхиляю запропоновану схему. Для перегляду доводиться шукати замовлення, якого ще може не бути. А канал перегляду не виконує єдиного обов’язку каналу — передати повідомлення.
>
> Залишаю спільне формування тексту. Марта Петрівна може перевірити три варіанти без бази й без номера телефону. Для відправлення передаємо готовий текст і функцію відправника. Якщо додамо чат із таким самим текстом, замінимо відправника. Якщо для чату знадобляться кнопки й картинки, спочатку подивимося, що в нього справді спільного з SMS.

— А чому в тебе в тексті три `if`? — написала Соломія. — Учора ж саме від них тікали.

— Учора одне правило довелося шукати в трьох місцях. Сьогодні три різні фрази лежать поруч. Марта Петрівна щойно перевірила всі три.

**Де тут SOLID?**

| Принцип | Як Анна перевірила рішення |
|---|---|
| S · єдина відповідальність | Заміна слова в SMS не змінює суму у звіті. |
| O · відкритість до розширення | Іншого відправника з тим самим контрактом можна передати в `deliver`. Нові правила тексту все ще потребують змін у `sms_text`. |
| L · підстановка | `PreviewChannel` обіцяє відправляти, але завжди відмовляє. Його не можна підставити замість працездатного каналу. |
| I · розділення інтерфейсів | Переглядові потрібні сума й причина. Він не мусить знати про `send`. |
| D · інверсія залежностей | Код доставки очікує операцію `send(phone, text)`. Конкретний SMS-сервіс під’єднає код, який викликає `deliver`. |

**Тепер твоя зміна.** Марта Петрівна просить показувати той самий текст на екрані координатора, а після окремого підтвердження надсилати його в чат. Очисть `outbox`. Яким буде стан списку після десяти переглядів і одного підтвердження? Заміни `record` власною функцією для чату. Чи довелося редагувати `sms_text`? А якщо в чаті потрібна кнопка «Показати чек», де закінчується спільний текст?

---

Під вечір Максим надіслав фотографію порожньої рамки на кухонному столі. У склі відбивалася лампа.

*І цього разу ти в склі?* — спитала Анна.

*Цього разу я заліз під стіл, щоб мене не було видно.*

Вона збільшила фотографію. З-під столу визирав носок черевика.

*У п’ятницю о шостій?*

*О пів на шосту, якщо можеш. Хочу встигнути з тобою повечеряти до кіно.*

Анна вписала в календар «17:30». За хвилину прийшло ще одне повідомлення.

*І я вже купив лимон. Цілий. На дві твої скибки.*

[П’ятниця. Сьомий ряд](../friday.md)

### Як напис у SMS може зламати звіт

Анна дістала з архіву стару вправу про касу «Смачно». Ще до роботи у фонді вона вже пробувала додати валюту в SMS. Далі — приклади з історії кафе, які вона розбирає із Соломією. Знайди рядок, після якого ціна перестає бути числом. [Підсумок SOLID](#summary).

**Коротко.** SOLID – це п'ять принципів, які роблять класи легкими для змін: одна причина змінюватися (S), розширення без правок (O), нащадок замість батька без сюрпризів (L), вузькі інтерфейси (I), залежність від абстракцій (D).

## S — одна причина змінюватися

```python
class OrderManager:
    def __init__(self):
        self.saved = []                         # тут замість бази список

    def place(self, customer, total):
        price = round(total * 1.2)
        # Ірина: «у SMS пиши валюту»
        price = f"{price} грн"
        self.saved.append(price)
        return f"SMS {customer}: {price}"


manager = OrderManager()
print(manager.place("Олена", 300))
try:
    print("виручка:", sum(manager.saved))
except TypeError as error:
    print("TypeError:", error)
```

```text
SMS Олена: 360 грн
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

> 🤔 **Як думаєш:** помилка у звіті, а правили SMS. Хто з людей у «Смачно» може попросити змінити метод `place`? Порахуй причини.

Причин три: Ірина змінює ціну, розробник базу, а потім знову Ірина, тепер уже текст повідомлення. Поки все в одному методі, кожна зміна зачіпає решту. Розкладемо:

```python
class OrderManagerBad:                         # ❌ три причини змінюватися
    def place(self, customer, total):
        price = round(total * 1.2)             # 1) бізнес-правило ціни
        saved = f"INSERT {customer} {price}"   # 2) формат збереження
        sms = f"SMS {customer}: {price} грн"   # 3) текст сповіщення
        return price, saved, sms


def night_price(total):                        # ✅ кожна відповідальність окремо
    return round(total * 1.2)


class OrderRepository:
    def save(self, customer, price):
        return f"INSERT {customer} {price}"


class Notifier:
    def text(self, customer, price):
        return f"SMS {customer}: {price} грн"


price = night_price(300)
print(OrderManagerBad().place("Олена", 300) ==
      (price, OrderRepository().save("Олена", price), Notifier().text("Олена", price)))
```

```text
True
```

Поведінка та сама — але зміна тексту SMS більше не зачіпає клас, який рахує гроші.

## O — розширюй, не змінюючи

«Додай доставку дроном», каже Ірина. Анна знаходить функцію з тарифами й дописує гілку. Тести тарифів зелені.

```python
def fare(kind, km):
    if kind == "taxi":
        return km * 12
    elif kind == "courier":
        return 40
    elif kind == "drone":                       # дописали
        return 25 + km * 5
    raise ValueError(kind)


def minutes(kind, km):                          # інший файл, про нього забули
    if kind == "taxi":
        return km * 2
    elif kind == "courier":
        return km * 6
    raise ValueError(kind)


print(fare("drone", 5), "грн")
try:
    print(minutes("drone", 5), "хв")
except ValueError as error:
    print("ValueError:", error)
```

```text
50 грн
ValueError: drone
```

> 🤔 **Як думаєш:** як зробити, щоб новий спосіб доставки **додавали**, а не дописували в середину старих функцій?

```python
def fare_bad(kind, km):                        # ❌ новий спосіб = правка тут
    if kind == "taxi":
        return km * 12
    elif kind == "courier":
        return 40
    raise ValueError(kind)


FARES = {                                      # ✅ новий спосіб = новий рядок
    "taxi": lambda km: km * 12,
    "courier": lambda km: 40,
}
FARES["drone"] = lambda km: 25 + km * 5        # розширили, старий код не чіпали

print(fare_bad("taxi", 5), FARES["taxi"](5), FARES["drone"](5))
```

```text
60 60 50
```

Реєстр `FARES` знає лише ціну. Коли разом із нею потрібен і час, кожен спосіб стає об'єктом із двома методами, `fare` і `minutes`. Забути один із них тоді значно важче, а сама форма зветься [Стратегією](../behavioral/strategy.md).

Ціна теж є: читати реєстр довше, ніж два `if`. Поки способів два й вони не міняються, лиши `if`.

## L — нащадок має виконувати контракт батька

Анна пише клас архівного чека. Архівний чек теж чек, тож наслідування здається природним.

> 🤔 **Як думаєш:** функція `save_all` зберігає список чеків і роками працює. Що станеться, коли в список потрапить архівний, у якого зберігати заборонено?

Класичне порушення — документ «лише для читання», що успадковує документ:

```python
class Receipt:
    def __init__(self, text):
        self.text = text

    def save(self, storage):
        storage.append(self.text)


class ArchivedReceipt(Receipt):                # ❌ «є чеком», але не вміє save
    def save(self, storage):
        raise PermissionError("архівний чек змінювати не можна")


def save_all(receipts, storage):               # клієнт написаний для Receipt
    for receipt in receipts:
        receipt.save(storage)


storage = []
try:
    save_all([Receipt("№1"), ArchivedReceipt("№0")], storage)
except PermissionError as error:
    print("зламалось:", error)
```

```text
зламалось: архівний чек змінювати не можна
```

Функцію ніхто не чіпав, а вона зламалася. Слово «є» підвело: архівний чек є чеком у розмові, але не виконує того, що обіцяв клас `Receipt`.

Барбара Лісков (1987): якщо `S` — підтип `T`, то об'єкт `T` у програмі можна замінити об'єктом `S`, і програма лишиться коректною. Простіше: **код, що працює з батьком, не повинен здогадуватися, що йому підсунули нащадка.**

Чотири правила для методів нащадка:

| Правило | Означає | Порушення в «Смачно + Таксі» |
|---|---|---|
| **Передумови не посилювати** | нащадок не вимагає від клієнта більше, ніж батько | `Delivery(order_id, district)` приймає будь-який район, а `CourierDelivery` — лише Поділ |
| **Післяумови не послаблювати** | нащадок гарантує не менше, ніж батько | батько обіцяє `fare() >= 0`, нащадок повертає `None` |
| **Інваріанти зберігати** | правила цілісності батька діють і в нащадку | нащадок дозволяє від'ємний баланс |
| **Не кидати нових винятків** | лише ті, до яких готовий клієнт батька | `save()` у нащадку кидає `NotImplementedError` |

Клієнту тепер доведеться писати `if not isinstance(r, ArchivedReceipt)` — поліморфізм зламано. Виправлення — **розділити контракт**: «читати» мають усі, «зберігати» — лише ті, хто справді вміє:

```python
class ReadableReceipt:
    def __init__(self, text):
        self.text = text

    def show(self):
        return f"чек {self.text}"


class Receipt(ReadableReceipt):                # ✅ уміє більше, контракт батька цілий
    def save(self, storage):
        storage.append(self.text)


class ArchivedReceipt(ReadableReceipt):        # ✅ не обіцяє save — і не мусить
    pass


def show_all(receipts):                        # для всіх
    return [r.show() for r in receipts]


def save_all(receipts: list[Receipt], storage):  # лише для тих, хто вміє
    for receipt in receipts:
        receipt.save(storage)


storage = []
save_all([Receipt("№1"), Receipt("№2")], storage)
print(show_all([Receipt("№1"), ArchivedReceipt("№0")]), storage)
```

```text
['чек №1', 'чек №0'] ['№1', '№2']
```

Ти вже бачив порушення LSP: `FriendlyPickup` у розділі [Наслідування і поліморфізм](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/) («Нащадок, що ламає батька»).

### LSP на практиці: п'ять правил для Python

Python не перевіряє контракти під час визначення класу, тому порушити LSP тут особливо легко. Ось що саме треба перевіряти в нащадку.

> 🤔 **Як думаєш:** фабрика створює доставки за списком класів. Водій для таксі обов'язковий, тож Анна зробила його обов'язковим аргументом. Котрий із трьох класів нижче не створиться?

**1. Конструктор не вимагає більше, ніж батько.** Якщо клієнт створює об'єкти через сам клас (фабрика, реєстр, `cls(...)`), нащадок з новим обов'язковим аргументом ламає створення. Це реальний випадок з розділу про наслідування: `TaxiDelivery` додав обов'язковий `driver`.

```python
class Delivery:
    def __init__(self, order_id, district):
        self.order_id, self.district = order_id, district


class Pickup(Delivery):
    pass


class TaxiDelivery(Delivery):                       # ❌ обов'язковий driver
    def __init__(self, order_id, district, driver):
        super().__init__(order_id, district)
        self.driver = driver


class TaxiDeliveryFixed(Delivery):                  # ✅ водія призначать пізніше
    def __init__(self, order_id, district, driver=None):
        super().__init__(order_id, district)
        self.driver = driver


def create_all(classes, order_id, district):        # клієнт знає лише контракт Delivery
    for cls in classes:
        try:
            print(cls.__name__, "→", type(cls(order_id, district)).__name__)
        except TypeError as error:
            print(cls.__name__, "→ TypeError:", error)


create_all([Pickup, TaxiDelivery, TaxiDeliveryFixed], 1, "Оболонь")
```

```text
Pickup → Pickup
TaxiDelivery → TypeError: TaxiDelivery.__init__() missing 1 required positional argument: 'driver'
TaxiDeliveryFixed → TaxiDeliveryFixed
```

Якщо додаткова річ справді обов'язкова — це сигнал, що «є Delivery» тут не підходить: краще композиція (доставка **має** водія, розділ [«Принципи ООП у Python: приклади, композиція і наслідування»](oop_principles.md)) або окремий альтернативний конструктор `@classmethod`.

**2. Аргументи — не вужчі, результат — не ширший.** Метод нащадка може приймати **ширші** типи, ніж батько (контраваріантність аргументів), і повертати **вужчі** (коваріантність результату) — але не навпаки:

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    B["Tariff.cost<br>Order → Money"]
    OK1["✅ object → Money<br>приймає більше"]
    OK2["✅ Order → DiscountMoney<br>повертає підтип"]
    BAD1["❌ NightOrder → Money<br>приймає менше"]
    BAD2["❌ Order → object<br>обіцяє менше"]
    B --> OK1
    B --> OK2
    B --> BAD1
    B --> BAD2

    class B warning
    class OK1,OK2 success
    class BAD1,BAD2 error
```

Логіка проста: клієнт, що працює з `Tariff`, передає будь-яке `Order` — нащадок мусить його прийняти; і чекає `Money` — нащадок мусить її повернути.

```python
class Order:
    def __init__(self, km):
        self.km = km


class NightOrder(Order):
    def __init__(self, km, hour):
        super().__init__(km)
        self.hour = hour


class Money(int):
    pass


class Tariff:
    def cost(self, order: Order) -> Money:
        return Money(order.km * 12)


class NightTariffBad(Tariff):
    def cost(self, order: NightOrder) -> object:        # ❌ вужчий аргумент, ширший результат
        return Money(order.km * 18) if order.hour >= 23 else None


class NightTariff(Tariff):
    def cost(self, order: Order) -> Money:              # ✅ контракт батька
        hour = getattr(order, "hour", 12)               # звичайне замовлення — денне
        return Money(order.km * (18 if hour >= 23 else 12))


def total(tariff: Tariff, orders):                      # клієнт знає лише Tariff
    return sum(tariff.cost(order) for order in orders)


orders = [Order(5), NightOrder(5, 23)]
print(total(NightTariff(), orders))
try:
    total(NightTariffBad(), orders)
except AttributeError as error:
    print("AttributeError:", error)
```

```text
150
AttributeError: 'Order' object has no attribute 'hour'
```

Python запустив `NightTariffBad` без жодного попередження — помилка вилізла лише на звичайному замовленні. Статичний аналізатор знаходить її **до запуску**. Ось що каже `mypy` про клас `NightTariffBad`:

```text
error: Return type "object" of "cost" incompatible with return type "Money" in supertype "Tariff"  [override]
error: Argument 1 of "cost" is incompatible with supertype "Tariff"; supertype defines the argument type as "Order"  [override]
note: This violates the Liskov substitution principle
```

Тому анотації типів і `mypy`/`pyright` у CI — головний практичний захист LSP у Python.

**3. Жодних «обнулених» методів і нових винятків.** Нащадок, що перевизначає робочий метод на `raise NotImplementedError` / `PermissionError` / `pass`, ламає клієнтів — приклад з `ArchivedReceipt` вище. Різниця важлива: `NotImplementedError` у **абстрактному батьку** (як `Delivery.fare()` у розділі [Наслідування, поліморфізм](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/)) — нормальна заглушка «нащадок, визнач мене»; надійніше оформити її через `ABC` і `@abstractmethod`. Порушення — коли **нащадок** відбирає поведінку, яку батько вже обіцяв.

**4. Передумови не посилювати.** Батько працює одразу, а нащадок вимагає «спершу виклич `connect()`» — клієнт, написаний для батька, цього не знає.

**5. Післяумови не послаблювати.** Батько обіцяє «список водіїв, відсортований за відстанню», нащадок повертає `None` для порожнього результату чи несортований список.

Обидва правила найзручніше ловити **контрактним тестом**: одна перевірка контракту батька, яку проганяють для кожної реалізації (у pytest — `@pytest.mark.parametrize` по класах):

> 🤔 **Як думаєш:** чотири класи нижче мають той самий метод `nearest`. Котрі з них зламають код, написаний для першого?

```python
class DriverFinder:
    DRIVERS = {"Тарас": 3.1, "Марія": 1.2, "Олексій": 6.0}

    def nearest(self, max_km):
        """Контракт: список імен, відсортований за відстанню; порожній, якщо нікого."""
        found = [(km, name) for name, km in self.DRIVERS.items() if km <= max_km]
        return [name for km, name in sorted(found)]


class CachedFinder(DriverFinder):                   # ❌ посилена передумова
    def __init__(self):
        self.ready = False

    def connect(self):
        self.ready = True

    def nearest(self, max_km):
        if not self.ready:
            raise RuntimeError("спершу викличте connect()")
        return super().nearest(max_km)


class FastFinder(DriverFinder):                     # ❌ послаблена післяумова
    def nearest(self, max_km):
        found = [name for name, km in self.DRIVERS.items() if km <= max_km]
        return found or None                        # несортовано і None замість []


class LazyFinder(DriverFinder):                     # ✅ підключається сам
    def __init__(self):
        self.ready = False

    def nearest(self, max_km):
        self.ready = True                           # передумову виконує сам
        return super().nearest(max_km)


def check_contract(finder):                         # контрактний тест
    try:
        assert finder.nearest(5) == ["Марія", "Тарас"], "не відсортовано"
        assert finder.nearest(0.5) == [], "порожній результат має бути []"
        return "✅ контракт виконано"
    except (AssertionError, RuntimeError) as error:
        return f"❌ {type(error).__name__}: {error}"


for cls in (DriverFinder, CachedFinder, FastFinder, LazyFinder):
    print(f"{cls.__name__:12}", check_contract(cls()))
```

```text
DriverFinder ✅ контракт виконано
CachedFinder ❌ RuntimeError: спершу викличте connect()
FastFinder   ❌ AssertionError: не відсортовано
LazyFinder   ✅ контракт виконано
```

Контрактний тест — те, що перетворює LSP з поради на перевірку: нова реалізація (`PostgresFinder`, `FakeFinder` для тестів) додається до списку класів і автоматично проходить ту саму перевірку. Саме так тестують адаптери портів у чистій архітектурі (розділ [«Чиста архітектура на Python: шари, порти, адаптери»](clean_architecture.md)).

**Чеклист LSP для Python:**

| Перевір | Ознака порушення | Інструмент |
|---|---|---|
| конструктор | новий обов'язковий аргумент у нащадка | значення за замовчуванням, композиція, `@classmethod` |
| типи аргументів і результату | нащадок звужує аргумент або розширює результат | анотації + `mypy`/`pyright` у CI (`[override]`) |
| винятки | нащадок кидає те, чого не кидав батько; `pass` замість дії | розділити інтерфейс (ISP), як `ReadableReceipt` |
| передумови | «спершу виклич X», вужчий діапазон значень | нащадок виконує передумову сам |
| післяумови й інваріанти | `None` замість `[]`, втрачене сортування, від'ємний баланс | контрактний тест для всіх реалізацій |
| клієнтський код | `if isinstance(obj, ChildClass)` у бізнес-логіці | будь-яке з вищезгаданого — шукай, який контракт зламано |
| глибока ієрархія | 3+ рівні наслідування заради повторного використання | `typing.Protocol` — контракт поведінки без ієрархії |

## I — вузькі інтерфейси

Ірина хоче оплату карткою, частинами й повернення грошей. Анна описує «справжній» спосіб оплати й додає готівку:

```python
from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount): ...

    @abstractmethod
    def refund(self, amount): ...

    @abstractmethod
    def installments(self, amount, months): ...


class Cash(PaymentMethod):
    def pay(self, amount):
        return f"готівка −{amount}"


try:
    print(Cash().pay(120))
except TypeError as error:
    print("TypeError:", error)
```

```text
TypeError: Can't instantiate abstract class Cash without an implementation for abstract methods 'installments', 'refund'
```

> 🤔 **Як думаєш:** готівкою не платять частинами. Дописати в `Cash` два порожні методи, щоб Python замовк, чи змінити контракт? Скільки методів насправді викликає каса?

```python
from typing import Protocol


class Payable(Protocol):                       # ✅ кожному клієнту — свій контракт
    def pay(self, amount: int) -> str: ...


class Refundable(Protocol):
    def refund(self, amount: int) -> str: ...


class Card:                                    # уміє обидва
    def pay(self, amount):
        return f"картка −{amount}"

    def refund(self, amount):
        return f"картка +{amount}"


class Cash:                                    # уміє лише платити — і не мусить
    def pay(self, amount):                     # писати порожній refund()
        return f"готівка −{amount}"


def checkout(method: Payable, amount):
    return method.pay(amount)


def cancel(method: Refundable, amount):
    return method.refund(amount)


print(checkout(Cash(), 120), "|", checkout(Card(), 120), "|", cancel(Card(), 120))
```

```text
готівка −120 | картка −120 | картка +120
```

Один «жирний» інтерфейс `PaymentMethod` з `pay`, `refund`, `split`, `installments` змусив би `Cash` реалізувати три заглушки, що кидають винятки, — а це вже порушення L.

## D — залежи від абстракцій

Останнє прохання від самої Анни: порахувати суму замовлення на ноутбуці, у потязі, без інтернету.

```python
class PostgresRepository:
    def __init__(self):
        raise ConnectionError("бази немає")     # у потязі так і буде

    def save(self, customer, total): ...


class OrderService:
    def __init__(self):
        self.repo = PostgresRepository()        # сам обрав, з чим працювати

    def place(self, customer, price, qty):
        total = price * qty
        self.repo.save(customer, total)
        return total


try:
    print(OrderService().place("Олена", 120, 2))
except ConnectionError as error:
    print("ConnectionError:", error)
```

```text
ConnectionError: бази немає
```

> 🤔 **Як думаєш:** щоб помножити 120 на 2, база не потрібна. Який один рядок заважає?

```python
class OrderService:
    def __init__(self, repo):                   # дають ззовні будь-що з методом save
        self.repo = repo

    def place(self, customer, price, qty):
        total = price * qty
        self.repo.save(customer, total)
        return total


class MemoryRepository:
    def __init__(self):
        self.rows = []

    def save(self, customer, total):
        self.rows.append((customer, total))


repo = MemoryRepository()
print(OrderService(repo).place("Олена", 120, 2), repo.rows)
```

```text
240 [('Олена', 240)]
```

Модулі високого рівня (правила бізнесу) не залежать від модулів низького рівня (база, SMS). Обидва залежать від абстракції, яку **визначає високий рівень**. Це рівно те, що зроблено в чистій архітектурі (розділ [«Чиста архітектура на Python: шари, порти, адаптери»](clean_architecture.md)): `PlaceOrder` оголошує порт `OrderRepository`, а `SqliteOrderRepository` його реалізує.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph BEFORE ["без інверсії"]
        P1["PlaceOrder"] --> S1["SqliteRepository"]
    end
    subgraph AFTER ["з інверсією"]
        P2["PlaceOrder"] --> I2["OrderRepository<br>порт"]
        S2["SqliteRepository"] --> I2
    end
    BEFORE ~~~ AFTER

    class P1,P2 warning
    class S1 error
    class I2 success
    class S2 step
```

Стрілка від `SqliteRepository` тепер іде **до** абстракції — залежність «інвертовано».

## Усі п'ять в одній таблиці { #summary }

П'ять принципів Роберта Мартіна. Кожен — короткою фразою і ознакою порушення в коді:

| Принцип | Суть | Ознака порушення | Патерни, що допомагають |
|---|---|---|---|
| **S** — Single Responsibility | у класу одна причина змінюватися | клас `OrderManager` рахує ціну, пише в базу й шле SMS | Facade, Command, Service Layer |
| **O** — Open/Closed | відкритий для розширення, закритий для зміни | новий тариф = новий `elif` у старій функції | Strategy, Decorator, Observer, Template Method |
| **L** — Liskov Substitution | нащадок можна підставити замість батька | нащадок кидає `NotImplementedError` чи змінює зміст методу | правильні ієрархії, композиція |
| **I** — Interface Segregation | багато вузьких інтерфейсів краще за один широкий | клас реалізує 10 методів, з яких потрібні 2 | Adapter, `Protocol` з 1–2 методами |
| **D** — Dependency Inversion | залежи від абстракцій, а не від конкретики | `OrderService` сам створює `PostgresRepository()` | Factory, Dependency Injection, Repository |

Принципи допомагають знайти причину болю, а не прикрасити код. Скрипт на сто рядків, який ніхто не міняє, може порушувати всі п'ять і бути добрим скриптом.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Клас має десять методів. Чи порушує він S?</summary>

Кількість методів нічого не доводить. Питай, скільки різних людей чи причин змушують його змінювати. Десять методів про одну річ можуть мати одну причину.

</details>

<details markdown="1">
<summary>Чому заглушка <code>refund()</code> з <code>raise NotImplementedError</code> у <code>Cash</code> порушує одразу два принципи?</summary>

Контракт завеликий для готівки, це I. А код, який викликає `refund` для будь-якої оплати, зламається саме на цьому нащадку, це L.

</details>

<details markdown="1">
<summary>Сервіс отримує репозиторій через конструктор, але в його методі є <code>if isinstance(repo, PostgresRepository)</code>. Чи дотримано D?</summary>

Ні. Об'єкт передали ззовні, але сервіс досі залежить від конкретного класу. Передати залежність і залежати від абстракції – різні речі.

</details>

**Зміни одну вимогу.** Ірина просить надсилати чек ще й поштою, але лише для замовлень понад 1000 грн. Котрий із класів цього розділу зміниться, а котрі не мають про це дізнатися?

**Далі.** У реєстрі тарифів замість класів стояли функції. Коли цього досить, а коли потрібен клас: [функція замість класу](functions_instead_of_classes.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Принципи ООП у Python: приклади, композиція і наслідування](oop_principles.md) · [Чиста архітектура на Python: шари, порти, адаптери](clean_architecture.md) · [Чистий код на Python: запахи коду й антипатерни](../choosing/clean_code.md)
- **Python Fundamentals:** [SOLID на класах розділу ООП](https://nikoriak.dev/python-fundamentals/05_oop/patterns/solid_principles/) · [Наслідування, поліморфізм: таксі, кур'єр, самовивіз](https://nikoriak.dev/python-fundamentals/05_oop/03_inheritance_polymorphism/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html) · [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)
