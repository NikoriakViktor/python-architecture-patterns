---
title: "Поведінкові патерни на Python"
description: "Одинадцять поведінкових патернів на Python: від Strategy й Observer до Visitor. Яку проблему вирішує кожен."
---

# Поведінкові патерни на Python

**Спільна ідея:** розподілити **обов'язки** між об'єктами та організувати їхнє **спілкування** так, щоб учасники знали одне про одного якомога менше. Тут найбільше діаграм послідовності й станів: поведінку видно в часі, а не в структурі.

| Патерн | Одним реченням |
|---|---|
| [Ланцюжок обов'язків (Chain of Responsibility) на Python](chain_of_responsibility.md) | Патерн Chain of Responsibility на Python: незалежні перевірки по черзі, зупинка ланцюжка і список функцій замість класів. |
| [Команда (Command) на Python: undo і журнал дій](command.md) | Патерн Command на Python: дія як об'єкт, скасування, історія і черга. Класична та функціональна версії. |
| [Інтерпретатор (Interpreter) на Python](interpreter.md) | Патерн Interpreter на Python: маленька мова правил, дерево виразів і обчислення без eval. |
| [Ітератор (Iterator) як патерн на Python](iterator.md) | Патерн Iterator на Python: обхід своєї колекції через __iter__ і генератор, не розкриваючи її будови. |
| [Посередник (Mediator) на Python](mediator.md) | Патерн Mediator на Python: об'єкти спілкуються через один центр, а не кожен з кожним. UML, код і межі. |
| [Знімок (Memento) на Python](memento.md) | Патерн Memento на Python: зберегти стан об'єкта й повернутися до нього, frozen dataclass як знімок. |
| [Спостерігач (Observer) на Python: події й підписки](observer.md) | Патерн Observer на Python: одна подія, багато реакцій. Підписка, відписка, помилки підписників і список функцій. |
| [Стан (State) на Python: скінченний автомат](state.md) | Патерн State на Python: статуси замовлення без if у кожному методі, класи станів і таблиця переходів. |
| [Стратегія (Strategy) на Python](strategy.md) | Патерн Strategy на Python: взаємозамінні алгоритми замість if/elif, клас чи функція як аргумент. |
| [Шаблонний метод (Template Method) на Python](template_method.md) | Патерн Template Method на Python: спільний порядок кроків і різні деталі. Абстрактні класи та функція-каркас. |
| [Відвідувач (Visitor) на Python і singledispatch](visitor.md) | Патерн Visitor на Python: нові операції над стабільною ієрархією, подвійна диспетчеризація, singledispatch і match. |
| [Порівняння поведінкових патернів](comparison.md) | Strategy чи State, Command чи Strategy, Mediator чи Observer: чим відрізняються схожі поведінкові патерни. |

<!-- links -->

## Далі за темою

- **У цій книзі:** [Стратегія (Strategy) на Python](strategy.md) · [Спостерігач (Observer) на Python: події й підписки](observer.md) · [Порівняння поведінкових патернів](comparison.md)
- **Python Fundamentals:** [Патерн 1: Callback (Зворотний виклик)](https://nikoriak.dev/python-fundamentals/05_oop/patterns/pattern_01_callback/)
