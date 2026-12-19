# Game math verifier

Checks that a slot machine pays back what its par sheet promises, and points at the reel when it doesn't.

A slot machine makes a promise before anyone pulls the handle. Its par sheet says that over the long run it pays back a
set share of every dollar, and the reels inside the cabinet are supposed to be the exact reels that promise was
worked out from. This project checks that promise the way a test lab would. It counts the math exactly, plays the
machine a million times, checks every reel against the paperwork and tests the random numbers behind every spin.

I built it because a single swapped symbol is enough to break that promise, and nobody at the machine can see it. The
two games here are invented and identical on paper. One of them ships with a single cherry on its first reel swapped
for a blank, and the verifier finds it.

![The report: the fair build passes every check and the flawed build fails on reel 1](docs/report.png)

## See it in one minute

You need Python 3.10 or newer and nothing else.

```sh
python3 -m verifier games/fair.json games/flawed.json
open report.html
```

| Game | Par sheet promises | A million spins returned | Verdict |
|---|---|---|---|
| Sample Sevens, fair build | 94.59% | 94.45%, inside its 99% band | Pass |
| Sample Sevens, flawed build | 94.59% | 85.40%, far outside its band | Fail on reel 1 |

The flawed build fails twice for the same reason. Its return falls nine points short, and the symbol count on reel 1
shows 250,261 cherries where the par sheet expects 281,250. A lab report that only said "the return is low" would
send an engineer hunting through the whole machine, while this one points at the reel.

## What it checks

| Check | How |
|---|---|
| Return to player | The exact return, from counting every combination of symbols on the par sheet, has to sit inside the 99% band of a seeded simulation of the device |
| Reel strips | A chi-square test per reel compares how often each symbol landed with how often the par sheet says it should |
| Random numbers | The frequency (monobit) test and the runs test from NIST SP 800-22, sections 2.1 and 2.3, on a million bits |

Every test fails when its p-value is under 0.01, the level NIST uses. Runs are seeded, so the same seed gives the
same spins on any computer, which is exactly what a patron dispute needs.

## Try your own game

A game file holds the paytable, the reels on the par sheet and the reels in the device. Copy `games/fair.json`,
change a strip and run it again. The paytable is listed from the biggest win down, a `*` matches any symbol and
the first line that matches is the win.

```sh
python3 -m verifier games/mine.json --spins 2000000 --seed 7
```

## Tests

```sh
python3 -m unittest discover tests
```

The tests pin the randomness checks to the worked examples printed in NIST SP 800-22 itself, so if my math drifts
from the standard, a test fails.

## What it is not

This is a portfolio project and not a certified lab tool. It does not follow any regulator's testing procedure, and
every game in it is invented. The device here uses Python's Mersenne Twister, because a seeded generator makes every
run repeatable. A real gaming device needs an approved generator, which is a different conversation.

## What I would add next

I bet the first thing a lab engineer would ask for is more of NIST's tests, starting with the block frequency and
longest run tests, then games with several paylines and bonus rounds. The bigger idea stays the same. A machine's
promise is only as good as the reels behind it, and checking those reels should take one command.
