# cafe_workers: моноліт із воркерами

Приклад до розділів [«Моноліт із воркерами»](https://nikoriak.dev/python-architecture-patterns/architecture/monolith_workers/) і [«Чому задача зникла або виконалася двічі»](https://nikoriak.dev/python-architecture-patterns/architecture/worker_failures/).

FastAPI приймає завдання, Celery рахує, Redis тримає чергу, PostgreSQL зберігає стан.

```bash
docker compose up -d --build
curl -i -X POST localhost:8000/reports -H 'content-type: application/json' -d '{"day":"2026-12-01"}'
curl localhost:8000/reports/1
docker compose down -v
```

Порт зайнятий? Додай на початку `PORT=8010`.

Досліди з падіннями (близько двох хвилин, контейнери `cafe-lab-…` скрипт прибирає сам):

```bash
docker compose build
python lab/run.py                 # усі
python lab/run.py twice-naive     # один
```

Паролі в `compose.yaml` навчальні. Для справжнього сервера бери їх зі змінних середовища.
