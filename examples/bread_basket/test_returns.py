import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier

from claims import initialise, add_request
from delivery import dispatch, receive
from intake import Request
from returns import Stage, accept_return, advance, apply_event, history, received
from stock import Refused, open_stock, reserve


class ReturnTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "fund.db"
        initialise(self.path)
        for ref, kits in (("B-02", 2), ("C-03", 7)):
            add_request(self.path, Request(ref, 15, kits, True))
        open_stock(self.path, 8)
        reserve(self.path, "B-02", 2)
        reserve(self.path, "C-03", 6, partial_approved=True)
        dispatch(self.path, "T1", "C-03", 4)
        add_request(self.path, Request("D", 16, 1, False))

    def rows(self, sql="SELECT * FROM holds ORDER BY ref"):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute(sql).fetchall()

    def test_all_edges(self):
        valid = {(Stage.PENDING, "approve"): Stage.CLEARED,
                 (Stage.PENDING, "reject"): Stage.REJECTED,
                 (Stage.CLEARED, "shelve"): Stage.RESTOCKED}
        for stage in Stage:
            for event in ("approve", "reject", "shelve", "skip"):
                if (stage, event) in valid:
                    self.assertEqual(advance(stage, event), valid[stage, event])
                else:
                    with self.assertRaises(Refused):
                        advance(stage, event)

    def test_approval_alone_does_not_release_stock(self):
        self.assertTrue(accept_return(self.path, "T1", "R", 3, actor="desk"))
        with self.assertRaisesRegex(Refused, "transition"):
            apply_event(self.path, "T1", "shelve", actor="store")
        for event in ("approve", "shelve"):
            with self.assertRaisesRegex(Refused, "shortage"):
                reserve(self.path, "D", 1)
            apply_event(self.path, "T1", event, actor="store")
        self.assertEqual(reserve(self.path, "D", 1), 0)
        self.assertFalse(accept_return(self.path, "T1", "R", 3, actor="desk"))
        self.assertFalse(apply_event(self.path, "T1", "shelve", actor="store"))
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(5,)])
        self.assertEqual(received(self.path, "C-03"), 3)
        dispatch(self.path, "T2", "C-03", 2)
        receive(self.path, "T2", "R")
        self.assertEqual(received(self.path, "C-03"), 5)

    def test_rejection_is_final(self):
        accept_return(self.path, "T1", "R", 3, actor="desk")
        apply_event(self.path, "T1", "reject", actor="store")
        open_stock(self.path, 8)
        for event in ("approve", "shelve"):
            with self.assertRaises(Refused):
                apply_event(self.path, "T1", event, actor="store")
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(4,)])

    def test_conflicting_reports(self):
        for qty in (True, 3.0, -1, 2, 4):
            with self.assertRaises(Refused):
                accept_return(self.path, "T1", "R", qty, actor="desk")
        accept_return(self.path, "T1", "R", 3, actor="desk")
        with self.assertRaises(Refused):
            receive(self.path, "T1", "R")
        with self.assertRaises(Refused):
            accept_return(self.path, "T1", "S", 3, actor="desk")
        dispatch(self.path, "T2", "C-03", 2)
        receive(self.path, "T2", "R")
        with self.assertRaises(Refused):
            accept_return(self.path, "T2", "R", 1, actor="desk")

    def test_rollback(self):
        accept_return(self.path, "T1", "R", 3, actor="desk")
        apply_event(self.path, "T1", "approve", actor="inspector")
        self.rows("""CREATE TRIGGER broken BEFORE UPDATE ON stock
                     BEGIN SELECT RAISE(ABORT, 'broken'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            apply_event(self.path, "T1", "shelve", actor="store")
        self.assertEqual(self.rows("SELECT state FROM returns"), [("cleared",)])

    def test_concurrent_shelving(self):
        accept_return(self.path, "T1", "R", 3, actor="desk")
        apply_event(self.path, "T1", "approve", actor="inspector")
        gate = Barrier(2, timeout=5)

        def shelve(_):
            gate.wait()
            return apply_event(self.path, "T1", "shelve", actor="store")

        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(shelve, range(2)), [True, False])
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(5,)])

    def test_history_preserves_first_actor_and_order(self):
        accept_return(self.path, "T1", "R", 3, actor="desk")
        apply_event(self.path, "T1", "approve", actor="inspector")
        apply_event(self.path, "T1", "shelve", actor="store")
        self.assertFalse(accept_return(self.path, "T1", "R", 3, actor="retry"))
        for event in ("approve", "shelve"):
            self.assertFalse(apply_event(self.path, "T1", event, actor="retry"))
        open_stock(self.path, 8)
        rows = history(self.path, "T1")
        self.assertEqual([(r["actor"], r["fact"], r["before_state"], r["after_state"],
                           r["stock_delta"]) for r in rows], [
            ("desk", "ReturnAccepted", None, "pending", 0),
            ("inspector", "InspectionPassed", "pending", "cleared", 0),
            ("store", "KitRestocked", "cleared", "restocked", 1),
        ])
        self.assertTrue(all(r["recorded_utc"] for r in rows))
        self.assertEqual(history(self.path, "T2"), [])

    def test_audit_failure_rolls_back_stock_and_card(self):
        accept_return(self.path, "T1", "R", 3, actor="desk")
        apply_event(self.path, "T1", "approve", actor="inspector")
        self.rows("""CREATE TRIGGER no_log BEFORE INSERT ON return_audit
                     BEGIN SELECT RAISE(ABORT, 'log unavailable'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            apply_event(self.path, "T1", "shelve", actor="store")
        self.assertEqual(self.rows("SELECT state FROM returns"), [("cleared",)])
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(4,)])
        self.assertEqual(len(history(self.path, "T1")), 2)
        self.rows("DROP TRIGGER no_log")
        self.assertTrue(apply_event(self.path, "T1", "shelve", actor="store"))
        self.assertEqual(len(history(self.path, "T1")), 3)

    def test_no_ghost_facts(self):
        with self.assertRaisesRegex(Refused, "actor"):
            accept_return(self.path, "T1", "R", 3, actor=" ")
        self.assertEqual(self.rows("SELECT * FROM returns"), [])
        accept_return(self.path, "T1", "R", 3, actor="desk")
        with self.assertRaises(Refused):
            apply_event(self.path, "T1", "shelve", actor="store")
        apply_event(self.path, "T1", "reject", actor="inspector")
        self.assertFalse(apply_event(self.path, "T1", "reject", actor="other"))
        self.assertEqual([r["fact"] for r in history(self.path, "T1")],
                         ["ReturnAccepted", "InspectionFailed"])

    def test_two_actors_one_fact(self):
        accept_return(self.path, "T1", "R", 3, actor="desk")
        apply_event(self.path, "T1", "approve", actor="inspector")
        gate = Barrier(2, timeout=5)

        def shelve(actor):
            gate.wait()
            return apply_event(self.path, "T1", "shelve", actor=actor)

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(shelve, ["A", "B"]))
        self.assertCountEqual(results, [True, False])
        rows = history(self.path, "T1")
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[-1]["actor"], ["A", "B"][results.index(True)])
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(5,)])

    def test_no_invented_past_on_upgrade(self):
        self.rows("DROP TABLE return_audit")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT INTO returns VALUES ('T1', 'R', 'cleared')")
        open_stock(self.path, 8)
        self.assertEqual(history(self.path, "T1"), [])
        apply_event(self.path, "T1", "shelve", actor="store")
        self.assertEqual(history(self.path, "T1")[0]["before_state"], "cleared")
