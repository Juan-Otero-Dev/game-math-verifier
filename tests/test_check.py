"""The full verdict: the fair build passes and the flawed build fails on the reel that breaks the par sheet."""
import unittest

from verifier.check import verify
from verifier.game import load


class Verdict(unittest.TestCase):
    def test_fair_game_passes(self):
        self.assertTrue(verify(load("games/fair.json"), 200_000, 2026).passed)

    def test_flawed_game_fails_on_reel_one_only(self):
        result = verify(load("games/flawed.json"), 200_000, 2026)
        failed = [c.name for c in result.checks if not c.passed]
        self.assertEqual(failed, ["Return to player matches the par sheet", "Reel 1 symbols match the par sheet"])

if __name__ == "__main__":
    unittest.main()
