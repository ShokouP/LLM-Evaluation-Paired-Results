"""Deterministic checks. Run with python -B -m unittest -v."""

import csv
import unittest
from fractions import Fraction
from itertools import product
from math import comb

from compare import bounds
from paired_audit import OUT, counts, exact, increasing, spans


class TestBounds(unittest.TestCase):
    def test_shared(self):
        b = bounds([(49, 18, 13), (149, 139, 136)])
        self.assertEqual((b["H_min"], b["H_max"]), (8, 54))
        self.assertEqual((b["last_H_below"], b["first_H_at_or_above"]), (12, 14))
        self.assertEqual(bounds([(198, 157, 138)])["decision"], "depends on overlap")
        self.assertEqual(
            bounds([(49, 18, 17), (149, 139, 121)])["decision"], "always below alpha"
        )

    def test_two_strata(self):
        groups = [
            ((n, a, b), range(*self.as_range(n, a, b)))
            for n in range(1, 5)
            for a in range(n + 1)
            for b in range(n + 1)
        ]
        for (s1, x), (s2, y) in product(groups, repeat=2):
            hs = {i + j for i in x for j in y}
            b = bounds([s1, s2])
            self.assertEqual(hs, set(range(b["H_min"], b["H_max"] + 1, 2)))
            g = abs(s1[1] - s1[2] + s2[1] - s2[2])
            rejected = [h for h in hs if exact(g, h) < Fraction(1, 20)]
            if 0 < len(rejected) < len(hs):
                self.assertEqual(max(rejected), b["last_H_below"])
                self.assertEqual(max(rejected) + 2, b["first_H_at_or_above"])

    @staticmethod
    def as_range(n, a, b):
        lo, hi = spans(n, a, b)
        return lo, hi + 1, 2

    def test_exact_tails(self):
        for g in range(20):
            for h, p in increasing(g, g, g + 20):
                mass = sum(comb(h, k) for k in range(h + 1) if abs(2 * k - h) >= g)
                self.assertEqual(p, Fraction(mass, 1 << h))
        self.assertEqual(bounds([(8, 8, 0)], "1/128")["decision"], "never below alpha")
        self.assertEqual(bounds([(8, 0, 0)])["decision"], "never below alpha")

    def test_rounding(self):
        for n in range(1, 30):
            for tick in range(11):
                self.assertEqual(
                    list(counts(n, tick, 10)),
                    [i for i in range(n + 1) if abs(20 * i - 2 * tick * n) <= n],
                )

    def test_witnesses(self):
        with (OUT / "synthetic_witnesses.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        for name, expected in [("nested", 8), ("disjoint", 54)]:
            samples = [r for r in rows if r["scenario"] == name]
            self.assertEqual(len(samples), 198)
            self.assertEqual(
                sum(r["DISC"] != r["Self-Refine"] for r in samples), expected
            )
            self.assertEqual(
                [
                    sum(int(r[k]) for r in samples)
                    for k in ("initial", "DISC", "Self-Refine")
                ],
                [149, 157, 149],
            )

    def test_invalid(self):
        for data in [[], [(0, 0, 0)], [(2, 3, 0)], [(1, -1, 1)], [(2, 1.5, 1)]]:
            with self.assertRaises(ValueError):
                bounds(data)


if __name__ == "__main__":
    unittest.main()
