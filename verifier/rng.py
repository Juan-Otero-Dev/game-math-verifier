"""Tests for randomness. The two bit tests follow NIST SP 800-22 Rev. 1a, sections 2.1 and 2.3, and every test
here uses NIST's 1% level: a p-value under 0.01 fails."""
from math import erfc, exp, inf, lgamma, log, sqrt

LEVEL = 0.01


def bits_from(rng, n):
    """Draw n bits from a generator, 32 at a time, as a string of zeros and ones."""
    words = -(-n // 32)
    return "".join(f"{rng.getrandbits(32):032b}" for _ in range(words))[:n]


def monobit(bits):
    """Frequency (monobit) test: a fair source gives about as many ones as zeros."""
    total = sum(1 if b == "1" else -1 for b in bits)
    return erfc(abs(total) / sqrt(len(bits)) / sqrt(2))


def runs(bits):
    """Runs test: a fair source flips between zeros and ones neither too often nor too rarely.
    NIST runs it only after the frequency check passes, and scores it 0 otherwise."""
    n = len(bits)
    pi = bits.count("1") / n
    if abs(pi - 0.5) >= 2 / sqrt(n):
        return 0.0
    v = 1 + sum(a != b for a, b in zip(bits, bits[1:]))
    return erfc(abs(v - 2 * n * pi * (1 - pi)) / (2 * sqrt(2 * n) * pi * (1 - pi)))


def chi_square(observed, expected):
    """Pearson's chi-square test. Returns the statistic and its p-value, with one fewer degree of freedom than there
    are categories. A count in a category that should be empty fails outright."""
    stat = 0.0
    for o, e in zip(observed, expected):
        if e == 0:
            if o:
                return inf, 0.0
            continue
        stat += (o - e) ** 2 / e
    return stat, upper_gamma(sum(e > 0 for e in expected) - 1, stat)


def upper_gamma(dof, stat):
    """The chance of a chi-square statistic this large or larger, Q(dof/2, stat/2). The standard library has no
    incomplete gamma function, so this is the textbook series below the mean and Lentz's continued fraction above it."""
    a, x = dof / 2, stat / 2
    if x <= 0:
        return 1.0
    scale = exp(-x + a * log(x) - lgamma(a))
    if x < a + 1:
        term = total = 1 / a
        k = a
        while term > total * 1e-15:
            k += 1
            term *= x / k
            total += term
        return 1 - total * scale
    tiny = 1e-300
    b, c, d = x + 1 - a, 1 / tiny, 1 / (x + 1 - a)
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1 / (d if abs(d) > tiny else tiny)
        c = b + an / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
    return scale * h
