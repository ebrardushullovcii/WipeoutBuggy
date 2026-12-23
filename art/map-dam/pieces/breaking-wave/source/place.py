"""Where every piece stands at any second of the finale. The game needs the same few lines. Seconds count from the moment the king is beaten."""
import json
import os
from math import atan, atan2, cos, floor, hypot, sin

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); PLAN = json.load(open(os.path.join(HERE, '..', '..', '..', 'finale.json')))
WIDE, HIGH = 24., 32.                     # one tile at size 1; the crest fits the map's wave when it is 32 m high
bend = lambda x: (x / 1000) ** 2 * 330    # the arms of the map's wave reach round the lake
swell = lambda x: (1 + .05 * sin(x * .021) + .035 * sin(x * .047 + 1)) * (1 - .45 * (abs(x) / 1000) ** 2)      # and its crest goes up and down


def wave(t):
    """Foot of the wave at x = 0, and its height."""
    a = np.array(PLAN['breaking_wave_foot_y_height']); return float(np.interp(t, a[:, 0], a[:, 1])), float(np.interp(t, a[:, 0], a[:, 2]))
def level(t): a = np.array(PLAN['water_level']); return float(np.interp(t, a[:, 0], a[:, 1]))


def row(t, half, ground=lambda x, y: -1., size=None):
    """All tiles from -half to half: (piece, x, y, z, size, tilt forward, tilt sideways, turn). Tiles are counted from the middle, so none pops up when they shrink."""
    foot, H = wave(t); s = size or max(H / HIGH, .5); out = []; n = int(half / (WIDE * s)) + 1; w = level(t)
    for i in range(-n, n + 1):
        x = i * WIDE * s; turn = -atan(2 * x / 1e6 * 330); g = lambda a, b: max(ground(a, b), w); y = foot - bend(x); e = WIDE * s / 2
        z = (g(x - e * .7, y) + g(x, y) + g(x + e * .7, y) + g(x, y + 5 * s)) / 4; side = atan2(g(x + e, y) - g(x - e, y), 2 * e)
        out.append(('Foam Roll %d' % ((i * 2) % 3 + 1), x, y, z, s, 0., side, turn))
        if H < HIGH / 2: continue              # by then there is no lip left to break
        lift = lambda q: .95 * H * (swell(q) - 1); out.append(('Foam Crest %d' % (i % 2 + 1), x, foot + 1.2 * H - bend(x), w0(w) + lift(x), s, 0., atan2(lift(x + e) - lift(x - e), 2 * e), turn))
    return out
def flood(foot, half, ground, water, size=.5, middle=0.):
    """The same tiles at a fixed size, for the two floods in the fight. foot(x) is where the front stands."""
    n = int(half / (WIDE * size)) + 1; out = []
    for i in range(-n, n + 1): x = middle + i * WIDE * size; y = foot(x); out.append(('Foam Roll %d' % ((i * 2) % 3 + 1), x, y, max(water, min(ground(x, y), water + 1.5)), size, 0., 0., atan2(foot(x + 3) - foot(x - 3), 6)))
    return out
def w0(w): return max(w - 1, -1.)
