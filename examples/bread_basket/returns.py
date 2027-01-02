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


FACT = {
    Stage.PENDING: "ReturnAccepted",
    Stage.CLEARED: "InspectionPassed",
    Stage.REJECTED: "InspectionFailed",
    Stage.RESTOCKED: "KitRestocked",
}


def _record(db, ticket, actor, before, after):
    if not isinstance(actor, str) or not actor.strip():
        raise Refused("actor")
    db.execute("""
        INSERT INTO return_audit(ticket, actor, fact, before_state, after_state, stock_delta)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (ticket, actor.strip(), FACT[after], before.value if before else None,
          after.value, int(after is Stage.RESTOCKED)))


def history(path, ticket):
    with closing(sqlite3.connect(path)) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(
            "SELECT * FROM return_audit WHERE ticket = ? ORDER BY seq", (ticket,)
        )]


def accept_return(path, ticket, recipient, accepted, *, actor):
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
        _record(db, ticket, actor, None, Stage.PENDING)
    return True


def apply_event(path, ticket, event, *, actor):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT state FROM returns WHERE ticket = ?", (ticket,)).fetchone()
        if row is None:
            raise Refused("unknown")
        stage = Stage(row[0])
        if (stage, event) in {(Stage.RESTOCKED, "shelve"), (Stage.CLEARED, "approve"),
                              (Stage.REJECTED, "reject"), (Stage.RESTOCKED, "approve")}:
            return False
        target = advance(stage, event)
        db.execute("UPDATE returns SET state = ? WHERE ticket = ?", (target.value, ticket))
        if target is Stage.RESTOCKED:
            if not db.execute("UPDATE stock SET on_hand = on_hand + 1 WHERE id = 1").rowcount:
                raise Refused("stock")
        _record(db, ticket, actor, stage, target)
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
