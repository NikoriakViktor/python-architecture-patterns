---
title: "Adapter, Decorator, Proxy, Facade: у чому різниця"
description: "Чим відрізняються схожі обгортки: Adapter, Decorator, Proxy, Facade і Bridge. Таблиця й запитання для вибору."
---

# Adapter, Decorator, Proxy, Facade: у чому різниця

Adapter, Decorator, Proxy і Facade мають однакову форму — об'єкт тримає інший і перенаправляє виклики. Відрізняє їх **мета**:

| Патерн | Інтерфейс обгортки | Навіщо обгортка | Скільки об'єктів усередині | Хто створює внутрішній об'єкт |
|---|---|---|---|---|
| **Adapter** | **інший**, ніж у загорнутого | узгодити несумісні інтерфейси | один | зазвичай передають ззовні |
| **Decorator** | **той самий** | **додати** поведінку; обгортки складаються в ланцюжок | один (у ланцюжку — по одному) | клієнт, під час роботи |
| **Proxy** | **той самий** | **контролювати доступ**: кеш, права, лінивість | один | часто сам проксі |
| **Facade** | **новий, простіший** | сховати складність | **багато** (підсистема) | сам фасад |
| **Bridge** | — | розділити дві осі змін | один (реалізація) | передають ззовні |
| **Composite** | той самий, що в дітей | однаково працювати з деревом | багато (діти) | клієнт будує дерево |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q1{"обгортаєш<br>кілька класів?"}
    Q2{"інтерфейс<br>змінюється?"}
    Q3{"додаєш поведінку<br>чи контролюєш доступ?"}
    FA["Facade"]
    AD["Adapter"]
    DE["Decorator"]
    PR["Proxy"]
    Q1 -- так --> FA
    Q1 -- ні --> Q2
    Q2 -- так --> AD
    Q2 -- ні --> Q3
    Q3 -- додаю --> DE
    Q3 -- контролюю --> PR

    class Q1,Q2,Q3 decision
    class FA,AD,DE,PR success
```

<!-- links -->

## Далі за темою

- **У цій книзі:** [Адаптер (Adapter) на Python](adapter.md) · [Декоратор (Decorator) як патерн на Python](decorator.md) · [Заступник (Proxy) на Python](proxy.md) · [Як обрати патерн проєктування](../choosing/how_to_choose.md)
- **Python Fundamentals:** [Патерн 3: Decorator (Декоратор)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_03_decorator/)
