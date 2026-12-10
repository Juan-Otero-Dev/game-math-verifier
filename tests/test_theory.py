"""The par sheet math, pinned to a game small enough to work out by hand."""
import json
import tempfile
import unittest
from pathlib import Path

from verifier.game import Game, load
from verifier.theory import exact, line_pays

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
