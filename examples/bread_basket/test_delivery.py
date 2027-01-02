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
from stock import Refused, open_stock, reserve


class DeliveryTests(unittest.TestCase):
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

    def rows(self, sql="SELECT * FROM holds ORDER BY ref"):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute(sql).fetchall()

    def test_two_trips_one_request(self):
        self.assertTrue(dispatch(self.path, "T1", "C-03", 4))
        self.assertEqual(self.rows(), [("B-02", 2), ("C-03", 2)])
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(4,)])
        self.assertTrue(receive(self.path, "T1", "R"))
        self.assertFalse(dispatch(self.path, "T1", "C-03", 4))
        self.assertTrue(dispatch(self.path, "T2", "C-03", 2))
        self.assertEqual(self.rows(), [("B-02", 2)])
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(2,)])
        self.assertEqual(self.rows("SELECT sum(quantity) FROM shipments WHERE received_by IS NOT NULL"), [(4,)])
        self.assertEqual(self.rows("SELECT kits FROM requests WHERE ref = 'C-03'"), [(7,)])
        with self.assertRaisesRegex(Refused, "duplicate"):
            reserve(self.path, "C-03", 1, partial_approved=True)

    def test_mismatch_and_unknown(self):
        with self.assertRaisesRegex(Refused, "unknown"):
            receive(self.path, "T1", "R")
        dispatch(self.path, "T1", "C-03", 4)
        for ref, qty in [("B-02", 1), ("C-03", 2)]:
            with self.assertRaisesRegex(Refused, "conflict"):
                dispatch(self.path, "T1", ref, qty)
        receive(self.path, "T1", "R")
        with self.assertRaisesRegex(Refused, "conflict"):
            receive(self.path, "T1", "S")
        self.assertEqual(self.rows("SELECT received_by FROM shipments"), [("R",)])

    def test_reject_invalid_load(self):
        for qty in (True, 1.5, 0, -2, 7):
            with self.assertRaises(Refused):
                dispatch(self.path, "T1", "C-03", qty)
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(8,)])

    def test_rollback_on_insert_error(self):
        self.rows("""CREATE TRIGGER broken BEFORE INSERT ON shipments
                     BEGIN SELECT RAISE(ABORT, 'broken'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            dispatch(self.path, "T1", "C-03", 4)
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(8,)])
        self.assertEqual(self.rows(), [("B-02", 2), ("C-03", 6)])

    def race(self, action):
        gate = Barrier(2, timeout=5)

        def run(i):
            gate.wait()
            try:
                return action(i)
            except Refused as exc:
                return str(exc)

        with ThreadPoolExecutor(2) as pool:
            return list(pool.map(run, range(2)))

    def test_duplicate_delivery(self):
        self.assertCountEqual(self.race(lambda _: dispatch(self.path, "T1", "C-03", 4)), [True, False])
        self.assertCountEqual(self.race(lambda _: receive(self.path, "T1", "R")), [True, False])
        self.assertEqual(self.rows("SELECT * FROM shipments"), [("T1", "C-03", 4, "R")])
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(4,)])

    def test_competing_trips(self):
        results = self.race(lambda i: dispatch(self.path, str(i), "C-03", 4))
        self.assertCountEqual(results, [True, "hold"])
        self.assertEqual(self.rows(), [("B-02", 2), ("C-03", 2)])
