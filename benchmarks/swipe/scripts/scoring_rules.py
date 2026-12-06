"""Scoring rules shared by the archived score and live status."""
from functools import lru_cache
from math import comb


@lru_cache(maxsize=32768)
def letters(s):
    return "".join(c for c in s.lower() if ("a" <= c <= "z") or (0x7F < ord(c) < 0xFFFD))


def mcnemar(x, y):
    n = x + y
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, k) for k in range(min(x, y) + 1)) / 2**n)
