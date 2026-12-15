"""Synthetic label and assignment checks."""
import unittest
import itertools
import numpy as np
from modalbridge import ModeSet, match_modes
from modalbridge.evaluation import evaluate_interval, summarize_intervals


def pairs(*indices):
    return [dict(reference=i, candidate=j) for i, j in enumerate(indices)]


class TestEvaluation(unittest.TestCase):
    def test_api(self):
        x = ModeSet([1, 2], np.eye(3, 2), tuple("xyz"))
        y = ModeSet([2, 1], 1j*x.shapes[:, ::-1], tuple("xyz"))
        result = match_modes(x, y)
        a = evaluate_interval([1, 2], [2, 1], reversed(result["pairs"]))
        self.assertEqual(a["agreements"], 2)

    def test_floors_do_not_cancel(self):
        a = evaluate_interval([1], [2], pairs(0))
        b = evaluate_interval([1], [1], pairs(None))
        total = summarize_intervals([a, b])
        self.assertEqual(total["links"], total["continuing"])
        self.assertEqual((total["floor"], total["missed_floor"]), (1, 1))
        self.assertEqual(total["coverage"], .5)
        self.assertIsNone(summarize_intervals([b])["disagreement_fraction"])

    def test_enumerate(self):
        for right in ([], [1], [1, 2], [2, 3, 4]):
            for ix in itertools.product([None, *range(len(right))], repeat=3):
                used = [j for j in ix if j is not None]
                if len(set(used)) != len(used):
                    continue
                c = evaluate_interval([1, 2, 3], right, pairs(*ix))
                self.assertEqual(c["excess"], min(c["disagreements"], c["missed"]))
                self.assertEqual(c["disagreements"], c["floor"]+c["excess"])
                self.assertEqual(c["missed"], c["missed_floor"]+c["excess"])

    def test_invalid(self):
        for bad in (pairs(0, 0), pairs(-1, 0), pairs(0), pairs(0, 2),
                    pairs(0, True), pairs(None)*2):
            with self.assertRaises(ValueError):
                evaluate_interval([1, 2], [1, 2], bad)
        for labels in ([1, 1], [1, None], [1, float("nan")], [1, " "]):
            with self.assertRaises(ValueError):
                evaluate_interval(labels, [], pairs(None, None))
