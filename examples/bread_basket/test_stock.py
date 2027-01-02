import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier

from claims import initialise, add_request
from intake import Request
from stock import Stock, Refused, open_stock, reserve


class StockTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "fund.db"
        initialise(self.path)
        for ref, kits in (("B-02", 2), ("C-03", 7)):
            add_request(self.path, Request(ref, 15, kits, True))
        open_stock(self.path, 8)

    def rows(self, sql="SELECT * FROM holds ORDER BY ref"):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute(sql).fetchall()

    def test_approved_partial_preserves_demand_and_physical_stock(self):
        self.assertEqual(reserve(self.path, "B-02", 2), 6)
        with self.assertRaisesRegex(Refused, "shortage"):
            reserve(self.path, "C-03", 7)
        with self.assertRaisesRegex(Refused, "approval"):
            reserve(self.path, "C-03", 6)
        self.assertEqual(self.rows(), [("B-02", 2)])
        self.assertEqual(reserve(self.path, "C-03", 6, partial_approved=True), 0)
        self.assertEqual(self.rows(), [("B-02", 2), ("C-03", 6)])
        self.assertEqual(self.rows("SELECT sum(kits) FROM requests"), [(9,)])
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(8,)])

    def test_reopen_and_repeat(self):
        reserve(self.path, "B-02", 2)
        open_stock(self.path, 100)
        with self.assertRaisesRegex(Refused, "duplicate"):
            reserve(self.path, "B-02", 2)
        self.assertEqual(self.rows("SELECT on_hand FROM stock"), [(8,)])
        self.assertEqual(self.rows(), [("B-02", 2)])

    def test_invalid_or_unrecognised(self):
        for n in (0, -1, True, 1.5, 3, "2"):
            with self.assertRaises(Refused):
                reserve(self.path, "B-02", n, partial_approved=True)
        with self.assertRaisesRegex(Refused, "unknown"):
            reserve(self.path, "X", 1)
        self.assertEqual(self.rows(), [])

    def test_invalid_initial_state(self):
        for qty, holds in [(-1, ()), (1, (("B", 2),)), (4, (("B", 1), ("B", 2))),
                           (2, (("B", 0),)), (2, (["B", 1],))]:
            with self.assertRaises(Refused):
                Stock(qty, holds)

    def test_two_different_requests_share_the_same_stock(self):
        gate = Barrier(2, timeout=10)

        def try_full(ref, qty):
            gate.wait()
            try:
                return reserve(self.path, ref, qty)
            except Refused as error:
                return str(error)

        with ThreadPoolExecutor(2) as pool:
            jobs = [pool.submit(try_full, "B-02", 2), pool.submit(try_full, "C-03", 7)]
            results = [j.result() for j in jobs]
        self.assertIn((results, self.rows()), [
            ([6, "shortage"], [("B-02", 2)]),
            (["shortage", 1], [("C-03", 7)]),
        ])
