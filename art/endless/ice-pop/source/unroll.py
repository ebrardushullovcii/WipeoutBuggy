"""How the painted picture wraps round the edges of the pop, so nothing is smeared on the sides. Used by pop.py and paint.py."""


def bend(t):
    """How much longer the way over the rounded edge is than the straight way, t from 0 (flat) to 1 (the very edge)."""
    t = max(0., min(1., t)); return .34 * (1 - (1 - t ** 2.5) ** .4) * .9


def unroll_x(x): return (abs(x) + bend((abs(x) - .32) / .34)) * (1 if x > 0 else -1)
def unroll_z(z): return z + bend((z - 2.84) / .34) - bend((1.26 - z) / .34)


SHEET_X = 2 * unroll_x(.66) + .04
LOW_Z = unroll_z(.92) - .02
SHEET_Z = unroll_z(3.18) + .02 - LOW_Z
