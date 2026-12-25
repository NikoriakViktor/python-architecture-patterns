---
title: "Компонувальник (Composite) на Python"
description: "Патерн Composite на Python: дерево «частина — ціле», у якому один об'єкт і група мають однаковий інтерфейс."
---

# Компонувальник (Composite) на Python

| Картка | |
|---|---|
| **Намір** | Працювати з деревом «частина — ціле» так, ніби кожен вузол — один об'єкт |
| **Задача в «Смачно + Таксі»** | Меню ресторану ([Рекурсія](https://nikoriak.dev/python-fundamentals/03_functions/10_recursion/)): категорії містять страви й підкатегорії. Потрібно порахувати ціну й кількість страв будь-якої гілки — однаково для страви й для категорії |
| **Учасники** | `Component` (спільний інтерфейс: `price()`, `count()`); `Leaf` (страва); `Composite` (категорія: тримає дітей і делегує їм, складаючи результат) |
| **Коли брати** | дані — дерево: меню, файлова система, організаційна структура, вкладені знижки, HTML |
| **Коли не брати** | структура плоска |
| **Пітонічно** | рекурсивна функція над вкладеними `dict`/`list` (рекурсія) — якщо поведінки мало; класи — коли у вузлів багато операцій |

**Канонічна структура GoF:**

```mermaid
classDiagram
    direction LR
    class Component {
        <<interface>>
        +operation()
    }
    class Leaf {
        +operation()
    }
    class Composite {
        -list children
        +operation()
        +add(component)
    }
    Component <|.. Leaf
    Component <|.. Composite
    Composite o-- "0..*" Component : children
```

**У «Смачно + Таксі»** — те саме, плюс **діаграма об'єктів** конкретного меню (UML object diagram: підкреслені «ім'я : Клас»):

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    M["menu : Category<br>Борщ і Ко"]
    F["first : Category<br>Перші страви"]
    D["drinks : Category<br>Напої"]
    B["borsch : Dish<br>Борщ, 120"]
    S["soup : Dish<br>Юшка, 90"]
    U["uzvar : Dish<br>Узвар, 35"]
    H["hot : Category<br>Гарячі напої"]
    T["tea : Dish<br>Чай, 40"]
    M --> F
    M --> D
    F --> B
    F --> S
    D --> U
    D --> H
    H --> T

    class M,F,D,H decision
    class B,S,U,T success
```

```python
class Dish:                                     # Leaf
    def __init__(self, name, price):
        self.name, self._price = name, price

    def price(self):
        return self._price

    def count(self):
        return 1


class Category:                                 # Composite
    def __init__(self, name, *children):
        self.name = name
        self.children = list(children)

    def price(self):
        return sum(child.price() for child in self.children)

    def count(self):
        return sum(child.count() for child in self.children)


hot = Category("Гарячі напої", Dish("Чай", 40))
drinks = Category("Напої", Dish("Узвар", 35), hot)
first = Category("Перші страви", Dish("Борщ", 120), Dish("Юшка", 90))
menu = Category("Борщ і Ко", first, drinks)

for node in (menu, drinks, Dish("Борщ", 120)):  # однаковий виклик для всіх
    print(f"{node.name}: {node.count()} страв, {node.price()} грн")
```

> 🤔 **Як думаєш:** у категорії «Напої» лежать узвар і ще одна категорія з чаєм. Що поверне `drinks.count()`?

```text
Борщ і Ко: 4 страв, 285 грн
Напої: 2 страв, 75 грн
Борщ: 1 страв, 120 грн
```

<details markdown="1">
<summary>Перевір себе</summary>

2\. Категорія не рахує своїх дітей як «один», а питає кожного: узвар відповідає 1, гарячі напої теж 1.

</details>

Клієнтський цикл не перевіряє `isinstance`: і страва, і категорія відповідають на `price()` і `count()`. Рекурсія ховається всередині `Category`.

## 🧭 Перевір розуміння

<details markdown="1">
<summary>Навіщо страві метод <code>count()</code>, який завжди повертає 1?</summary>

Щоб категорія питала всіх однаково й не перевіряла тип через `isinstance`.

</details>

<details markdown="1">
<summary>Скільки коштує порожня категорія?</summary>

0: `sum` порожньої послідовності дорівнює нулю. Окремої перевірки не треба.

</details>

<details markdown="1">
<summary>Що станеться, якщо категорію випадково додати до самої себе?</summary>

`price()` кликатиме себе без кінця, і Python зупинить його з `RecursionError`. Дерево не повинно мати циклів.

</details>

<!-- links -->

## Далі за темою

- **У цій книзі:** [Відвідувач (Visitor) на Python і singledispatch](../behavioral/visitor.md) · [Інтерпретатор (Interpreter) на Python](../behavioral/interpreter.md) · [Ітератор (Iterator) як патерн на Python](../behavioral/iterator.md)
- **Python Fundamentals:** [Рекурсія, «розділяй і володарюй», перебір з поверненням](https://nikoriak.dev/python-fundamentals/03_functions/10_recursion/)
- **Документація Python:** [`abc`](https://docs.python.org/3/library/abc.html)
- **Додатково:** [Refactoring Guru](https://refactoring.guru/uk/design-patterns/composite)
