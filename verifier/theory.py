"""Exact math from the par sheet. Every combination of symbols is counted once, so nothing here is a guess."""
from collections import Counter
from dataclasses import dataclass
from itertools import product
from math import prod


@dataclass(frozen=True)
class Theory:
    rtp: float       # return to player: the share of every credit bet that comes back as wins over the long run
    hit_rate: float  # the share of spins that pay anything
    variance: float  # the variance of one spin's pay, which sets how wide a simulation's band has to be


def line_pays(paytable, symbols):
    """Return what one line pays for a one-credit bet. A star on the paytable matches any symbol."""
    for entry in paytable:
        if all(want in ("*", got) for want, got in zip(entry["line"], symbols)):
            return entry["pays"]
    return 0


def exact(reels, paytable):
    """Walk every symbol combination, weighted by how many stops show it, and return the game's true math."""
    counts = [Counter(strip).items() for strip in reels]
    stops = prod(len(strip) for strip in reels)
    mean = square = hits = 0
    for combo in product(*counts):
        ways = prod(n for _, n in combo)
        pay = line_pays(paytable, tuple(s for s, _ in combo))
        mean += ways * pay
        square += ways * pay * pay
        hits += ways * (pay > 0)
    mean /= stops
    return Theory(rtp=mean, hit_rate=hits / stops, variance=square / stops - mean * mean)
