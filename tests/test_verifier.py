"""Tests that pin the math to hand-worked answers and to NIST's own published examples."""
import json
import random
import tempfile
import unittest
from math import exp
from pathlib import Path

from verifier import rng
from verifier.check import verify
from verifier.game import Game, load
from verifier.simulate import play
from verifier.theory import exact, line_pays

# NIST SP 800-22 Rev. 1a, sections 2.1.8 and 2.3.8: the same 100 bits are used in both examples
NIST_BITS = ("11001001000011111101101010100010001000010110100011"
             "00001000110100110001001100011001100010100010111000")
TINY = Game("tiny", (("A", "B"),) * 3, (("A", "B"),) * 3, ({"line": ["A", "A", "A"], "pays": 8},))


class Theory(unittest.TestCase):
    def test_tiny_game_by_hand(self):
        # one stop in eight shows A A A and it pays 8, so every credit comes back on average
        t = exact(TINY.par_reels, TINY.paytable)
        self.assertEqual((t.rtp, t.hit_rate, t.variance), (1.0, 0.125, 7.0))

    def test_only_the_biggest_win_pays(self):
        paytable = load("games/fair.json").paytable
        self.assertEqual(line_pays(paytable, ("CH", "CH", "CH")), 20)
        self.assertEqual(line_pays(paytable, ("CH", "BL", "CH")), 2)
        self.assertEqual(line_pays(paytable, ("BL", "CH", "CH")), 0)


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


class Games(unittest.TestCase):
    def test_seeded_run_repeats_exactly(self):
        game = load("games/fair.json")
        self.assertEqual(play(game, 20_000, 7), play(game, 20_000, 7))

    def test_fair_game_passes(self):
        self.assertTrue(verify(load("games/fair.json"), 200_000, 2026).passed)

    def test_flawed_game_fails_on_reel_one_only(self):
        result = verify(load("games/flawed.json"), 200_000, 2026)
        failed = [c.name for c in result.checks if not c.passed]
        self.assertEqual(failed, ["Return to player matches the par sheet", "Reel 1 symbols match the par sheet"])

    def test_game_that_cannot_be_checked_is_refused(self):
        raw = json.loads(Path("games/fair.json").read_text())
        for line in (["GOLD", "GOLD", "GOLD"], ["7", "7"]):
            raw["paytable"][0]["line"] = line
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder, "broken.json")
                path.write_text(json.dumps(raw))
                with self.assertRaises(ValueError):
                    load(path)


if __name__ == "__main__":
    unittest.main()
