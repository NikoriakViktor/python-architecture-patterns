"""One ticket per physical load. Call open_stock before using this module."""
import sqlite3
from contextlib import closing

from stock import Refused


def dispatch(path, ticket, ref, quantity):
    if not isinstance(ticket, str) or not ticket.strip():
        raise Refused("ticket")
    if type(quantity) is not int or quantity <= 0:
        raise Refused("quantity")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("BEGIN IMMEDIATE")
        old = db.execute("SELECT ref, quantity FROM shipments WHERE ticket = ?",
                         (ticket,)).fetchone()
        if old is not None:
            if old != (ref, quantity):
                raise Refused("conflict")
            return False
        hold = db.execute("SELECT quantity FROM holds WHERE ref = ?", (ref,)).fetchone()
        if hold is None or quantity > hold[0]:
            raise Refused("hold")
        if quantity == hold[0]:
            db.execute("DELETE FROM holds WHERE ref = ?", (ref,))
        else:
            db.execute("UPDATE holds SET quantity = quantity - ? WHERE ref = ?",
                       (quantity, ref))
        db.execute("UPDATE stock SET on_hand = on_hand - ? WHERE id = 1", (quantity,))
        db.execute("INSERT INTO shipments(ticket, ref, quantity) VALUES (?, ?, ?)",
                   (ticket, ref, quantity))
    return True


def receive(path, ticket, recipient):
    """The caller supplies an already verified community representative."""
    if not isinstance(recipient, str) or not recipient.strip():
        raise Refused("recipient")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM returns WHERE ticket = ?", (ticket,)).fetchone():
            raise Refused("conflict")
        changed = db.execute(
            "UPDATE shipments SET received_by = ? WHERE ticket = ? AND received_by IS NULL",
            (recipient, ticket),
        ).rowcount
        if changed:
            return True
        row = db.execute("SELECT received_by FROM shipments WHERE ticket = ?",
                         (ticket,)).fetchone()
        if row is None:
            raise Refused("unknown")
        if row[0] != recipient:
            raise Refused("conflict")
        return False
