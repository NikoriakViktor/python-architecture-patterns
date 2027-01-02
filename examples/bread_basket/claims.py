"""One shared SQLite file for the callback desk. Use a fresh connection per action."""
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
    ref TEXT PRIMARY KEY NOT NULL,
    minute INTEGER NOT NULL,
    kits INTEGER NOT NULL CHECK (kits > 0),
    urgent INTEGER NOT NULL,
    owner TEXT
);
CREATE TABLE IF NOT EXISTS claim_log (
    ref TEXT PRIMARY KEY NOT NULL REFERENCES requests(ref),
    operator TEXT NOT NULL
);
"""


def initialise(path):
    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA)


def add_request(path, request):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "INSERT INTO requests(ref, minute, kits, urgent) VALUES (?, ?, ?, ?)",
            (request.ref, request.minute, request.kits, request.urgent),
        )


def claim(path, ref, operator):
    if not isinstance(operator, str) or not operator.strip():
        raise ValueError("operator")
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        changed = db.execute(
            "UPDATE requests SET owner = ? WHERE ref = ? AND owner IS NULL",
            (operator, ref),
        ).rowcount
        if changed == 0:
            return False
        db.execute("INSERT INTO claim_log(ref, operator) VALUES (?, ?)", (ref, operator))
    return True


def waiting(path):
    from intake import Request

    with closing(sqlite3.connect(path)) as db:
        rows = db.execute("SELECT ref, minute, kits, urgent FROM requests WHERE owner IS NULL")
        return {ref: Request(ref, minute, kits, bool(urgent)) for ref, minute, kits, urgent in rows}
