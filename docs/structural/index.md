---
title: "Структурні патерни на Python"
description: "Сім структурних патернів на Python: Adapter, Bridge, Composite, Decorator, Facade, Flyweight і Proxy. Який коли брати."
---

# Структурні патерни на Python

**Спільна ідея:** як скласти класи й об'єкти у більшу структуру так, щоб її частини можна було замінювати й комбінувати. Майже всі структурні патерни — це **обгортка** чи **композиція**: один об'єкт тримає інший і перенаправляє йому виклики. Різниця — *навіщо* обгортати.

| Патерн | Одним реченням |
|---|---|
| [Адаптер (Adapter) на Python](adapter.md) | Патерн Adapter на Python: як під'єднати чужий інтерфейс, не змінюючи свого коду. UML, приклад і функція-обгортка. |
| [Міст (Bridge) на Python](bridge.md) | Патерн Bridge на Python: дві незалежні осі змін без вибуху підкласів. UML, код і порівняння з композицією. |
| [Компонувальник (Composite) на Python](composite.md) | Патерн Composite на Python: дерево «частина — ціле», у якому один об'єкт і група мають однаковий інтерфейс. |
| [Декоратор (Decorator) як патерн на Python](decorator.md) | Патерн Decorator на Python: додавати поведінку обгортками, порядок обгорток і різниця з синтаксисом @decorator. |
| [Фасад (Facade) на Python](facade.md) | Патерн Facade на Python: один простий вхід до складної підсистеми. UML, приклад і межа з божественним об'єктом. |
| [Легковаговик (Flyweight) на Python](flyweight.md) | Патерн Flyweight на Python: спільний стан для багатьох об'єктів, економія пам'яті, cache і __slots__. |
| [Заступник (Proxy) на Python](proxy.md) | Патерн Proxy на Python: кеш, права доступу й відкладене створення перед справжнім об'єктом. |
| [Adapter, Decorator, Proxy, Facade: у чому різниця](comparison.md) | Чим відрізняються схожі обгортки: Adapter, Decorator, Proxy, Facade і Bridge. Таблиця й запитання для вибору. |

<!-- links -->

## Далі за темою

- **У цій книзі:** [Адаптер (Adapter) на Python](adapter.md) · [Декоратор (Decorator) як патерн на Python](decorator.md) · [Adapter, Decorator, Proxy, Facade: у чому різниця](comparison.md)
- **Python Fundamentals:** [Патерн: композиція замість успадкування — ComposedDelivery](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_composition/)
