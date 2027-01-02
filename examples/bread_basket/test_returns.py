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
from returns import Stage, accept_return, advance, apply_event, received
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
        self.assertTrue(accept_return(self.path, "T1", "R", 3))
        with self.assertRaisesRegex(Refused, "transition"):
            apply_event(self.path, "T1", "shelve")
        for event in ("approve", "shelve"):
            with self.assertRaisesRegex(Refused, "shortage"):
                reserve(self.path, "D", 1)
            apply_event(self.path, "T1", event)
        self.assertEqual(reserve(self.path, "D", 1), 0)
        self.assertFalse(accept_return(self.path, "T1", "R", 3))
        self.assertFalse(apply_event(self.path, "T1", "shelve"))
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(5,)])
        self.assertEqual(received(self.path, "C-03"), 3)
        dispatch(self.path, "T2", "C-03", 2)
        receive(self.path, "T2", "R")
        self.assertEqual(received(self.path, "C-03"), 5)

    def test_rejection_is_final(self):
        accept_return(self.path, "T1", "R", 3)
        apply_event(self.path, "T1", "reject")
        open_stock(self.path, 8)
        for event in ("approve", "shelve"):
            with self.assertRaises(Refused):
                apply_event(self.path, "T1", event)
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(4,)])

    def test_conflicting_reports(self):
        for qty in (True, 3.0, -1, 2, 4):
            with self.assertRaises(Refused):
                accept_return(self.path, "T1", "R", qty)
        accept_return(self.path, "T1", "R", 3)
        with self.assertRaises(Refused):
            receive(self.path, "T1", "R")
        with self.assertRaises(Refused):
            accept_return(self.path, "T1", "S", 3)
        dispatch(self.path, "T2", "C-03", 2)
        receive(self.path, "T2", "R")
        with self.assertRaises(Refused):
            accept_return(self.path, "T2", "R", 1)

    def test_rollback(self):
        accept_return(self.path, "T1", "R", 3)
        apply_event(self.path, "T1", "approve")
        self.rows("""CREATE TRIGGER broken BEFORE UPDATE ON stock
                     BEGIN SELECT RAISE(ABORT, 'broken'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            apply_event(self.path, "T1", "shelve")
        self.assertEqual(self.rows("SELECT state FROM returns"), [("cleared",)])

    def test_concurrent_shelving(self):
        accept_return(self.path, "T1", "R", 3)
        apply_event(self.path, "T1", "approve")
        gate = Barrier(2, timeout=5)

        def shelve(_):
            gate.wait()
            return apply_event(self.path, "T1", "shelve")

        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(shelve, range(2)), [True, False])
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(5,)])
