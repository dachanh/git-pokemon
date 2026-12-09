"""Shiny rolls that are rare, deterministic, and permanent.

The games give you a 1/8192 chance each time you meet a creature. Here a
"meeting" is every ten contributions, and the roll is derived from your GitHub
user id, so the answer is the same on every run: once you have found a shiny it
stays found, and nobody can refresh their way into one.
"""
from __future__ import annotations

import hashlib

DEFAULT_ODDS = 8192
ROLL_EVERY = 10


def rolls(total: int, roll_every: int = ROLL_EVERY) -> int:
    return max(0, total // roll_every) + 1


def is_shiny(user_id: int | str, species_id: int | str, total: int,
             odds: int = DEFAULT_ODDS, roll_every: int = ROLL_EVERY) -> bool:
    if odds <= 1:
        return odds == 1
    for roll in range(rolls(total, roll_every)):
        seed = f"{user_id}:{species_id}:{roll}".encode()
        if int.from_bytes(hashlib.sha256(seed).digest()[:4], "big") % odds == 0:
            return True
    return False


def chance(total: int, odds: int = DEFAULT_ODDS, roll_every: int = ROLL_EVERY) -> float:
    """The odds of having found one by now, as a fraction."""
    return 1.0 - (1.0 - 1.0 / odds) ** rolls(total, roll_every)
