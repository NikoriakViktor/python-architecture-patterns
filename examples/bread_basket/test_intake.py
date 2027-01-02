import unittest
from intake import Request, next_call, oldest, register, urgent_first


class IntakeTests(unittest.TestCase):
    def test_empty(self):
        for rule in (oldest, urgent_first):
            self.assertIsNone(next_call({}, rule))

    def test_two_views_do_not_consume_or_reorder_the_journal(self):
        book = {}
        for r in (Request("B", 15, 3, True), Request("A", 10, 4)):
            register(book, r)
        before = list(book.items())
        self.assertEqual(next_call(book, oldest).ref, "A")
        self.assertEqual(next_call(book, urgent_first).ref, "B")
        self.assertEqual(list(book.items()), before)

    def test_ties_do_not_depend_on_input_order(self):
        for order in ("CB", "BC"):
            book = {}
            for ref in order:
                register(book, Request(ref, 15, 1, True))
            for rule in (oldest, urgent_first):
                self.assertEqual(next_call(book, rule).ref, "B")
            register(book, Request("Z", 10, 1, True))
            self.assertEqual(next_call(book, urgent_first).ref, "Z")

    def test_rejection_keeps_the_first_record(self):
        book = {}
        first = Request("A", 10, 4)
        register(book, first)
        for bad in (Request("A", 11, 5), Request("B", 10, 0), Request("C", 10, -1)):
            with self.assertRaises(ValueError):
                register(book, bad)
            self.assertEqual(book, {"A": first})

    def test_new_rule(self):
        book = {}
        for r in (Request("A", 10, 4), Request("B", 15, 7)):
            register(book, r)
        self.assertEqual(next_call(book, lambda r: (-r.kits, *oldest(r))).ref, "B")


if __name__ == "__main__":
    unittest.main()
