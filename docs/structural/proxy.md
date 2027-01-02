---
title: "Патерн Проксі (Proxy, Заступник) на Python: кеш і доступ"
description: "Патерн Проксі (Proxy, або Заступник) на Python: кеш, права доступу й відкладене створення перед справжнім об'єктом. Приклад і UML."
---

# Патерн Проксі (Proxy, Заступник) на Python: кеш і доступ

## Понеділок. Хто телефонував п’ятдесят перший раз? { #menu-calls }

— [Зберігала](flyweight.md#one-taxi), — відповіла Анна Ірині. — Я сама п’ятдесят разів відкривала сторінку. До партнера пішов один запит.

— А він надіслав мені п’ятдесят один рядок.

Анна вже набирала «нехай перевірять лічильник», коли Соломія показала їй телефон.

— Я теж п’ятдесят разів відкривала. Ти ж просила перевірити, чи однакові ціни.

— Дай гляну, який у тебе браузер.

— Я в боті.

Анна стерла відповідь.

Відтвори перевірку в одному сеансі Python. Усі п’ять блоків виконуються по черзі. Справжніх запитів у мережу немає. Сторінка розділяє страви рискою, бот показує кожну з нового рядка. Запам’ятай ці дві функції. До кінця уроку ми їх більше не редагуватимемо.

```python
def menu_page(source, restaurant):
    return " | ".join(source.menu(restaurant))


def bot_menu(source, restaurant):
    return "\n".join(source.menu(restaurant))


class PartnerMenuAPI:
    def __init__(self):
        self.requests = 0
        self.catalog = {"Podil": ("Margherita", "Pepperoni"),
                        "Park": ("Tea",)}

    def menu(self, restaurant):
        self.requests += 1
        return self.catalog[restaurant]


api = PartnerMenuAPI()
saved_pages = {}
for _ in range(50):
    if "Podil" not in saved_pages:
        saved_pages["Podil"] = menu_page(api, "Podil")
    bot_menu(api, "Podil")

print(api.requests)
```

```text
51
```

— Дам боту збережену сторінку, — сказала Анна.

— Разом із рисками?

— Тоді збережу для нього окремо.

— А коли ресторан прибере піцу, кому з нас дістанеться старе меню?

Анна намалювала два прямокутники. В одному написала «сторінка», у другому «бот». Провела між ними стрілку й закреслила.

— Якщо віддам вам одну готову відповідь, доведеться комусь змінити вигляд меню. Якщо залишу дві, матиму дві версії правди. Я хочу, щоб обидва клієнти питали як завжди, а до ресторану дійшло одне запитання. Де воно взагалі може бути одним, якщо вони відкривають різні речі?

За хвилину Соломія нагадала, що їй час до кав’ярні. Анна залишила обидва прямокутники порожніми всередині, крім назв.

> Прикрий долонею все, що стоїть перед `source.menu(restaurant)` у двох функціях. У якому місці страви ще не стали ні сторінкою, ні повідомленням?

О 18:45 Соломія надіслала фотографію порожнього стільця навпроти. «Встигла першою». За мить прийшла друга. На стільці вже лежала куртка Тараса.

«Він прийшов о пів на сьому й пішов по квіти. Я спитала в баристи, який сьогодні пиріг. Вона навіть не пішла на кухню. Каже, Тарас уже питав».

Анна перечитала останнє речення.

— Бариста ж не дала Соломії чужий чек. Вона запам’ятала, що сьогодні печуть.

Анна провела від прямокутників дві лінії до слова `menu`.

— Ось де вони ще просять те саме. Дам обом одне джерело з тим самим методом. Воно збереже самі страви. А як їх показувати, кожен уже знає.

## Замінник із тим самим інтерфейсом

Підстав замість `api` один спільний об’єкт. Скільки разів він звернеться до партнера за сто викликів? Чому важливо створити його до циклу?

```python
class CachedMenu:
    def __init__(self, source):
        self.source = source
        self.entries = {}

    def menu(self, restaurant):
        if restaurant not in self.entries:
            self.entries[restaurant] = self.source.menu(restaurant)
        return self.entries[restaurant]

    def invalidate(self, restaurant):
        self.entries.pop(restaurant, None)


api = PartnerMenuAPI()
shared = CachedMenu(api)
for _ in range(50):
    page = menu_page(shared, "Podil")
    chat = bot_menu(shared, "Podil")

print(page)
print(chat)
print(api.requests)
```

```text
Margherita | Pepperoni
Margherita
Pepperoni
1
```

### А якщо копію вже не можна показувати?

Ірина попросила на хвилину уявити, що договір із «Подолом» щойно закінчився.

— Я приберу ресторан зі списку дозволених у сервісі партнера, — сказала Анна.

— А ти зараз до нього звернулася?

Анна глянула на одиницю під двома різними меню.

— Ні. Виходить, що краще я запам’ятовую, то рідше перевіряю дозвіл.

Вона згадала читальну залу. Якщо папка вже лежить на столі бібліотекаря, чи можна віддати її наступному читачеві без перевірки перепустки?

— Спершу перевірю, чи маю право відповісти. Навіть якщо відповідь уже в мене.

Залиш у кеші попереднє меню. Дозволь сторінці прочитати його, відклич дозвіл і спробуй прочитати через бота.

```python
class GuardedMenu:
    def __init__(self, source, allowed):
        self.source = source
        self.allowed = allowed

    def menu(self, restaurant):
        if restaurant not in self.allowed:
            raise PermissionError(restaurant)
        return self.source.menu(restaurant)


allowed = {"Podil"}
guard = GuardedMenu(shared, allowed)
print(menu_page(guard, "Podil"))
allowed.remove("Podil")
try:
    bot_menu(guard, "Podil")
except PermissionError:
    print("denied")
else:
    raise AssertionError("access should have been denied")
print(api.requests)
```

```text
Margherita | Pepperoni
denied
1
```

Множина `allowed` тут моделює чинні договори для одного застосунку. Метод перевіряє її під час кожного виклику. Клієнт, як і раніше, просить меню. Відмову тут перехоплює тест. У застосунку для неї потрібна обробка помилок на межі інтерфейсу.

### Скільки коштує зачинена читальна зала?

— А скільки разів ти вже створила клієнт партнера, перш ніж комусь відмовила? — спитала Ірина.

Анна знайшла рядок `api = PartnerMenuAPI()`.

— Один раз. Навіть якби сьогодні нікого не впустили.

Увечері Максим надіслав їй маленькі копії трьох фотографій лавки. Анна торкнулася третьої. Тільки тепер на екрані з’явився індикатор завантаження.

«Чому на третій так довго видно квадратики?»

«Ти ж попросила оригінал тільки зараз».

Анна вже тяглася відкрити першу. Зупинилася.

— Мені потрібен спосіб дістати оригінал, коли я його попрошу. Для меню так само. Передам `connect` без дужок. Нехай той, хто отримає перше дозволене запитання, сам поставить дужки.

Тепер вона впізнала спільне в трьох рішеннях. Клієнт бачить звичний метод, а об’єкт перед сервісом вирішує, чи треба передавати виклик і коли. Це **Заступник (Proxy)**.

### Три рішення в одному виклику

Починаємо з порожнього кешу. Спочатку «Парк» не має договору. Потім обидва клієнти сто разів на двох запитують «Поділ». Нарешті «Парк» отримує дозвіл. Перед запуском запиши для кожного етапу два числа — скільки створено сервісів і скільки разів у них запитали меню.

```python
class LazyMenu:
    def __init__(self, factory):
        self.factory = factory
        self.instance = None

    def menu(self, restaurant):
        if self.instance is None:
            self.instance = self.factory()
        return self.instance.menu(restaurant)


created = []


def connect():
    service = PartnerMenuAPI()
    created.append(service)
    return service


lazy = LazyMenu(connect)
cache = CachedMenu(lazy)
contracts = {"Podil"}
source = GuardedMenu(cache, contracts)

try:
    menu_page(source, "Park")
except PermissionError:
    print("denied", len(created))
else:
    raise AssertionError("Park has no contract")

for _ in range(50):
    menu_page(source, "Podil")
    bot_menu(source, "Podil")

print(len(created), created[0].requests)
contracts.add("Park")
print(bot_menu(source, "Park"))
print(len(created), created[0].requests)
```

```text
denied 0
1 1
Tea
1 2
```

Після відмови маємо **0 і 0**. Після ста дозволених звернень до одного меню — **1 і 1**. Інший ресторан потребує нового запиту, але той самий сервіс може його виконати. Виходить **1 і 2**.

`LazyMenu` запам’ятовує створений сервіс. `CachedMenu` зберігає відповіді за назвами ресторанів. `GuardedMenu` щоразу перевіряє договір. Змінювали лише те, який об’єкт передаємо в `menu_page` і `bot_menu`.

### Торт уже є. Чому його немає на сторінці?

Уяви, що кухня щойно додала торт. Передбач обидва рядки меню. Хто має повідомити кешу про зміну?

```python
created[0].catalog["Park"] = ("Tea", "Cake")
print(menu_page(source, "Park"))
cache.invalidate("Park")
print(menu_page(source, "Park"))
print(len(created), created[0].requests)
```

```text
Tea
Tea | Cake
1 3
```

У вправі `invalidate` викликаємо вручну. У застосунку це може зробити обробник повідомлення від ресторану. Якщо таких повідомлень немає, можна обмежити час зберігання. Перевірка строку під час читання оновить меню лише за наступним запитом.

Це послідовна симуляція в одному процесі. Окремі сервери не поділяють цей словник автоматично. Назви ресторану досить для ключа лише за умови, що всі допущені читачі бачать те саме меню. Для різних мов або тарифів потрібно розрізняти й ці варіанти. Кортеж рядків у прикладі захищає спільний результат від випадкової зміни клієнтом.

## Заступник: ролі й схема

| Роль | Рішення Анни |
|---|---|
| Спільний інтерфейс | `menu(restaurant)` повертає кортеж назв страв |
| Справжній сервіс | `PartnerMenuAPI` моделює запит до партнера |
| Захисний проксі | `GuardedMenu` може відмовити до читання кешу |
| Кешувальний проксі | `CachedMenu` може відповісти без запиту |
| Віртуальний проксі | `LazyMenu` відкладає створення сервісу до першого виклику |

```mermaid
classDiagram
    direction LR
    class Subject {
        <<interface>>
        +request()
    }
    class RealSubject {
        +request()
    }
    class Proxy {
        -RealSubject real
        +request()
    }
    Client --> Subject
    Subject <|.. RealSubject
    Subject <|.. Proxy
    Proxy --> RealSubject : контролює доступ
```

**Як далеко дійде виклик?**

```mermaid
sequenceDiagram
    participant C as Client
    participant G as GuardedMenu
    participant M as CachedMenu
    participant L as LazyMenu
    participant A as PartnerMenuAPI
    C->>G: menu(restaurant)
    alt немає договору
        G-->>C: PermissionError
    else дозволено
        G->>M: menu(restaurant)
        opt у кеші немає відповіді
            M->>L: menu(restaurant)
            opt перше звернення
                L->>A: connect()
            end
            L->>A: menu(restaurant)
            A-->>L: страви
            L-->>M: страви
        end
        M-->>G: страви
        G-->>C: страви
    end
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Що зламає <code>CachedMenu(GuardedMenu(api, allowed))</code>?</summary>

Після першої дозволеної відповіді зовнішній кеш може повернути меню, навіть якщо договір уже скасували. У тесті з відкликанням доступу спрацює `AssertionError`.

</details>

<details markdown="1">
<summary>Що зміниться, якщо передати <code>connect()</code> замість <code>connect</code>?</summary>

Сервіс створиться відразу. Під час першого промаху кешу `LazyMenu` спробує викликати вже створений об’єкт як функцію й отримає `TypeError`.

</details>

### Спробуй без ресторану

1. **Сімейний архів.** На екрані сто мініатюр. Людина відкрила два різні оригінали, а тоді знову перший. Скільки повних файлів завантажить програма лише з відкладеним завантаженням без збереження файлів? А з кешем обох?
2. **Читальна зала.** Дослідниця отримала скан. Наступного дня її перепустка закінчилася. Скан досі є в пам’яті сервісу. Яку перевірку треба виконати до видачі?
3. **Карта опадів.** Дві години поспіль користувач дивиться на ту саму ділянку карти. Чому координат тайла `z/x/y` замало, якщо він перемкнув час спостереження?

<details markdown="1">
<summary>Звір свої відповіді</summary>

Без збереження результату буде три завантаження на вимогу. З кешем обох файлів — два. Мініатюри рахуємо окремо.

Право на нову видачу перевіряють щоразу. Відкликання доступу до сервісу не видаляє копію, яку дослідниця вже отримала.

До ключа тайла додай щонайменше шар і час спостереження. Інакше вчорашній дощ може з’явитися під сьогоднішнім підписом.

</details>

**Зміни одну вимогу.** Нехай відповідь чинна менш ніж годину. Перевір запити через 3599 і 3600 секунд за допомогою керованого годинника. На межі години очікуємо новий запит. Залиш обидві клієнтські функції без змін.

Максим надіслав збільшений фрагмент третьої фотографії. На краю кадру його рукав торкався її рукава.

«Цю друкуємо?»

«Так. Тільки не обрізай порожню алею».

На сусідній вкладці чекав його коментар до коду. Анна підписала одну обгортку «Декоратор». Максим залишив одне слово. «Проксі?»

**Далі.** Що можна з’ясувати, якщо закрити назви класів і подивитися, навіщо їх написали? [Порівняння обгорток](comparison.md#intent).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Патерн Декоратор на Python: обгортки і різниця з @decorator](decorator.md) · [Патерн Легковаговик (Flyweight) на Python: економія пам'яті](flyweight.md) · [Adapter, Decorator, Proxy, Facade: у чому різниця](comparison.md)
- **Python Fundamentals:** [@property, декоратори класів, dunder](https://nikoriak.dev/python-fundamentals/05_oop/07_property_dunder/)
- **Notes Chat App (Django):** [Кешування в Django](https://nikoriak.dev/notes_chat_app/06_application_architecture/django_cache_full/)
- **News Hub (FastAPI):** [Стратегії кешу](https://nikoriak.dev/news_hub/06_middleware_cache_jobs/caching/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [модель даних Python](https://docs.python.org/3/reference/datamodel.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/proxy)
