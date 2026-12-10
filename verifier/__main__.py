"""python3 -m verifier games/fair.json games/flawed.json"""
import argparse
from pathlib import Path

from .check import verify
from .game import load
from .report import page


def main():
    parser = argparse.ArgumentParser(prog="verifier", description="Check slot games against their par sheets.")
    parser.add_argument("games", nargs="+", help="game files in games/")
    # shortcut: pure Python plays about a million spins in a few seconds, so that is the default ceiling
    parser.add_argument("--spins", type=int, default=1_000_000)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--out", default="report.html")
    args = parser.parse_args()
    if args.spins < 10_000:
        parser.error("use at least 10,000 spins, or the symbol counts are too small for a fair chi-square test")
    results = [verify(load(path), args.spins, args.seed) for path in args.games]
    for result in results:
        print(f"{'PASS' if result.passed else 'FAIL'}  {result.game.name}")
        for c in result.checks:
            print(f"  {'pass' if c.passed else 'FAIL'}  {c.name}. {c.detail}")
    Path(args.out).write_text(page(results))
    print(f"Report: {args.out}")


main()
