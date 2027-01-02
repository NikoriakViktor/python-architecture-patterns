# Архітектура і патерни на Python

Відкрита книга про архітектуру й патерни проєктування на Python: чиста архітектура, SOLID, UML, 23 патерни GoF, Repository, Unit of Work і рефакторинг.

- Українською: https://nikoriak.dev/python-architecture-patterns/
- English: https://nikoriak.dev/python-architecture-patterns/en/

## Зібрати локально

```bash
pip install -r requirements-docs.txt
python tools/build_site.py
```

## Перевірити приклади

Базова перевірка запускає блоки `python` обома мовами. Вона перевіряє код завершення процесу й порівнює вивід із наступним блоком `text`, якщо він є. Для залежних прикладів відтворює попередні блоки сторінки.

```bash
python tools/run_examples.py docs
```

Розширена перевірка додає блоки `py`. Використовуй окреме середовище Python 3.12.

```bash
python -m pip install -r requirements-examples.txt
python tools/run_examples.py docs --extended
```

У `tools/example_context.py` є тестові дані для неповних фрагментів. Claude отримує підставні відповіді, Celery виконує задачі локально, а SQL у фрагментах воркера перевіряється через SQLite. Ключі API не потрібні.

The default check runs both languages and compares each block's output with the following `text` block when present. Use `--extended` in a fresh Python 3.12 environment to include `py` snippets. Offline fixtures use mocked model responses, eager Celery tasks and SQLite for worker excerpts. They do not test provider availability, container startup or message delivery.

Текст: CC BY 4.0. Код: MIT.
