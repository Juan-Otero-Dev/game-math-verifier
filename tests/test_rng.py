"""The randomness checks, pinned to NIST's own published examples."""
import random
import unittest
from math import exp

from verifier import rng

# NIST SP 800-22 Rev. 1a, sections 2.1.8 and 2.3.8: the same 100 bits are used in both examples
NIST_BITS = ("11001001000011111101101010100010001000010110100011"
             "00001000110100110001001100011001100010100010111000")


class NistExamples(unittest.TestCase):
    def test_monobit(self):
        self.assertAlmostEqual(rng.monobit("1011010101"), 0.527089, places=6)
        self.assertAlmostEqual(rng.monobit(NIST_BITS), 0.109599, places=6)

    def test_runs(self):
        self.assertAlmostEqual(rng.runs("1001101011"), 0.147232, places=6)
        self.assertAlmostEqual(rng.runs(NIST_BITS), 0.500798, places=6)

    def test_runs_scores_zero_when_frequency_fails(self):
        self.assertEqual(rng.runs("1" * 90 + "0" * 10), 0.0)


class BrokenGenerators(unittest.TestCase):
    def test_too_many_ones_fails(self):
        class Leaning(random.Random):
            def getrandbits(self, k):
                return super().getrandbits(k) | 1  # every 32nd bit stuck at one
        self.assertLess(rng.monobit(rng.bits_from(Leaning(1), 100_000)), rng.LEVEL)

    def test_flipping_too_often_fails_runs_only(self):
        alternating = "01" * 50_000
        self.assertEqual(rng.monobit(alternating), 1.0)
        self.assertLess(rng.runs(alternating), rng.LEVEL)


class ChiSquare(unittest.TestCase):
    def test_tail_matches_closed_forms(self):
        # with 2 degrees of freedom the tail is exp(-x/2), and with 4 it is exp(-x/2)(1 + x/2)
        for x in (0.5, 3.0, 9.21, 40.0):
            self.assertAlmostEqual(rng.upper_gamma(2, x), exp(-x / 2), places=12)
            self.assertAlmostEqual(rng.upper_gamma(4, x), exp(-x / 2) * (1 + x / 2), places=12)

    def test_symbol_not_on_the_par_sheet_fails(self):
        self.assertEqual(rng.chi_square([5, 1], [6, 0]), (float("inf"), 0.0))

if __name__ == "__main__":
    unittest.main()
