"""The clip for a surfer inside the parcel: python surfers.py -> surfer-wrapped.blend and .glb"""
import os

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(HOME, '..', 'juggling-act', 'source', 'surfers.py'), encoding='utf8').read())


def wrapped(arm, f):
    """Arms pinned to his sides, tiny steps, head going left and right to see who is pushing. Root on the ground."""
    a = tau * (f - 1) / 12; w = tau * (f - 1) / 24; s = sin(a); l, r = max(0, s), max(0, -s)
    pose(arm, (3, 4 * s, 3 * s), (0, 0, .015 + .03 * abs(s)), (-3, -2 * s, 0), (-4, -2 * s, 2 * s), (2 + 4 * sin(2 * w), 7 * sin(w), 16 * sin(w)),
         ua=((-.20, .05, -1), (.20, .05, -1)), fa=((.10, -.16, -1), (-.10, -.16, -1)), th=((-.14, -.55 * r - .05, -.98), (.14, -.55 * l - .05, -.98)), ca=((-.02, .55 * r + .05, -.95), (.02, .55 * l + .05, -.95)), foot=((26 * r, 0, -10), (26 * l, 0, 10)))


if __name__ == '__main__':
    save('surfer-wrapped', {'Surfer_Wrapped': (24, wrapped)})
