"""Сценарій. Про HTTP, Celery і Docker тут не знають."""
import os
import time

import psycopg

SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
    day date NOT NULL, dish text NOT NULL, amount integer NOT NULL
);
CREATE TABLE IF NOT EXISTS reports (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    day date NOT NULL,
    status text NOT NULL DEFAULT 'pending',
    total integer
);
"""


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"])


def request_report(day: str) -> int:
    with connect() as db:                       # вихід із with робить commit
        row = db.execute("INSERT INTO reports (day) VALUES (%s) RETURNING id", (day,)).fetchone()
    return row[0]


def build_report(report_id: int) -> None:
    with connect() as db:
        db.execute("UPDATE reports SET status = 'running' WHERE id = %s", (report_id,))
    time.sleep(float(os.environ.get("REPORT_SECONDS", "3")))     # тут був би довгий розрахунок
    with connect() as db:
        db.execute("""
            UPDATE reports SET status = 'done', total = (
                SELECT coalesce(sum(amount), 0) FROM sales WHERE sales.day = reports.day)
            WHERE id = %s""", (report_id,))


def get_report(report_id: int) -> dict | None:
    with connect() as db:
        row = db.execute("SELECT status, total FROM reports WHERE id = %s", (report_id,)).fetchone()
    return row and {"id": report_id, "status": row[0], "total": row[1]}
