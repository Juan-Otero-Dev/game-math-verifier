# Interview notes: game math verifier

These are the choices I made and why, so I can defend every one of them in a conversation.

## Why exact math comes first

Counting every combination of symbols gives the true return of the par sheet with no error at all, and on three reels
of 32 stops it takes a moment. The simulation only confirms what the counting already proved about the paperwork.
The two answers disagreeing is the whole point, because the simulation plays the device while the count reads the
par sheet. If they ask why simulate at all, the answer is that the device is the thing players actually face.

## Why a band and not a single number

A million spins that come back 0.1% low might be bad luck or a broken machine, and one number cannot tell them
apart. The 99% band says how far luck alone can move the result, so a miss outside it means something real. On the
fair build the band is about two points wide, while the flawed build misses by nine.

## Why 99% and the 1% level everywhere

NIST SP 800-22 judges its tests at the 1% level, so I used the same level for every check, including the band on the
return. One standard across the whole report is easier to explain than three.

## Why a chi-square test on every reel

The return tells you something is wrong and the reel test tells you where. A lab engineer chasing a complaint needs
the second answer, and the report names the reel and the symbol with the biggest gap.

## Why seeded runs

A patron dispute needs a result anyone can repeat. The same game file and the same seed give the same spins on any
computer, and a test proves it.

## Why I checked the NIST examples in the tests

I read sections 2.1 and 2.3 of NIST SP 800-22 Rev. 1a and copied its worked examples into the tests, down to six
decimal places. A randomness test that is slightly wrong still looks like it works, which makes it worse than no
test at all.

## Why the standard library only

Anyone can check my work on a clean machine without installing anything. The one piece Python lacks, the chi-square
tail probability, is a short textbook series and continued fraction, and the tests compare it with closed forms
that have exact answers.

## The honest limits

- It plays about a million spins in a couple of seconds in pure Python, which is enough for a demo and not for a lab
  that runs billions.
- One payline, no bonus rounds and two of NIST's fifteen tests.
- It is not a certified tool and does not follow any regulator's procedure.
