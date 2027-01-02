import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier

from claims import initialise, add_request, claim, waiting
from intake import Request, next_call, oldest, urgent_first


class ClaimTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "desk.db"
        initialise(self.path)
        add_request(self.path, Request("C-03", 15, 7, True))
        add_request(self.path, Request("B-02", 15, 2, True))

    def test_simultaneous_stale_views(self):
        gate = Barrier(2, timeout=10)

        def press(name, key):
            ref = next_call(waiting(self.path), key).ref
            self.assertEqual(ref, "B-02")
            gate.wait()
            return name, claim(self.path, ref, name)

        with ThreadPoolExecutor(2) as pool:
            jobs = [pool.submit(press, "S", urgent_first), pool.submit(press, "M", oldest)]
            results = dict(job.result() for job in jobs)
        self.assertEqual(sum(results.values()), 1)
        winner = next(name for name, won in results.items() if won)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT ref, operator FROM claim_log").fetchall(),
                             [("B-02", winner)])
            self.assertEqual(db.execute("SELECT owner FROM requests WHERE ref='B-02'").fetchone(),
                             (winner,))
        self.assertEqual(list(waiting(self.path)), ["C-03"])

    def test_log_failure_rolls_back_owner(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("""CREATE TRIGGER stop BEFORE INSERT ON claim_log
                          BEGIN SELECT RAISE(ABORT, 'log offline'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "log offline"):
            claim(self.path, "B-02", "S")
        self.assertIn("B-02", waiting(self.path))
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM claim_log").fetchone(), (0,))

    def test_reopen_and_retry(self):
        self.assertTrue(claim(self.path, "B-02", "M"))
        initialise(self.path)
        self.assertFalse(claim(self.path, "B-02", "M"))
        self.assertFalse(claim(self.path, "B-02", "S"))
        self.assertTrue(claim(self.path, "C-03", "S"))
        self.assertIsNone(next_call(waiting(self.path), oldest))

    def test_missing_ref_and_invalid_operator(self):
        self.assertFalse(claim(self.path, "unknown", "S"))
        for name in (None, "", " "):
            with self.assertRaises(ValueError):
                claim(self.path, "B-02", name)
        self.assertEqual(len(waiting(self.path)), 2)

    def test_duplicate_does_not_replace_claim(self):
        claim(self.path, "B-02", "S")
        with self.assertRaises(sqlite3.IntegrityError):
            add_request(self.path, Request("B-02", 30, 99))
        self.assertNotIn("B-02", waiting(self.path))
