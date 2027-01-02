---
title: "Strategy чи State, Observer чи Mediator: порівняння патернів"
description: "Чим Strategy відрізняється від State, Command від Strategy, Observer від Mediator. Одне запитання на кожну пару й приклади на Python."
---

# Strategy чи State, Observer чи Mediator: порівняння патернів

**Коротко.** Стратегію обирає той, хто викликає, а стан змінює себе сам. Команда каже, що зробити, стратегія – яким способом. Спостерігач лише повідомляє про подію, посередник вирішує, що буде далі.

Після [розмови з Мартою Петрівною](visitor.md#packing) Анна шукає в зошиті два приклади для Соломії. Вона малює дві діаграми класів, для тарифів і для статусів замовлення, і вони виходять однакові: об'єкт тримає інший і віддає йому роботу. «То навіщо дві назви?» Максим відповідає: «Спитай не як вони влаштовані, а хто кого міняє».

## Strategy чи State: хто міняє об'єкт усередині

Обидва патерни тримають усередині об'єкт і віддають йому роботу, тож діаграми класів у них майже однакові. Різницю видно, коли запитати, хто й коли замінює цей внутрішній об'єкт.

```python
def by_distance(km):
    return 40 + 8 * km


def flat(km):
    return 90


class Delivery:
    def __init__(self, tariff):
        self.tariff = tariff                    # стратегію обрали ззовні


class Cooking:
    name = "готується"

    def next(self):
        return OnTheWay()


class OnTheWay:
    name = "в дорозі"

    def next(self):
        return self                             # далі їхати нікуди


class Order:
    def __init__(self):
        self.state = Cooking()

    def advance(self):
        self.state = self.state.next()          # стан сам називає наступний


print(Delivery(by_distance).tariff(5), Delivery(flat).tariff(5))
order = Order()
print(order.state.name, end=" → ")
order.advance()
print(order.state.name)
```

```text
80 90
готується → в дорозі
```

Тариф вибрали один раз, і він не знає про інші тарифи. Стан «готується» знає, що після нього «в дорозі». Отже: **варіанти не знають один про одного — Strategy; варіанти переходять один в одного — State**.

## Command чи Strategy: дія чи спосіб

> 🤔 **Як думаєш:** обидва патерни в Python можуть бути звичайною функцією. Що додасть диспетчерська, якщо попросить кнопку «Скасувати»?

```python
class AddDish:
    def __init__(self, cart, dish):
        self.cart, self.dish = cart, dish       # команда пам'ятає, над чим діяти

    def do(self):
        self.cart.append(self.dish)

    def undo(self):
        self.cart.remove(self.dish)


cart, history = [], []
for command in (AddDish(cart, "latte"), AddDish(cart, "croissant")):
    command.do()
    history.append(command)
print(cart)
history.pop().undo()
print(cart)
```

```text
['latte', 'croissant']
['latte']
```

Команда зберігає і дію, і її дані, тому її можна покласти в історію, у чергу чи скасувати. Стратегії все це не потрібно: її викликають, вона рахує й забуває.

## Observer чи Mediator: сповістити чи скоординувати

```python
class Kitchen:
    def __init__(self):
        self.listeners = []

    def ready(self, order):
        return [listener(order) for listener in self.listeners]     # Observer: кухня не знає, хто слухає


class Dispatcher:
    def __init__(self, couriers):
        self.free = list(couriers)

    def order_ready(self, order):               # Mediator: рішення ухвалює посередник
        return f"{self.free.pop(0)} → {order}" if self.free else f"{order}: чекає"


dispatcher = Dispatcher(["Тарас"])
kitchen = Kitchen()
kitchen.listeners += [lambda order: f"SMS: {order}", dispatcher.order_ready]
print(kitchen.ready("A-1"))
print(kitchen.ready("A-2"))
```

```text
['SMS: A-1', 'Тарас → A-1']
['SMS: A-2', 'A-2: чекає']
```

Кухня лише оголосила новину, і це Observer. Диспетчер знає, хто вільний, і вирішує, кому везти, а це вже Mediator. Вони не суперники: тут посередник підписаний на подію так само, як SMS.

## Strategy чи Template Method

Обидва змінюють частину алгоритму. Template Method робить це наслідуванням: порядок кроків у батьківському класі, а нащадок перевизначає крок. Strategy робить це композицією: крок передають як об'єкт або функцію. У Python починай зі Strategy: функцію легше підмінити в тесті, ніж створити нащадка. Template Method виправданий, коли кроків кілька й вони мають спільні дані.

## Усі одинадцять в одній таблиці

| Патерн | Одним реченням | Схожий на | Відмінність |
|---|---|---|---|
| **Chain of Responsibility** | передай далі, якщо не твоє | Decorator | ланцюжок може зупинитись; декоратор завжди передає |
| **Command** | дія як об'єкт | Strategy | команда — *що* зробити (і відмінити); стратегія — *як* обчислити |
| **Interpreter** | граматика як дерево класів | Composite | той самий Composite, але з метою обчислювати мову |
| **Iterator** | перебір без знання будови | — | вбудований у Python |
| **Mediator** | усі говорять через одного | Observer, Facade | посередник *координує* двосторонньо; фасад лише спрощує вхід |
| **Memento** | знімок стану для відкату | Command | зберігає стан, а не дію |
| **Observer** | сповісти всіх підписників | Mediator | видавець не знає, хто й що зробить |
| **State** | поведінка залежить від стану | Strategy | стан змінює себе сам |
| **Strategy** | взаємозамінний алгоритм | State, Template Method | композиція замість наслідування (Template) |
| **Template Method** | кістяк у батька, кроки в дітей | Strategy | наслідування; змінюються кроки, а не весь алгоритм |
| **Visitor** | нова операція без зміни класів | — | легко додати операцію, важко — новий вид елемента |

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Діаграми класів Strategy і State майже однакові. Яке одне запитання їх розрізнить?</summary>

Чи знають варіанти один про одного. Стан називає наступний стан, а стратегію вибирає той, хто її передав.

</details>

<details markdown="1">
<summary>Коли звичайної функції вже мало й потрібен об'єкт-команда?</summary>

Коли дію треба зберегти разом із даними: скасувати, повторити, покласти в чергу або записати в журнал.

</details>

<details markdown="1">
<summary>SMS і аналітика не залежать одна від одної. Observer чи Mediator?</summary>

Observer: кожен слухає подію сам. Посередник потрібен, коли реакції треба узгодити, наприклад вибрати одного вільного водія.

</details>

**Зміни одну вимогу.** Тариф тепер сам перемикається на нічний о 23:00. Це досі Strategy чи вже State?

**Далі.** Класи домовляються між собою. Але застосунок має ще базу, кілька входів і чужі сервіси, а жоден із цих патернів не каже, де їм жити: [архітектурні патерни](../architecture/index.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Стан (State) на Python: скінченний автомат](state.md) · [Патерн Стратегія (Strategy) на Python: приклад замість if/elif](strategy.md) · [Який патерн проєктування обрати: таблиця від проблеми](../choosing/how_to_choose.md)
- **Python Fundamentals:** [🏛️ Класи як архітектурні патерни — зміст](https://nikoriak.dev/python-fundamentals/05_oop/patterns/)
