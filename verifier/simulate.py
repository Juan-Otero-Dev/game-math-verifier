"""Play the device's reels with a seeded generator, so anyone can repeat a run spin for spin."""
import random
from collections import Counter
from dataclasses import dataclass
from itertools import product
from math import sqrt

from .theory import line_pays

Z_99 = 2.5758  # two-sided 99% band, to match the 1% level of the randomness tests


@dataclass(frozen=True)
class Run:
    spins: int
    seed: int
    rtp: float
    low: float   # the 99% band around the observed return
    high: float
    seen: tuple  # one Counter per reel: how often each symbol landed on the line


def play(game, spins, seed):
    """Spin every reel to a uniform random stop, pay the line from the paytable and keep the counts a lab would ask for."""
    rng = random.Random(seed)
    reels = game.device_reels
    pays = {combo: line_pays(game.paytable, combo) for combo in product(*map(set, reels))}
    seen = [Counter() for _ in reels]
    total = square = 0
    for _ in range(spins):
        combo = tuple(strip[rng.randrange(len(strip))] for strip in reels)
        for count, symbol in zip(seen, combo):
            count[symbol] += 1
        pay = pays[combo]
        total += pay
        square += pay * pay
    mean = total / spins
    margin = Z_99 * sqrt((square / spins - mean * mean) / (spins - 1))
    return Run(spins, seed, mean, mean - margin, mean + margin, tuple(seen))
