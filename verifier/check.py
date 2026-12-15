"""Run every check on one game and say plainly whether the device matches its par sheet."""
import random
from collections import Counter
from dataclasses import dataclass

from . import rng as randomness
from .simulate import play
from .theory import exact

BITS = 1_000_000


def shown(p):
    """Print a p-value so a tiny one reads as tiny instead of as zero."""
    return "p < 0.0001" if p < 0.0001 else f"p = {p:.4f}"


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class Result:
    game: object
    theory: object
    run: object
    checks: tuple

    @property
    def passed(self):
        return all(c.passed for c in self.checks)


def reel_check(number, par_strip, seen, spins):
    """Compare how often each symbol landed with how often the par sheet says it should, and name the worst one."""
    par = Counter(par_strip)
    symbols = sorted(set(par) | set(seen))
    expected = [spins * par[s] / len(par_strip) for s in symbols]
    observed = [seen[s] for s in symbols]
    stat, p = randomness.chi_square(observed, expected)
    worst = max(range(len(symbols)), key=lambda i: abs(observed[i] - expected[i]))
    detail = (f"{shown(p)}. The biggest gap is {symbols[worst]}: {observed[worst]:,} seen, "
              f"{expected[worst]:,.0f} expected from the par sheet.")
    return Check(f"Reel {number} symbols match the par sheet", p >= randomness.LEVEL, detail)


def verify(game, spins, seed):
    theory = exact(game.par_reels, game.paytable)
    run = play(game, spins, seed)
    inside = run.low <= theory.rtp <= run.high
    checks = [Check(
        "Return to player matches the par sheet", inside,
        f"The par sheet promises {theory.rtp:.2%}. {spins:,} spins returned {run.rtp:.2%}, "
        f"with a 99% band of {run.low:.2%} to {run.high:.2%}.")]
    checks += [reel_check(i, strip, seen, spins)
               for i, (strip, seen) in enumerate(zip(game.par_reels, run.seen), start=1)]
    bits = randomness.bits_from(random.Random(seed), BITS)
    for name, test in (("Random bits pass the NIST frequency test", randomness.monobit),
                       ("Random bits pass the NIST runs test", randomness.runs)):
        p = test(bits)
        checks.append(Check(name, p >= randomness.LEVEL, f"{shown(p)} on {BITS:,} bits."))
    return Result(game, theory, run, tuple(checks))
