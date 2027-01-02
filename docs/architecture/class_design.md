---
title: "Проєктування класів на Python: картка класу і приклад"
description: "Як спроєктувати класи: не копіювати таблиці, а йти від сценарію. Картка класу, об'єкт-значення, правило всередині класу, межі агрегату. Приклади з запуском."
---

# Проєктування класів на Python: картка класу і приклад

Навчальна схема бази «Смачно» готова, і Анна пише класи: по одному на таблицю, з тими самими полями. Правило «не можна повернути більше, ніж сплачено» вона ставить у функцію для сайту. У червні з'являється бот підтримки з власною функцією повернення, написаною поспіхом. У липні Ірина знаходить платіж на 155 грн, за яким повернули 180. «Перевірка ж була», каже Анна. «Була в одному з двох місць», відповідає Максим. «А хто *відповідає* за це правило?»

Анна двічі перевірила арифметику.

— Кожне повернення менше за 155. Як два правильні рішення дали неможливу суму?

> Після повернення 100 грн поклади на стіл решту. Чи можна тепер видати ще 80?

— Лишилося 55. Сам платіж має враховувати вже повернуте. Перевірю друге повернення через інший канал.

**Коротко.** Таблиці проєктують від фактів, а класи від поведінки. До класу ставлять інше питання: не «що він зберігає», а «що він вирішує і яке правило не дасть порушити». Клас, який лише тримає поля, лишає правила без господаря, і вони розходяться по функціях.

Приклади цієї сторінки продовжують один одного: запускай їх згори донизу. Це продовження [розділу про схему бази](schema_design.md): там лишилося правило про кілька рядків, яке база перевірити не може.

## Наївна спроба: клас на кожну таблицю

```python
from dataclasses import dataclass


@dataclass
class PaymentRow:                               # поля як у таблиці payments
    id: int
    order_id: int
    amount: int
    status: str


@dataclass
class RefundRow:
    payment_id: int
    amount: int


refunds = []


def refund_from_site(payment, amount):          # березень: з перевіркою
    done = sum(row.amount for row in refunds if row.payment_id == payment.id)
    if done + amount > payment.amount:
        raise ValueError("більше, ніж сплачено")
    refunds.append(RefundRow(payment.id, amount))


def refund_from_bot(payment, amount):           # червень: поспіхом
    refunds.append(RefundRow(payment.id, amount))
    payment.status = "refuned"


payment = PaymentRow(id=1, order_id=1, amount=155, status="succeeded")
refund_from_site(payment, 80)
refund_from_bot(payment, 100)
print("повернено", sum(row.amount for row in refunds), "із", payment.amount)
print("статус:", payment.status)
```

```text
повернено 180 із 155
статус: refuned
```

Повернено 180 із 155, а статус має одруківку, якої ніхто не помітив. Обидва класи коректні як *опис рядків*. Але правило не належить жодному з них, тож кожна нова функція мусить про нього пам'ятати. Мартін Фаулер назвав таку побудову анемічною моделлю: вона має, за його словами, «all of the costs of a domain model, without yielding any of the benefits» ([AnemicDomainModel](https://martinfowler.com/bliki/AnemicDomainModel.html)).

> 🤔 **Як думаєш:** хто в цій програмі *знає* все потрібне, щоб вирішити, чи можна повернути ще 100 грн? Що для цього треба знати?

## Крок 1. Сценарій і картка класу

Щоб вирішити, треба знати суму платежу і всі попередні повернення. Отже, вирішувати має той, хто знає і те, і те. Цей спосіб міркувати має ім'я й авторів. У 1989 році Кент Бек і Ворд Каннінгем запропонували записувати клас на картці з трьома рядками: «We settled on three dimensions which identify the role of an object in a design: class name, responsibilities, and collaborators» ([стаття про CRC-картки](https://c2.com/doc/oopsla89/paper.html)). Картки заповнюють не з голови, а програючи сценарій: «We start with only one or two obvious cards and start playing "what-if"».

Програймо сценарій «Олена повертає круасан за 80 грн, потім просить повернути ще 100»:

1. Хтось отримує прохання повернути 80. Хто знає, скільки сплачено? Платіж.
2. Хто знає, скільки вже повернуто? Знову платіж: повернення без платежу не існує.
3. Хто скаже «ні» на другі 100? Той, хто знає обидва числа, тобто платіж.
4. Хто перекаже гроші на картку? Не платіж: це зовнішній світ, робота адаптера.

Картка класу цієї книги (річ / знає / вміє / правила / не робить) — нащадок картки Бека й Каннінгема. Додаймо до неї рядок, який є в оригіналі: з ким клас співпрацює.

| | `Payment` |
|---|---|
| **Річ** | платіж за замовлення |
| **Знає** | суму; свої повернення |
| **Вміє** | повернути частину; сказати, скільки ще можна повернути; назвати свій статус |
| **Правила** | сума повернень не перевищує суму платежу; повернення більше за нуль |
| **Співпрацює з** | `Money` |
| **Не робить** | не ходить у банк, не пише в базу, не надсилає повідомлень |

Слова «повернення» серед класів немає: воно стало частиною платежу. Іменники з опису предметної області дають *кандидатів* у класи, а не готовий перелік.

## Крок 2. Значення, які не можна зіпсувати

Дві дрібні діри з наївної версії закриваються ще до головного класу. Сума як голе `int` дозволяє скласти гривні з кількістю страв. Статус як рядок дозволяє одруківку.

```python
from enum import StrEnum


@dataclass(frozen=True, order=True)
class Money:                                    # об'єкт-значення: порівнюють за вмістом, не змінюють
    amount: int
    currency: str = "UAH"

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("гроші не бувають від'ємними")

    def __add__(self, other):
        if self.currency != other.currency:
            raise ValueError(f"різні валюти: {self.currency} + {other.currency}")
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other):
        return Money(self.amount - other.amount, self.currency)


class PaymentStatus(StrEnum):
    SUCCEEDED = "succeeded"
    PARTLY_REFUNDED = "partly_refunded"
    REFUNDED = "refunded"


print(Money(80) + Money(75) == Money(155))
for attempt in ("Money(80) + Money(5, 'EUR')", "Money(-5)", "PaymentStatus('refuned')"):
    try:
        eval(attempt)
    except ValueError as error:
        print(f"{attempt}: {error}")
```

```text
True
Money(80) + Money(5, 'EUR'): різні валюти: UAH + EUR
Money(-5): гроші не бувають від'ємними
PaymentStatus('refuned'): 'refuned' is not a valid PaymentStatus
```

`Money` повністю розібрано в [розділі про DDD](ddd_building_blocks.md); тут важливе інше. Ми не додали перевірок у функції, а зробили неправильне значення *неможливим для створення*. Алексіс Кінг назвала цей підхід [«Parse, don't validate»](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/): перевір один раз на вході й далі передавай тип, який уже не може бути хибним.

## Крок 3. Правило живе в класі

```python
class RefundRejected(Exception):
    pass


class Payment:
    def __init__(self, id, amount: Money):
        self.id = id
        self.amount = amount
        self._refunds: list[Money] = []

    @property
    def refunded(self) -> Money:
        return sum(self._refunds, Money(0))

    @property
    def refundable(self) -> Money:
        return self.amount - self.refunded

    @property
    def status(self) -> PaymentStatus:          # статус обчислюють, а не записують
        if not self._refunds:
            return PaymentStatus.SUCCEEDED
        if self.refunded == self.amount:
            return PaymentStatus.REFUNDED
        return PaymentStatus.PARTLY_REFUNDED

    def refund(self, amount: Money):
        if amount.amount == 0:
            raise RefundRejected("повернення має бути більше за нуль")
        if amount > self.refundable:
            raise RefundRejected(f"можна повернути ще: {self.refundable.amount}")
        self._refunds.append(amount)


payment = Payment(1, Money(155))
payment.refund(Money(80))                       # сайт
try:
    payment.refund(Money(100))                  # бот
except RefundRejected as error:
    print("RefundRejected:", error)
print(payment.status, payment.refunded.amount)

payment.refund(Money(75))
print(payment.status, payment.refunded.amount)

try:
    payment.status = "refuned"
except AttributeError as error:
    print("AttributeError:", error)
```

```text
RefundRejected: можна повернути ще: 75
partly_refunded 80
refunded 155
AttributeError: property 'status' of 'Payment' object has no setter
```

Сайт і бот тепер викликають один метод, і обійти правило нема як. Зверни увагу на статус: його не можна ні записати з одруківкою, ні забути оновити, бо він *випливає* з повернень. Стан, який можна обчислити, краще не зберігати окремим полем: тоді він не розійдеться з даними.

Це і є різниця між двома видами класів. `PaymentRow` відповідав на питання «які в платежу поля». `Payment` відповідає на питання «що з платежем можна зробити і чого не можна».

## Крок 4. Де закінчується один об'єкт і починається інший

> 🤔 **Як думаєш:** повернення ми сховали всередину платежу. Чи варто так само покласти платіж усередину замовлення, а замовлення всередину клієнта?

Групу об'єктів, яку змінюють і зберігають як одне ціле, називають **агрегатом**. Ерік Еванс описує його так: «Cluster the entities and value objects into aggregates and define boundaries around each. Choose one entity to be the root of each aggregate, and allow external objects to hold references to the root only» ([DDD Reference](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf)). Питання для межі одне: **яке правило має бути правдою в мить збереження?** Вон Вернон формулює це як перше з чотирьох правил, і всі чотири видно в назвах розділів його статті «Effective Aggregate Design» ([частина I](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_1.pdf), [частина II](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_2.pdf)):

| Правило Вернона | У кафе |
|---|---|
| Model True Invariants in Consistency Boundaries | «повернення ≤ платіж» має бути правдою завжди → повернення всередині платежу |
| Design Small Aggregates | клієнт із усіма замовленнями за п'ять років був би завеликим: кожна зміна вантажить усе |
| Reference Other Aggregates by Identity | платіж тримає `order_id`, замовлення тримає `customer_id`, а не самі об'єкти |
| Use Eventual Consistency Outside the Boundary | після повернення замовлення дізнається про нього [подією](domain_events.md), а не в тій самій транзакції |

Вернон сам застерігає, що це орієнтир: про одну транзакцію на один агрегат він пише «it is a rule of thumb and should be the goal in most cases».

```mermaid
flowchart TB
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph A1["агрегат «Клієнт»"]
        Customer["Customer"]
    end
    subgraph A2["агрегат «Замовлення»"]
        Order["Order"] --- Lines["позиції"]
    end
    subgraph A3["агрегат «Платіж»"]
        Payment["Payment"] --- Refunds["повернення"]
    end
    Order -.->|customer_id| Customer
    Payment -.->|order_id| Order

    class Customer step
    class Order,Lines warning
    class Payment,Refunds decision
```

Суцільна лінія означає «частина цілого, зберігається разом». Пунктир означає «знає лише номер». Отже, на питання відповідь «ні»: слово «має» в реченні («клієнт має замовлення») ще не робить одне частиною іншого. Межу проводить правило, а не граматика.

Зв'язок зі схемою з [попереднього розділу](schema_design.md) тут прямий. Усередині агрегату в базі стоїть `ON DELETE CASCADE` (позиції зникають разом із замовленням), між агрегатами `RESTRICT`. А правило, якого `CHECK` записати не міг, отримало господаря: метод `Payment.refund`.

## Класи вже не схожі на таблиці

| У базі | У коді | Чому розійшлися |
|---|---|---|
| стовпець `amount` | клас `Money` | значення має власні правила, але не має власної таблиці |
| таблиці `payments` і `refunds` | один клас `Payment` | правило охоплює обидві |
| стовпець `status` | властивість, яку обчислюють | у базі його зберігають для запитів, у класі він випливає з даних |
| `order_id` у `payments` | поле `order_id`, а не об'єкт `Order` | інший агрегат |

Як перекласти одне в інше і коли цим узагалі варто займатися, розбирає [наступний розділ](classes_and_tables.md).

## Коли клас не потрібен

Не кожна таблиця заслуговує на клас із поведінкою, і не кожна дія на клас узагалі.

- **Довідники й прості записи.** У страви в меню є назва й ціна, а правил майже немає. Клас із полями тут чесний вибір.
- **Сценарій без правил.** Фаулер описує патерн Transaction Script: він «organizes business logic by procedures where each procedure handles a single request from the presentation» ([каталог](https://martinfowler.com/eaaCatalog/transactionScript.html)). Для простої логіки це простіше й зрозуміліше за модель з об'єктами.
- **Дія, а не річ.** Звіт про виручку нічого не пам'ятає між викликами, тож це функція. Автори «Architecture Patterns with Python» пишуть про такий випадок: «we can take advantage of the fact that Python is a multiparadigm language and just make it a function» ([розділ 1](https://www.cosmicpython.com/book/chapter_01_domain_model.html)).

Ознака, що час переходити до класу з правилами: одна й та сама перевірка з'явилася в другій функції.

!!! note "Наскільки це доведено"
    Поради цього розділу — це досвід і аргументи відомих практиків, а не результати вимірювань. Дослідження, які пов'язують будову класів із кількістю дефектів, існують, але стосуються розміру класів і зв'язків між ними, виконані на C++ і Java, і їхні висновки досі оскаржують. Тому сприймай правила як робочі орієнтири й перевіряй їх на власному коді.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому метод <code>refund</code> стоїть у <code>Payment</code>, а не в окремому класі <code>RefundService</code>?</summary>

Рішення потребує суми платежу і попередніх повернень, а їх знає платіж. Сервіс мусив би витягати ці дані назовні, і тоді будь-хто інший міг би зробити те саме без перевірки. Сервісу лишається своє: знайти платіж, викликати метод, зберегти.

</details>

<details markdown="1">
<summary>У <code>Payment</code> немає методу <code>set_status</code>. Як тоді статус змінюється?</summary>

Він не змінюється сам: змінюються повернення, а статус щоразу обчислюють із них. Так неможливий стан «статус refunded, а повернень немає».

</details>

<details markdown="1">
<summary>Чому клієнт не тримає список своїх замовлень?</summary>

Немає правила, яке мало б виконуватися для клієнта й усіх його замовлень в одну мить. А ціна була б висока: кожна зміна телефону вантажила б і блокувала всю історію. Замовлення клієнта знаходять запитом за `customer_id`.

</details>

<details markdown="1">
<summary>Двоє операторів одночасно повертають по 100 грн з одного платежу на 155. Чи зупинить їх <code>Payment.refund</code>?</summary>

Сам не зупинить: кожен процес завантажив свою копію платежу, і в кожній копії правило виконується. Потрібен ще захист під час збереження: номер версії рядка або блокування. Про це йдеться в наступному розділі.

</details>

**Зміни одну вимогу.** Ірина дозволяє повертати гроші лише протягом 14 днів після оплати. Що з'явиться в рядках «знає» і «правила» картки і хто має передати платежу сьогоднішню дату?

**Далі.** Клас і таблиці тепер різної форми, а зберегти одне в інше все одно треба. Хто перекладає, вирішує [наступний розділ](classes_and_tables.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Проєктування бази даних: від фактів до таблиць](schema_design.md) · [DDD: сутність, об'єкт-значення, агрегат](ddd_building_blocks.md) · [Service Layer](service_layer.md) · [Стан (State)](../behavioral/state.md)
- **Інші книги:** [класи в «Основах Python»](https://nikoriak.dev/python-fundamentals/05_oop/01_classes/)
- **Документація:** [`dataclasses`](https://docs.python.org/3/library/dataclasses.html) · [`enum`](https://docs.python.org/3/library/enum.html)
- **Першоджерела:** [A Laboratory For Teaching Object-Oriented Thinking (Beck, Cunningham, 1989)](https://c2.com/doc/oopsla89/paper.html) · [Effective Aggregate Design (Vernon)](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_1.pdf) · [DDD Reference (Evans)](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf) · [AnemicDomainModel (Fowler)](https://martinfowler.com/bliki/AnemicDomainModel.html) · [Parse, don't validate (Alexis King)](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/)
