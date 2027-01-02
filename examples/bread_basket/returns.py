"""One kit comes back with a signed partial receipt. Run open_stock first."""
import sqlite3
from contextlib import closing
from enum import Enum

from stock import Refused


class Stage(Enum):
    PENDING = "pending"
    CLEARED = "cleared"
    RESTOCKED = "restocked"
    REJECTED = "rejected"


STEPS = {
    (Stage.PENDING, "approve"): Stage.CLEARED,
    (Stage.PENDING, "reject"): Stage.REJECTED,
    (Stage.CLEARED, "shelve"): Stage.RESTOCKED,
}


def advance(stage, event):
    try:
        return STEPS[stage, event]
    except KeyError:
        raise Refused("transition") from None


def accept_return(path, ticket, recipient, accepted):
    """Record both facts together after verifying the note and the returned kit."""
    if not isinstance(recipient, str) or not recipient.strip():
        raise Refused("recipient")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT quantity, received_by FROM shipments WHERE ticket = ?",
                         (ticket,)).fetchone()
        if row is None:
            raise Refused("unknown")
        if type(accepted) is not int or accepted < 0 or accepted + 1 != row[0]:
            raise Refused("quantity")
        if row[1] is not None:
            raise Refused("conflict")
        old = db.execute("SELECT recipient FROM returns WHERE ticket = ?", (ticket,)).fetchone()
        if old is not None:
            if old[0] != recipient:
                raise Refused("conflict")
            return False
        db.execute("INSERT INTO returns VALUES (?, ?, ?)", (ticket, recipient, Stage.PENDING.value))
    return True


def apply_event(path, ticket, event):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT state FROM returns WHERE ticket = ?", (ticket,)).fetchone()
        if row is None:
            raise Refused("unknown")
        stage = Stage(row[0])
        if stage is Stage.RESTOCKED and event == "shelve":
            return False
        target = advance(stage, event)
        db.execute("UPDATE returns SET state = ? WHERE ticket = ?", (target.value, ticket))
        if target is Stage.RESTOCKED:
            if not db.execute("UPDATE stock SET on_hand = on_hand + 1 WHERE id = 1").rowcount:
                raise Refused("stock")
    return True


def received(path, ref):
    with closing(sqlite3.connect(path)) as db:
        return db.execute("""
            SELECT coalesce(sum(CASE WHEN r.ticket IS NOT NULL THEN s.quantity - 1
                                     WHEN s.received_by IS NOT NULL THEN s.quantity
                                     ELSE 0 END), 0)
            FROM shipments s LEFT JOIN returns r ON r.ticket = s.ticket
            WHERE s.ref = ?
        """, (ref,)).fetchone()[0]
