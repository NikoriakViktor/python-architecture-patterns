---
title: "Патерн Спостерігач (Observer) на Python: події і підписки"
description: "Патерн Спостерігач (Observer) на Python: одна подія, багато реакцій. Підписка, відписка, помилки підписників, UML і список функцій."
---

# Патерн Спостерігач (Observer) на Python: події і підписки

## Понеділок. Кого покликати? { #crates }

[Після неділі](../sunday.md) Анна першою прийшла у фонд. У проході ще стояли [п’ятничні ящики](../architecture/domain_events.md#friday). О десятій їх забрали. Соломія полічила порожню тару разом із водієм і зняла з дошки папірець.

— У четвер ми вже навчилися записувати, що сталося, — сказала Анна. — Я попрошу агента додати до підтвердження дві дії. Записати в журнал і прибрати з дошки.

— А до обіду я ще хочу бачити кожне повернення тари, — попросила Марта Петрівна. — Звірю з пекарнею. Після обіду вже не треба.

— Тоді третя дія. О дванадцятій вимкнемо.

— Хто вимкне? — спитала Соломія.

Анна вже набирала «якщо зараз до дванадцятої», коли Марта Петрівна гукнула з дверей, що з пекарні передзвонять і вона сама скаже, коли закінчить.

Анна стерла умову. У четвер у них уже були два обробники. А сьогодні, щоб додати третій на годину, вона знову полізла міняти той самий перелік у коді.

— Я можу винести перелік в іншу функцію. Але тоді мені щоразу доведеться переписувати іншу функцію. Як узагалі когось покликати, якщо ти не знаєш кого?

> Зупинись. Що у цій кімнаті змінилося б, якби Марта Петрівна закінчила звірку на годину раніше? Чи довелося б водієві заново лічити ящики?

Соломія показала їй аркуш біля чайника.

— Ти сьогодні обідаєш з усіма?

— Ага.

— То впиши себе. Я вчорашні імена витерла.

Анна вписала своє. Повернулася й дописала поряд на полях «Хто хоче знати про тару».

— Коли Марта Петрівна закінчить, вона викреслить себе. А ми щоразу візьмемо тих, хто є в списку на цю мить. От чого мені бракувало в четвер. Я знала, що робити з новиною, але вирішила наперед, хто завжди її слухатиме.

Це **Спостерігач (Observer)**. Видавець повідомляє зареєстрованих слухачів. Підписники можуть приєднуватися й відписуватися. Подія відповідає на питання «Що сталося?», підписка — «Хто хоче про це знати?».

### Де закінчується відповідальність кожного

Анна розклала пропозицію агента на столі. В одній картці він запропонував записати перевірку кількості четвертим підписником.

— Уяви, що я його відписала, — сказала Соломія.

— Тоді ми можемо підтвердити шість ящиків, коли водій узяв п’ять. Ні. Перевірка залишається там, де ми вирішуємо, чи відбулася **повна** передача.

| Якщо зміниться… | Де шукати зміну |
|---|---|
| Що вважати повною передачею | Предметний шар. У вправі кількості мають збігатися |
| Коли оголошувати результат | Прикладний шар. Спершу підтвердити, потім сповістити |
| Де показувати результат | Адаптер. Дошку можна замінити екраном |
| Хто зараз слухає | Склад підписників. Це можна змінити під час роботи |

**Спробуй передбачити.** У вправі два слухачі. Дошка відписується після партії A. Скільки записів матиме кожен після B? Чи з’явиться десь C? Числа умовні.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Collected:
    batch: str
    count: int


def confirm(batch, expected, counted):
    if counted != expected:
        raise ValueError("count mismatch")
    return Collected(batch, counted)


def announce(event, listeners):
    for listen in tuple(listeners):
        listen(event)


log, board = [], []
listeners = [log.append, board.append]
announce(confirm("A", 6, 6), listeners)
listeners.remove(board.append)
announce(confirm("B", 2, 2), listeners)
assert [e.batch for e in log] == ["A", "B"]
assert [e.batch for e in board] == ["A"]
try:
    announce(confirm("C", 6, 5), listeners)
except ValueError:
    pass
assert len(log) == 2
print(len(log), len(board))
```

```text
2 1
```

Це окремий дослід у пам’яті. Якщо слухач кине виняток, цикл зупиниться. Обов’язковий журнал, який має пережити збій, не можна довірити лише такому списку. Згадай [транзакцію й вихідну чергу](../architecture/unit_of_work.md#olena).

**Перенеси в іншу галузь.** На гідропості нове вимірювання отримують графік і архів. Чи має відписка графіка вимикати перевірку одиниць вимірювання? Де заміниш спосіб отримання показів із файлу на прилад? Спочатку поясни без назв патернів.

[Після обіду. Чи можна з підсумку відновити заявку?](../architecture/cqrs_and_events.md#summary)

## Зі старого зошита Анни. Табло у «Смачно»

Коли замовлення виїжджало, клієнт мав отримати SMS. У першому варіанті Анна викликала відправлення просто зі зміни статусу. Потім додали табло. Перед запуском знайди дію, яка завадить іншій виконатися.

```python
def send_sms(order):
    raise ConnectionError("SMS-сервіс не відповідає")


def update_board(order):
    print("табло:", order["status"])


def ship(order):
    order["status"] = "в дорозі"
    send_sms(order)
    # і ще три рядки нижче
    update_board(order)


order = {"id": 7, "status": "готується"}
try:
    ship(order)
except ConnectionError as error:
    print("ConnectionError:", error)
print("статус:", order["status"], "| табло мовчить")
```

```text
ConnectionError: SMS-сервіс не відповідає
статус: в дорозі | табло мовчить
```

> 🤔 **Як думаєш:** замовлення знає про SMS, табло й аналітику. Чи мусить воно знати? Що змінити, щоб нову реакцію додавали, не відкриваючи `ship`?

Замовлення має лише оголосити: «мій статус змінився». Хто це почує, його не обходить. Хто хоче чути, підписується сам.

## Оголосити, а не обдзвонювати

**Класична ООП-форма** — з інтерфейсом і **pull-моделлю** (підписник отримує посилання на видавця й сам читає, що йому потрібно):

```python
from abc import ABC, abstractmethod


class Observer(ABC):
    @abstractmethod
    def update(self, order): ...


class Subject:
    def __init__(self):
        self._observers = []

    def attach(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self):
        for observer in self._observers:
            observer.update(self)


class Order(Subject):
    def __init__(self, customer):
        super().__init__()
        self.customer, self._status = customer, "нове"

    @property
    def status(self):
        return self._status

    def set_status(self, status):
        self._status = status                # спершу оновити стан…
        self.notify()                        # …потім сповістити


class AppScreen(Observer):
    def update(self, order):
        print(f"[застосунок] {order.customer}: {order.status}")


class SmsAlert(Observer):
    def update(self, order):
        if order.status == "в дорозі":       # реагує лише на свій випадок
            print(f"[sms] {order.customer}, кур'єр уже їде!")


order = Order("Олена")
screen, sms = AppScreen(), SmsAlert()
order.attach(screen)
order.attach(sms)
order.set_status("готується")
order.set_status("в дорозі")
order.detach(sms)
order.set_status("доставлено")
```

> 🤔 **Як думаєш:** статус змінився на «готується». Що надрукує `SmsAlert`?

```text
[застосунок] Олена: готується
[застосунок] Олена: в дорозі
[sms] Олена, кур'єр уже їде!
[застосунок] Олена: доставлено
```

<details markdown="1">
<summary>Перевір себе</summary>

Нічого. Його теж сповістили, але він сам вирішує, на який статус реагувати.

</details>

Видавець і підписники разом звуться патерном **спостерігач**. Збій одного підписника все ще може обірвати решту, і до цього повернемося в питаннях нижче.

## Коротше: функції замість класів

**Пітонічна форма** — підписники є просто функціями, події мають назви, а дані передаються аргументами (**push-модель**):

```python
from collections import defaultdict
from typing import Callable

Handler = Callable[..., None]


class Events:
    def __init__(self):
        self._handlers: dict[str, list[Handler]] = defaultdict(list)

    def on(self, event, handler=None):
        if handler is None:                      # дозволяє писати @events.on("...")
            return lambda func: self.on(event, func)
        self._handlers[event].append(handler)
        return handler

    def off(self, event, handler):
        self._handlers[event].remove(handler)

    def emit(self, event, **data):
        for handler in self._handlers[event]:
            handler(**data)


events = Events()


@events.on("order_shipped")
def to_app(customer, driver):
    print(f"[застосунок] {customer}: везе {driver}")


@events.on("order_shipped")
def to_analytics(customer, driver):
    print(f"[аналітика] +1 поїздка водія {driver}")


events.emit("order_shipped", customer="Олена", driver="Тарас")
events.off("order_shipped", to_analytics)
events.emit("order_shipped", customer="Марко", driver="Марія")
```

```text
[застосунок] Олена: везе Тарас
[аналітика] +1 поїздка водія Тарас
[застосунок] Марко: везе Марія
```

## Три важливі нюанси

**1. Push чи pull.**

| Модель | Що передає видавець | Плюс | Мінус |
|---|---|---|---|
| **Push** | усі дані події аргументами: `emit("shipped", customer=..., driver=...)` | підписник не знає видавця | нове поле → зміна сигнатури всіх підписників |
| **Pull** | лише посилання на себе: `update(self)` | підписник бере тільки те, що йому треба | підписник залежить від інтерфейсу видавця |

**2. Висячі посилання.** Видавець тримає підписників у списку, тож збирач сміття їх не видалить, навіть коли решта програми про них забула, — витік пам'яті. Модуль `weakref` тримає **слабкі посилання**, які не заважають видаленню:

```python
import gc
import weakref


class Screen:
    def update(self, status):
        print("екран:", status)


strong, weak = [], weakref.WeakSet()
screen1, screen2 = Screen(), Screen()
strong.append(screen1)
weak.add(screen2)

del screen1, screen2                       # екрани закрили
gc.collect()
print("звичайний список тримає:", len(strong))
print("WeakSet тримає:", len(weak))
```

```text
звичайний список тримає: 1
WeakSet тримає: 0
```

**3. Цілісність стану.** Викликай `notify()` **після** того, як стан повністю оновлено (як у `set_status` вище). Якщо сповістити посередині зміни, підписник прочитає наполовину оновлений об'єкт.

## Спостерігач: ролі й схема

| Картка | |
|---|---|
| **Намір** | Зв'язок «один до багатьох»: коли змінюється один об'єкт (видавець), усі підписники отримують сповіщення автоматично |
| **Задача в «Смачно + Таксі»** | Статус замовлення змінився на «в дорозі». Треба: показати клієнту в застосунку, надіслати SMS, оновити табло ресторану, записати в аналітику. Замовлення не має знати про жодного з них |
| **Учасники** | `Subject` / видавець (список підписників, `attach`, `detach`, `notify`); `Observer` / підписник (`update`); конкретні видавці й підписники |
| **Коли брати** | одна подія — багато незалежних реакцій, і список реакцій змінюється; UI, що оновлюється при зміні моделі; доменні події |
| **Коли не брати** | реакція одна й постійна — просто виклич її; ланцюжки сповіщень, у яких важко зрозуміти, хто що змінив |
| **Пітонічно** | список функцій зворотного виклику (callbacks); сигнали Django (`post_save`); Message Bus (розділ [«Архітектурні патерни на Python: Repository, DDD, CQRS та інші»](../architecture/index.md)) |
| **Шар** | сутності генерують події, адаптери підписуються |

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Subject {
        -list~Observer~ observers
        +attach(observer)
        +detach(observer)
        +notify()
    }
    class Observer {
        <<interface>>
        +update(subject)
    }
    class ConcreteSubject {
        -state
        +get_state()
    }
    Subject <|-- ConcreteSubject
    Subject o-- "0..*" Observer
    Observer <|.. ConcreteObserverA
    Observer <|.. ConcreteObserverB
    ConcreteObserverA ..> ConcreteSubject : читає стан
```

**У «Смачно + Таксі»:**

```mermaid
sequenceDiagram
    participant O as Order
    participant A as AppScreen
    participant S as SmsAlert
    participant B as Analytics
    Note over O: status = "в дорозі"
    O->>O: notify()
    loop кожен підписник
        O->>A: update(order)
        A->>O: order.status
        O->>S: update(order)
        O->>B: update(order)
    end
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Перший підписник кинув виняток. Чи дізнаються решта?</summary>

Ні: цикл `notify` обірветься. Якщо реакції незалежні, лови помилку кожного підписника окремо й записуй її в журнал.

</details>

<details markdown="1">
<summary>Що буде, якщо підписати ту саму функцію двічі?</summary>

`Subject.attach` другу підписку проігнорує. `Events.on` такої перевірки не має, тож функція спрацює двічі.

</details>

<details markdown="1">
<summary>Підписник відписується просто під час сповіщення. Яка тут пастка?</summary>

Список коротшає посеред циклу, і наступного підписника пропустять. Проходь по копії: `for observer in list(self._observers)`.

</details>

**Зміни одну вимогу.** Ірина просить, щоб SMS надсилали лише після запису замовлення в базу. Хто має оголошувати подію і коли? Повна відповідь: [доменні події](../architecture/domain_events.md).

**Далі.** Підписники реагують на статус. А якщо від статусу залежить поведінка самого замовлення: [стан](state.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Посередник (Mediator) на Python: приклад і UML](mediator.md) · [Domain Events і Outbox на Python: події без втрат](../architecture/domain_events.md)
- **Python Fundamentals:** [Патерн 1: Callback (Зворотний виклик)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_callback/)
- **Документація Python:** [`weakref`](https://docs.python.org/3/library/weakref.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/observer)
