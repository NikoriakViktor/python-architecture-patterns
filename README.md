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

Кожен блок `python` запускається, а його вивід порівнюється з наступним блоком `text`:

```bash
python tools/run_examples.py docs
```

Текст: CC BY 4.0. Код: MIT.
