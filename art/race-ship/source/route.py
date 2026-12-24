"""Abandon Ship in metres: the driving line, heights, jumps, shortcuts and widths. The function names are the ones of race-coast and
race-canyon, so the game's race export reads this track too. `a` is metres along the road, `u` metres to the right of its middle,
`l` metres along a shortcut. The start line is the origin, +X is the ship's bow, the sea is at 0."""
from math import *
import numpy as np

# Radius and turn, or length and 0. Turns to the left are positive.
# Forward on the port side, back on the starboard side, down the slide at the stern, and forward along the middle to the bow door.
course = [(78, 0), (50, -58), (58, 116), (50, -58), (152, 0),             # sun deck, kitchen, ballroom
          (60, -90), (90, 0), (60, -90), (48, 0),                         # round the front of the ship
          (50, -58), (58, 116), (50, -58), (152, 0),                      # cabins, stairwell
          (52.5, -180),                                                   # the slide
          (40, 0), (70, 25), (70, -50), (70, 25), (507, 0),               # car deck, bow door, beach
          (70, 36), (66, -72), (70, 36), (90, 0)]                         # corn


def ease(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def window(a, b, x, f=8):
    """1 between a and b, 0 outside, soft over f metres."""
    return ease(a - f, a, x) * ease(b + f, b, x)


def _walk():
    x = y = t = s = 0.; out = []
    for r, d in course:
        length = abs(r * radians(d)) if d else r; k = radians(d) / length; out.append((s, x, y, t, k))
        if d: x += (sin(t + radians(d)) - sin(t)) / k; y += (cos(t) - cos(t + radians(d))) / k
        else: x += r * cos(t); y += r * sin(t)
        t += radians(d); s += length
    return np.array(out), s


segs, L = _walk()


def line(a):
    """x, y and heading of the middle of the road."""
    i = np.maximum(0, np.searchsorted(segs[:, 0], a, side='right') - 1); d, x, y, h, k = segs.T[:, i]
    v = a - d; t = h + k * v; den = np.where(k == 0, 1, k)
    return x + np.where(k == 0, np.cos(h) * v, (np.sin(t) - np.sin(h)) / den), y + np.where(k == 0, np.sin(h) * v, (np.cos(h) - np.cos(t)) / den), t


def at(i): return float(segs[i, 0])                                       # the station where a piece of the course begins


cuts = [(at(1), at(4)), (at(9), at(12))]
cut_names = ['Room Service', 'Adjoining Rooms']
CAR = at(18)                                                              # the long straight through the car deck starts here

# ---- Jumps. The last 20 m before a lip are a wooden kick
KICK = 20.
J = [at(4) + 50, at(12) + 50, CAR + 193, CAR + 402]
_floor = [(28.6, .27, 16.), (26.4, .30, 18.), (7.4, .32, 16.), (13.2, .30, 20.)]           # floor before the kick, slope at the lip, open gap
fall = [(2.0, .13, 22., 62.), (2.0, .14, 24., 66.), (2.2, .12, 20., 58.), (1.6, .20, 36., 82.)]   # first drop below the lip, landing slope, how long it lasts, end of the landing
jumps = [(p, g, m, g + m * KICK / 2 - (d + s * b + s * (e - b) / 2), gap) for p, (g, m, gap), (d, s, b, e) in zip(J, _floor, fall)]
jump_names = ['Ballroom', 'Stairwell', 'Hole in the ship', 'Bow door']
INSIDE = (66., J[3])                                                      # the road is inside the ship between these stations
SLIDE = (at(13), at(14))
bridges = [(at(6) + at(7)) / 2, at(14) + 24., J[2] + 98.]                  # what you can drop: chandelier, lifeboat, car

keys = [(-90, 31), (34, 31), (72, 29.4), (110, 29.2), (165, 28.0), (215, 29.2), (270, 28.2), (J[0] - 20, 28.6), (J[0] + 62, jumps[0][3]),
        (450, jumps[0][3]), (520, 25.6), (590, 24.6), (650, 26.6), (720, 26), (at(9), 26.), (830, 25.2), (885, 26.6), (940, 25.4), (at(12), 26.2), (J[1] - 20, 26.4), (J[1] + 66, jumps[1][3]),
        (SLIDE[0] - 8, jumps[1][3]), (SLIDE[1] - 4, 6.), (SLIDE[1] + 40, 5.6), (CAR - 60, 6.8), (CAR + 10, 5.4), (CAR + 90, 6.6), (J[2] - 20, 7.4), (J[2] + 58, jumps[2][3]), (J[2] + 88, jumps[2][3] + .4),
        (J[3] - 20, 13.2), (J[3] + 82, jumps[3][3]), (at(19) + 40, 5.), (at(20) + 40, 4.6), (at(22), 7.), (L - 20, 8.), (L + 200, 8.)]
_d, _h = np.array(keys).T; assert np.all(np.diff(_d) > 0), _d
# Crests to hop over between the jumps: station and height. High ones on straights, low ones in bends, clear of lips, landings and
# the first 60 m beside a shortcut, where both share one floor
crests = [(44, 1.4), (155, .8), (187, 1.1), (219, .9), (432, 1.1), (492, 1.1), (536, 1.1), (640, 1.1), (690, 1.1), (742, 1.4), (852, .8), (884, 1.1), (916, .9),
          (1190, .5), (1262, .4), (1376, 1.1), (1416, 1.1), (CAR + 26, 1.9), (CAR + 74, 1.9), (CAR + 122, 1.9), (at(19) + 24, 1.1), (at(20) + 20, 1.1), (at(20) + 64, 1.1), (at(22) + 6, 1.4), (L - 36, 1.9)]
CREST_L = 17.
_ca = np.arange(0, L, .05); _cz = sum(q * np.clip(1 - np.abs(_ca - p) / CREST_L, 0, 1) ** 1.35 for p, q in crests)      # looked up, because everything asks for heights all the time


def grade(a):
    """Height of the middle of the road."""
    a = np.asarray(a, float); i = np.clip(np.searchsorted(_d, a) - 1, 0, len(_d) - 2)
    z = _h[i] + (_h[i + 1] - _h[i]) * ease(_d[i], _d[i + 1], a)
    z = z + np.interp(a, _ca, _cz)
    for (p, g, m, _, gap), (d, s, b, run) in zip(jumps, fall):
        v = a - p
        z = np.where((v >= -KICK) & (v <= 0), g + m / (2 * KICK) * (KICK + v) ** 2, z)
        z = np.where((v > 0) & (v < run), g + m * KICK / 2 - d - s * v + s * np.maximum(v - b, 0) ** 2 / (2 * (run - b)), z)
    return z


def racing(a):
    """Half the width between the kerbs: 10 m, more in tight bends and before a jump."""
    a = np.asarray(a, float); w = 10 + 1.6 * ease(.07, .36, abs(line(a + 10)[2] - line(a - 10)[2]))
    for p, *_ in jumps: w = np.maximum(w, 10 + 5 * window(p - 20, p, a, 24))
    return w


def width(a): return shoulder(a)


def shoulder(a):
    """Half the flat width. Beyond it the floor curves up, inside the ship and also beside the corn."""
    a = np.asarray(a, float); w = 13.5 + 1.5 * window(-60, 60, a, 20) + 2.5 * window(J[3] + 60, L + 60, a, 30)
    for c in cuts:
        for p in c: w = np.maximum(w, 13.5 + 4. * window(p - 14, p + 14, a, 22))
    for (p, _, _, _, gap), (_, _, _, run) in zip(jumps, fall): w = np.maximum(w, 13.5 + 11.5 * ease(p - 45, p - 21, a) * ease(p + run + 40, p + run - 18, a))      # it narrows slowly, so nobody runs into a corner
    p = J[3]; return np.maximum(w, 13.5 + 24 * window(p + 34, p + 92, a, 24))   # the beach is wide: here cars come down far off line


def cutlen(i):
    a, b = cuts[i]; return hypot(*(np.array(line(a)) - np.array(line(b)))[:2])


def shortcut_width(i, l): return 8. + 4. * ease(56, 20, np.minimum(l, cutlen(i) - l))


LEAN = .055                                                               # 3 degrees


def lean(a):
    """How the floor hangs to one side on the straights, because the ship does. Level before and on every jump and fork, and off the ship."""
    a = np.asarray(a, float); k = window(SLIDE[1] + 30, J[2] - 70, a, 24) * np.sin((a - SLIDE[1]) / 34.) + window(at(6) + 10, at(7) - 10, a, 26) - window(J[2] + 84, J[3] - 60, a, 20)
    return LEAN * k


def bank(a):
    """Sideways slope of the road, positive when the right side is higher."""
    a = np.asarray(a, float); b = (line(a + 12)[2] - line(a - 12)[2]) * (.235 + .20 * window(SLIDE[0] + 12, SLIDE[1] - 16, a, 26))      # the slide is banked more
    for p in np.ravel(cuts): b = b * ease(26, 49, abs(a - p))
    return b + lean(a)


def surface(a, u):
    v = np.minimum(np.abs(u), 6.)
    return grade(a) + u * bank(a) - .095 * (v / 10.) ** 2 - .011 * np.maximum(np.abs(u) - 6, 0)


def ramp_z(i, a, u):
    """The wooden kick before jump i, and the ground on both sides of it."""
    p = jumps[i][0]; return surface(a, u) - ease(20, 27, np.abs(u)) * .8 * np.clip((a - p + 20) / 20, 0, 1) ** 2


def cross(a, u=0):
    x, y, t = line(a); return x + np.sin(t) * u, y - np.cos(t) * u, surface(a, u)


def deck(i, l, u=0):
    """Height of a shortcut. Over the buffet in two hops, or through the cabins with a sill in every door."""
    a, b = cuts[i]; d = cutlen(i); l = np.asarray(l, float); z = grade(a) + (grade(b) - grade(a)) * ease(0, d, l)
    r = course[1 if i == 0 else 9][0]; beside = lambda k: r * np.arcsin(np.clip(k / r, 0, .92))            # near both ends the road runs beside it, and they share every bump, so there's no ledge between them
    z = z + (grade(a + beside(l)) - z) * ease(58, 44, l) + (grade(b - beside(d - l)) - z) * ease(58, 44, d - l) + .018
    if i == 0:
        z = z + 1.3 * window(88, d - 88, l, 36)
        for p in (d * .38, d * .64): z = z + 1.2 * np.clip(1 - np.abs(l - p) / 16., 0, 1) ** 1.35
    else:
        for p in (d * .32, d * .5, d * .68): z = z + .9 * np.clip(1 - np.abs(l - p) / 15., 0, 1) ** 1.35
    return z + 0 * u


def short(i, l, u=0):
    x, y, t = line(cuts[i][0]); return x + l * np.cos(t) + u * np.sin(t), y + l * np.sin(t) - u * np.cos(t), deck(i, l, u)


# ---- The room round the road. Beyond the flat part the floor curves up to a shelf, and only behind that stands a wall
BERM = 10.


def berm(e):
    """Height of the curved edge, e metres outside the flat part. Never steeper than 35 degrees."""
    e = np.asarray(e, float); s = .7; k = np.clip(e - 2., 0, None); top = 5.4
    low = np.where(k < top, s * k * k / (2 * top), s * top / 2 + s * (k - top))
    return np.where(e < 8.4, low, s * top / 2 + s * 1.0 + .5 * ease(8.4, 11., e))


UNDER = (J[2] + 60, J[2] + 128)                                           # here the car deck passes below the front of the upper decks


def ceiling(a):
    """Lowest part of the roof. High enough for the chase camera, which hangs 4.7 m above a car that may be in the air."""
    a = np.asarray(a, float); v = np.arange(-54, 25, 3.)
    z = np.max([grade(a + k) for k in v], 0) + 14.5; return np.minimum(z, 21.6 + 40 * (1 - window(UNDER[0], UNDER[1], a, 16)))


# Stretches between the wooden kicks and the gaps
sand = [(-60., J[0] - 20)] + [(J[k] + jumps[k][4], J[k + 1] - 20) for k in range(3)] + [(J[3] + jumps[3][4], L + 60)]

if __name__ == '__main__':
    aa = np.linspace(0, L, 20000); q = np.array(cross(aa)); print('finish', round(L, 1), 'at', [round(float(v), 1) for v in line(L)], '| length in space', round(np.linalg.norm(np.diff(q, axis=1), axis=0).sum(), 1))
    for i, (a, b) in enumerate(cuts): print('shortcut', cut_names[i], round(a, 1), round(b, 1), 'length', round(cutlen(i), 1), 'saves', round(b - a - cutlen(i), 1))
    for n, j in zip(jump_names, jumps): print('jump', n, [round(float(v), 2) for v in j], 'x', round(float(line(j[0])[0])))
    print('slide', SLIDE, 'car deck', round(CAR, 1), 'drops', [round(b, 1) for b in bridges], 'pieces', [round(float(v)) for v in segs[:, 0]])
    g = np.gradient(grade(aa), aa); ok = np.ones(len(aa), bool)
    for p, *_ in jumps: ok &= (aa < p - 21) | (aa > p + 20)
    k = np.where(ok, abs(g), 0); print('steepest', round(float(k.max()), 2), 'at', round(float(aa[k.argmax()])), '| most sideways', round(float(abs(bank(aa)).max()), 2), '| lowest', round(float(grade(aa).min()), 1))
    s = np.arange(-24, L + 60, 2.); x, y, _ = line(s); d = np.hypot(x[:, None] - x, y[:, None] - y); w = shoulder(s) + BERM; room = np.where(abs(s[:, None] - s) > 150, d - w[:, None] - w, 999.)
    i, j = np.unravel_index(room.argmin(), room.shape); print('least room between two parts of the course, walls included: %.1f m at %d and %d' % (room[i, j], s[i], s[j]))
