"""The simulation: a seeded run has to repeat spin for spin."""
import unittest

from verifier.game import load
from verifier.simulate import play


class Simulation(unittest.TestCase):
    def test_seeded_run_repeats_exactly(self):
        game = load("games/fair.json")
        self.assertEqual(play(game, 20_000, 7), play(game, 20_000, 7))

if __name__ == "__main__":
    unittest.main()
