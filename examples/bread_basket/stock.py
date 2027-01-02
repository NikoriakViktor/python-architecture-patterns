"""One stock of identical kits. At most one active reservation per request."""
import sqlite3
from contextlib import closing
from dataclasses import dataclass


class Refused(ValueError):
    pass


@dataclass(frozen=True)
class Stock:
    on_hand: int
    holds: tuple[tuple[str, int], ...] = ()

    def __post_init__(self):
        if type(self.on_hand) is not int or self.on_hand < 0:
            raise Refused("stock")
        if type(self.holds) is not tuple or any(type(h) is not tuple for h in self.holds):
            raise Refused("holds")
        if any(type(n) is not int or n <= 0 for _, n in self.holds):
            raise Refused("quantity")
        if len(dict(self.holds)) != len(self.holds):
            raise Refused("duplicate")
        if self.available < 0:
            raise Refused("shortage")

    @property
    def available(self):
        return self.on_hand - sum(n for _, n in self.holds)

    def reserve(self, ref, requested, quantity, *, partial_approved=False):
        if type(requested) is not int or type(quantity) is not int or not 0 < quantity <= requested:
            raise Refused("quantity")
        if quantity < requested and partial_approved is not True:
            raise Refused("approval")
        return Stock(self.on_hand, self.holds + ((ref, quantity),))


def open_stock(path, count):
    Stock(count)
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS stock (
                id INTEGER PRIMARY KEY CHECK(id = 1),
                on_hand INTEGER NOT NULL CHECK(on_hand >= 0)
            );
            CREATE TABLE IF NOT EXISTS shipments (
                ticket TEXT NOT NULL PRIMARY KEY,
                ref TEXT NOT NULL REFERENCES requests(ref),
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                received_by TEXT
            );
            CREATE TABLE IF NOT EXISTS returns (
                ticket TEXT NOT NULL PRIMARY KEY REFERENCES shipments(ticket),
                recipient TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('pending','cleared','restocked','rejected'))
            );
            CREATE TABLE IF NOT EXISTS return_audit (
                seq INTEGER PRIMARY KEY,
                recorded_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                ticket TEXT NOT NULL REFERENCES returns(ticket),
                actor TEXT NOT NULL CHECK(length(trim(actor)) > 0),
                fact TEXT NOT NULL,
                before_state TEXT,
                after_state TEXT NOT NULL,
                stock_delta INTEGER NOT NULL,
                UNIQUE(ticket, fact)
            );
            CREATE TABLE IF NOT EXISTS holds (
                ref TEXT NOT NULL PRIMARY KEY REFERENCES requests(ref),
                quantity INTEGER NOT NULL CHECK(quantity > 0)
            );
        """)
        db.execute("INSERT INTO stock VALUES (1, ?) ON CONFLICT(id) DO NOTHING", (count,))


def reserve(path, ref, quantity, *, partial_approved=False):
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT kits FROM requests WHERE ref = ?", (ref,)).fetchone()
        if row is None:
            raise Refused("unknown")
        # One approved allocation per request in this rehearsal.
        if db.execute("SELECT 1 FROM shipments WHERE ref = ?", (ref,)).fetchone():
            raise Refused("duplicate")
        count, = db.execute("SELECT on_hand FROM stock WHERE id = 1").fetchone()
        holds = tuple(db.execute("SELECT ref, quantity FROM holds ORDER BY ref"))
        updated = Stock(count, holds).reserve(ref, row[0], quantity,
                                             partial_approved=partial_approved)
        db.execute("INSERT INTO holds VALUES (?, ?)", updated.holds[-1])
    return updated.available
