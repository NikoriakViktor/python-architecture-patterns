---
title: "Патерн Одинак (Singleton) на Python: п'ять способів"
description: "Singleton на Python п'ятьма способами: модуль, __new__, декоратор, метаклас і кеш. Потоки, тести й чому це часто антипатерн."
---

# Патерн Одинак (Singleton) на Python: п'ять способів

**Коротко.** Одинак гарантує, що в класу є рівно один об'єкт. У Python найпростіший одинак – це модуль: його імпортують один раз. Другий простий спосіб – функція з `functools.cache`. Класи з `__new__` чи метакласом потрібні рідко, а прихований глобальний стан заважає тестам.

Тарифи лежать у файлі. Кожна частина «Смачно» читає їх сама, коли потрібно. Ірина піднімає ціну кілометра до 14 грн, і відразу дзвонить Олена: у кошику одна сума, а в чеку інша.

```python
class PlainSettings:
    def __init__(self):
        print("читаю файл…")
        self.tariffs = {"km": 12}


basket = PlainSettings()
receipt = PlainSettings()
# нова ціна
basket.tariffs["km"] = 14
print("кошик:", 5 * basket.tariffs["km"], "| чек:", 5 * receipt.tariffs["km"])
```

```text
читаю файл…
читаю файл…
кошик: 70 | чек: 60
```

> 🤔 **Як думаєш:** файл прочитано двічі, і тарифів тепер два. Де зробити так, щоб об'єкт був один: у кошику, у чеку чи в самому класі?

Кошик і чек одне про одного не знають, тому перша відповідь зазвичай така: нехай клас сам стежить, щоб його екземпляр був один. Це **одинак**. Нижче побачимо, що він працює, і чому за нього доводиться платити.

## Клас, який не створює другого об'єкта

Класична форма через `__new__` — щоб упізнавати її в чужому коді:

```python
class Settings:
    _instance = None

    def __new__(cls):
        if cls._instance is None:                 # створюємо лише раз
            cls._instance = super().__new__(cls)
            cls._instance.tariffs = {"km": 12, "night": 1.5}
        return cls._instance


a = Settings()
b = Settings()
a.tariffs["km"] = 14
print(a is b, b.tariffs["km"])
```

> 🤔 **Як думаєш:** ми змінили тариф через `a`. Який тариф побачить `b`?

```text
True 14
```

<details markdown="1">
<summary>Перевір себе</summary>

14\. `Settings()` вдруге повернув той самий об'єкт, тож `a` і `b` — два імені одних налаштувань.

</details>

!!! warning "Пастка: `__init__` викликається щоразу"

    `__new__` повертає той самий об'єкт, але Python після нього **щоразу** викликає `__init__`. Якщо ініціалізація стоїть в `__init__`, другий виклик перезапише стан першого:

```python
class Settings:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, city="Київ"):
        print(f"__init__({city!r})")
        self.city = city                          # ❌ перезапис при кожному виклику


a = Settings("Київ")
b = Settings("Львів")
print(a is b, a.city)
```

```text
__init__('Київ')
__init__('Львів')
True Львів
```

Тому ініціалізацію роблять лише в `__new__` (як вище) або ставлять прапорець `if getattr(self, "_initialized", False): return`. Обидва варіанти — ще одна причина віддати перевагу модулю чи `@cache`.

Пітонічна форма — модуль (файл `settings.py`) або кешована функція:

```python
from functools import cache


@cache
def get_settings():                       # тіло виконається один раз
    print("читаю налаштування з файлу…")
    return {"km": 12, "night": 1.5}


get_settings()["km"] = 14
print(get_settings()["km"], get_settings() is get_settings())
```

```text
читаю налаштування з файлу…
14 True
```

> 🤔 **Як думаєш:** у класу з'явився нащадок для тестів. Чий екземпляр він отримає, якщо батька вже створено?

## Пастка спадкування

`_instance` — атрибут **батьківського** класу. Нащадок його успадковує, тож може отримати екземпляр батька:

```python
class Settings:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


class TestSettings(Settings):
    pass


prod = Settings()
test = TestSettings()                 # очікуємо TestSettings…
print(type(test).__name__, test is prod)
```

```text
Settings True
```

`TestSettings._instance` знайшовся в батька — і нащадок повернув чужий об'єкт. Ліки — зберігати екземпляри окремо для кожного класу, як у метакласі нижче.

## Одинак через метаклас

Клас — теж об'єкт, екземпляр свого метакласу `type` (розділ «Класи, простір імен»). Вираз `Settings()` — це виклик `type.__call__`, який уже сам викликає `__new__` і `__init__`. Перехопивши `__call__`, керуємо створенням ззовні класу, а сам клас лишається звичайним:

```python
class SingletonMeta(type):
    _instances = {}                               # окремо для кожного класу

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class Settings(metaclass=SingletonMeta):
    def __init__(self, city="Київ"):
        print(f"__init__({city!r})")              # виконається один раз
        self.city = city


class TestSettings(Settings):
    pass


a, b = Settings("Київ"), Settings("Львів")
t = TestSettings("тест")
print(a is b, a.city, type(t).__name__, t is a)
```

```text
__init__('Київ')
__init__('тест')
True Київ TestSettings False
```

Обидві пастки зникли: `__init__` не повторюється, а нащадок має власний екземпляр. Логіка «один екземпляр» живе в метакласі, окремо від бізнес-логіки класу.

## Borg (Monostate): різні об'єкти, спільний стан

Альтернатива від Алекса Мартеллі: нехай об'єктів буде скільки завгодно, але всі вони ділять **один словник атрибутів** `__dict__`. Важливо не те, що об'єкт один (`is`), а те, що стан один.

```python
class Borg:
    _shared_state = {}

    def __new__(cls, *args, **kwargs):
        obj = super().__new__(cls)            # без *args: object.__new__ їх не приймає
        obj.__dict__ = cls._shared_state      # усі екземпляри — один словник
        return obj


class Dispatcher(Borg):
    pass


b1, b2 = Borg(), Dispatcher()
b1.shift = "нічна"
print(b2.shift, b1 is b2)
```

```text
нічна False
```

## Потокобезпечний одинак

Перевірка `if cls._instance is None` і створення — це **check-then-act**, та сама гонитва, що зі списком `imported` у розділі [Вступ до конкурентності](https://nikoriak.dev/python-fundamentals/07_concurrency/01_concurrency_intro/). Два потоки можуть одночасно побачити `None`, і кожен створить свій «єдиний» екземпляр:

> 🤔 **Як думаєш:** п'ять потоків одночасно питають: «Екземпляр уже є?» Скільки з них почують «ні»?

```python
import threading
import time


class Pool:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            time.sleep(0.05)                  # відкриваємо з'єднання з базою
            cls._instance = super().__new__(cls)
        return cls._instance


class SafePool:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:             # швидка перевірка без замка
            with cls._lock:
                if cls._instance is None:     # повторна — вже під замком
                    time.sleep(0.05)
                    cls._instance = super().__new__(cls)
        return cls._instance


for cls in (Pool, SafePool):
    ids = set()
    threads = [threading.Thread(target=lambda: ids.add(id(cls()))) for _ in range(5)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    print(f"{cls.__name__}: {'один екземпляр' if len(ids) == 1 else 'КІЛЬКА екземплярів'}")
```

```text
Pool: КІЛЬКА екземплярів
SafePool: один екземпляр
```

Повторна перевірка під замком (**double-checked locking**) потрібна, бо поки потік чекав на замок, інший міг уже створити екземпляр. Модуль і `@cache` тут простіші: імпорт модуля Python захищає своїм замком сам. Для `@cache` це не гарантовано — при гонитві функція може виконатися двічі, тому важку ініціалізацію з потоків теж беруть під `Lock`.

## Способи в Python — що обрати

| Спосіб | Як | Переваги | Мінуси |
|---|---|---|---|
| **Модуль** | об'єкт на рівні файлу `settings.py` | найпростіше, ідіоматично, імпорт потокобезпечний | створюється під час імпорту, навіть якщо не потрібен |
| **`@cache` на функції** | `get_settings()` | ліниво; легко підмінити в тестах (`get_settings.cache_clear()`, DI) | функція, а не клас |
| **`__new__`** | `_instance` у класі | класична форма, впізнавана | пастки `__init__` і спадкування, гонитва потоків |
| **Метаклас** | `metaclass=SingletonMeta` | чисте розділення; окремий екземпляр для кожного класу | метакласи складні для читання |
| **Borg** | спільний `__dict__` | можна наслідувати й створювати скільки завгодно | `is` повертає `False` — дивує читача |

!!! warning "Одинак і тести"

    Одинак тягне стан між тестами: тест А змінив тариф — тест Б падає «сам по собі». Тому в FastAPI налаштування дістають через `Depends(get_settings)`: у тесті залежність можна підмінити. Це **Dependency Injection** — найкращі ліки від зайвих одинаків.

Рефакторинг від одинака до передачі залежності — одна зміна сигнатури:

```python
from functools import cache


@cache
def get_settings():
    return {"km": 12}


def delivery_price_hidden(km):                # ❌ залежність схована всередині
    return km * get_settings()["km"]


def delivery_price(km, settings):             # ✅ залежність — параметр
    return km * settings["km"]


print(delivery_price_hidden(5))
print(delivery_price(5, get_settings()))      # у продакшені
print(delivery_price(5, {"km": 20}))          # у тесті — без жодних моків
```

```text
60
60
100
```

## Одинак: ролі й схема

| Картка | |
|---|---|
| **Намір** | У класу рівно **один** екземпляр і глобальна точка доступу до нього |
| **Задача в «Смачно + Таксі»** | Налаштування сервісу (тарифи, ключі API) читаються з файлу один раз; усі частини програми мають бачити ті самі значення |
| **Учасники** | `Singleton` (зберігає єдиний екземпляр і віддає його замість створення нового) |
| **Коли брати** | ресурс справді один на процес: налаштування, пул з'єднань, логер |
| **Коли не брати** | майже завжди, коли хочеться «зручно дістати звідусіль»: це глобальна змінна, яка ховає залежності й ламає тести (стан переживає між тестами) |
| **Пітонічно** | **модуль** — уже одинак: Python імпортує його один раз і кешує в `sys.modules`. Або `functools.cache` на функції-фабриці |

**Канонічна структура GoF** — ролі, як їх називають у книгах:

```mermaid
classDiagram
    class Singleton {
        -Singleton unique_instance$
        -singleton_data
        -Singleton()
        +get_instance()$ Singleton
        +singleton_operation()
    }
    Singleton --> Singleton : unique_instance
```

**У «Смачно + Таксі»:**

```mermaid
classDiagram
    class Settings {
        -Settings _instance$
        +dict tariffs
        +__new__(cls) Settings
    }
    Settings --> Settings : _instance
```

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Чому тест може впасти, хоча його код правильний?</summary>

Попередній тест змінив спільні налаштування, і зміна пережила його. Передавай налаштування параметром або очищай кеш між тестами.

</details>

<details markdown="1">
<summary>Навіщо <code>SafePool</code> перевіряє <code>_instance</code> двічі?</summary>

Перша перевірка швидка, без замка. Поки потік чекав на замок, інший міг уже створити об'єкт, тому перевірку повторюють усередині.

</details>

<details markdown="1">
<summary>З чого почати, якщо одне значення справді потрібне всій програмі?</summary>

З модуля або функції з `@cache`. Класична форма через `__new__` потрібна передусім, щоб упізнати її в чужому коді.

</details>

**Зміни одну вимогу.** «Смачно» відкривається у Львові зі своїми тарифами, і обидва міста обслуговує один процес. Що станеться з одинаком, а що з параметром `settings`?

**Далі.** П'ять патернів, і всі «щось створюють». Як не переплутати їх: [порівняння на одному прикладі](comparison.md).

<!-- links -->

## Далі за темою

- **У цій книзі:** [Factory Method чи Abstract Factory: порівняння на Python](comparison.md) · [Dependency Injection на Python: Composition Root, приклад](../architecture/composition_root.md) · [Патерн Легковаговик (Flyweight) на Python: економія пам'яті](../structural/flyweight.md)
- **Python Fundamentals:** [Патерн: впровадження залежності і тестовий двійник — SmsGateway](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_dependency_injection/) · [Потоки і конкурентність: як Python керує потоками](https://nikoriak.dev/python-fundamentals/07_concurrency/02_threading/)
- **Документація Python:** [`functools`](https://docs.python.org/3/library/functools.html) · [`threading`](https://docs.python.org/3/library/threading.html) · [модель даних Python](https://docs.python.org/3/reference/datamodel.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/singleton)
