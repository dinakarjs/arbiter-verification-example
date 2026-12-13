"""Abstract round-robin arbiter and deliberately faulty implementations.

AI-assisted portfolio example, created December 2026; no employer RTL.
A grant is a completed service, gated by ready. No held valid output is modeled.
"""
from typing import NamedTuple


class Input(NamedTuple):
    requests: int
    ready: bool
    reset: bool = False


def step(n: int, pointer: int, inp: Input, variant: str = 'reference'):
    if not 1 <= n <= 16 or not 0 <= pointer < n:
        raise ValueError('Require 1 <= n <= 16 and 0 <= pointer < n')
    if not 0 <= inp.requests < 1 << n:
        raise ValueError('Request mask exceeds configured width')
    if variant not in VARIANTS:
        raise ValueError('Unknown variant')
    if inp.reset:
        return 0, 0
    if not inp.ready and variant != 'ignore_backpressure':
        return 0, pointer
    candidates = [i for i in range(n) if inp.requests & (1 << i)]
    if not candidates:
        return 0, pointer
    if variant == 'fixed_priority':
        winner = candidates[0]
    else:
        winner = next((pointer + k) % n for k in range(n)
                      if inp.requests & (1 << ((pointer + k) % n)))
    grant = inp.requests if variant == 'multi_grant' else 1 << winner
    nxt = pointer if variant == 'frozen_pointer' else (winner + 1) % n
    return grant, nxt


VARIANTS = ('reference', 'multi_grant', 'ignore_backpressure',
            'frozen_pointer', 'fixed_priority')
