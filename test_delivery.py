import unittest

from delivery import Action, decide


class DeliveryTests(unittest.TestCase):
    def test_accepted_even_on_last_attempt(self):
        for code in (200, 201, 202, 204):
            self.assertEqual(decide(code, 3), Action.DONE)

    def test_ambiguous_results_need_reconciliation(self):
        for code in (None, 408, 429, 500, 502, 503, 504):
            self.assertEqual(decide(code, 1), Action.CHECK)
            self.assertEqual(decide(code, 2, True), Action.RETRY)
            self.assertEqual(decide(code, 3, True), Action.STOP)

    def test_do_not_repeat_permanent_errors_or_redirects(self):
        for code in (301, 400, 401, 403, 404, 422, 501):
            self.assertEqual(decide(code, 1, True), Action.STOP)

    def test_bad_inputs(self):
        for code, attempt in ((99, 1), (600, 1), (200, 0)):
            with self.assertRaises(ValueError):
                decide(code, attempt)
