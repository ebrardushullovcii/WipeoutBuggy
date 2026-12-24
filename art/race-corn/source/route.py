"""Short Cut in metres: the driving line, heights, jumps, shortcuts and widths. Same function names as race-coast/source/route.py,
so the game's race export reads this track like the others. u is metres to the right of the middle line.

The two laps are written out one after the other. Station 0 is the start, L the finish, and the lap is driven at LAP0 to LAP0 + LAP and once
more from there on. So whoever only knows a road from a start to a finish needs no idea of laps. again(a) says which stretch is a repeat."""
import numpy as np
from math import *


def ease(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def window(a, b, x, f=8): return ease(a - f, a, x) * ease(b + f, b, x)


# ---- The course: (length, 0) or (radius, turn). Turns to the left are positive
R_ = 46.
OUT, NET = 80., 45.                                        # a detour swings out this far, and leaves turned by this much
bend = lambda net: [(R_, -OUT), (R_, 2 * OUT), (R_, net - OUT)]                       # every shortcut cuts one of these off
ENTRY = [(128., 0)]
RIGHT, TOP = 46., 174.                                     # the straight between the shortcuts, and the one with the jump, before the way out


def lap(low, side): return [(low, 0), *bend(NET), (26., 0), (R_, 90 - NET), (RIGHT, 0), (R_, 45), (20., 0), *bend(NET), (TOP, 0), (R_, 90), (side, 0), (R_, 90)]


def lay(course):
    x = y = h = l = 0.; out = []
    for r, d in course:
        n = abs(r * radians(d)) if d else r; k = radians(d) / n; out.append((l, x, y, h, k))
        if d: x += (sin(h + radians(d)) - sin(h)) / k; y += (cos(h) - cos(h + radians(d))) / k
        else: x += r * cos(h); y += r * sin(h)
        h += radians(d); l += n
    return np.array(out), np.array([l, x, y, h])


_x, _y = lay(lap(1., 1.))[1][1:3]; _low, _side = 1. - _x, 1. + _y                # the lap closes: one straight runs along +X, the other along -Y
loop = lap(float(_low), float(_side)); LAP = float(lay(loop)[1][0])
UP = len(loop) - 3                                         # the pieces of the lap before the corner where the second lap leaves
EXIT = [(246., 0)]
course = ENTRY + loop + loop[:UP] + EXIT
segs, _end = lay(course); L = float(_end[0])
at = lambda i: float(segs[i, 0])
CUT_GROUND = 'Grass'                                       # the shortcuts lead over flat corn, not over a pier
LAP0 = at(1); SPLIT = float(lay(loop[:UP])[1][0])          # where a lap begins, and how far into it the way to the finish turns off
FORK = LAP0 + LAP + SPLIT                                  # the station where the second lap leaves for the finish
once = [(-60., LAP0 + LAP), (FORK, L + 60.)]               # every road once, without the repeat


def again(a): a = np.asarray(a, float); return (a >= LAP0 + LAP) & (a < FORK)
def first(a): a = np.asarray(a, float); return np.where(again(a), a - LAP, a)          # the station of the same place in the first lap


def line(a):
    i = np.maximum(0, np.searchsorted(segs[:, 0], a, side='right') - 1)
    d, x, y, h, k = segs.T[:, i]
    u = a - d; t = h + k * u; den = np.where(k == 0, 1, k)
    return x + np.where(k == 0, np.cos(h) * u, (np.sin(t) - np.sin(h)) / den), y + np.where(k == 0, np.sin(h) * u, (np.cos(h) - np.cos(t)) / den), t


# ---- Shortcuts: straight on where the road swings out. They end where that line meets the road again
def _chord(a, b0, b1):
    x, y, t = line(a); s = np.linspace(b0, b1, 4001); xx, yy, _ = line(s); v = (xx - x) * sin(t) - (yy - y) * cos(t); k = int(np.flatnonzero(np.diff(np.sign(v)))[-1])
    return float(a), float(s[k] - v[k] * (s[k + 1] - s[k]) / (v[k + 1] - v[k]))


n0 = len(ENTRY); _c = [_chord(at(n0 + 1), at(n0 + 2), at(n0 + 5)), _chord(at(n0 + 9), at(n0 + 10), at(n0 + 12) + 30.)]
PLACES = ['Straight Through', 'Over the Barn']
cuts = _c + [(a + LAP, b + LAP) for a, b in _c]            # the second lap has them again
cut_names = PLACES + [n + ', lap 2' for n in PLACES]


def cutlen(i):
    a, b = cuts[i]; return hypot(*(np.array(line(a)) - np.array(line(b)))[:2])


def shortcut_width(i, l): return 6.5 + 5.5 * ease(56, 20, np.minimum(l, cutlen(i) - l))


# ---- Jumps: lip station, floor before the kick, slope at the lip, height where the landing ends, open gap
KICK = 20.
BASE = 12.                                                 # all heights below are from here. The game puts everyone back who is lower than -1.2 m, and splashes below 2.5 m
JUMP_AT = [LAP0 + LAP - R_ * pi / 2 - float(_side) + 52., LAP0 + SPLIT - TOP + 82., FORK + 122.]
SPOTS = ['The hay ditch', 'The tractor', 'Over the fence']
_order = [(JUMP_AT[1], 1), (JUMP_AT[0], 0), (JUMP_AT[1] + LAP, 1), (JUMP_AT[2], 2)]        # as you meet them
SHAPE = [((BASE + 3.2, .25, 16.), (1.7, .13, 22., 58.)), ((BASE + 3.6, .26, 18.), (1.8, .13, 22., 60.)), ((BASE + 5.2, .28, 22.), (1.8, .16, 32., 74.))]      # floor, slope, gap · first drop, landing slope, how long, end
J = [p for p, _ in _order]; which = [k for _, k in _order]
fall = [SHAPE[k][1] for k in which]
jumps = [(p, g, m, g + m * KICK / 2 - (d + s * a + s * (b - a) / 2), gap) for p, k in _order for (g, m, gap), (d, s, a, b) in [SHAPE[k]]]
jump_names = [SPOTS[k] for k in which]
_floor = {k: (p, jumps[which.index(k)]) for p, k in ((JUMP_AT[0], 0), (JUMP_AT[1], 1), (JUMP_AT[2], 2))}

# ---- Heights. Keys are stations of the first lap; the ends of the lap and the two forks are level, so roads that touch agree
P0 = LAP0; c0, c1 = cuts[0], cuts[1]
_lap = [(P0 - 50, BASE + 3.), (P0 + 6, BASE + 3.), (c0[0] - 14, BASE + 3.8), (c0[0] + 54, BASE + 3.8), (c0[0] + 105, BASE + 5.4), (c0[0] + 165, BASE + 3.2), (c0[1] - 40, BASE + 3.6), (c0[1] + 16, BASE + 3.6)]
_lap += [(c1[0] - 14, BASE + 4.4), (c1[0] + 64, BASE + 4.4), (c1[0] + 110, BASE + 7.4), (c1[0] + 170, BASE + 4.6), (c1[1] - 40, BASE + 3.4), (c1[1] + 14, BASE + 3.4)]
_lap += [(JUMP_AT[1] - 20, SHAPE[1][0][0]), (JUMP_AT[1] + SHAPE[1][1][3], _floor[1][1][3]), (P0 + SPLIT + 66, _floor[1][1][3])]
_lap += [(JUMP_AT[0] - 20, SHAPE[0][0][0]), (JUMP_AT[0] + SHAPE[0][1][3], _floor[0][1][3]), (P0 + LAP - 72, BASE + 3.), (P0 + LAP, BASE + 3.)]
keys = [(-90., BASE + 1.6), (30., BASE + 1.6)] + _lap + [(a + LAP, z) for a, z in _lap if P0 + 1 < a < P0 + SPLIT - 1] + [(FORK - 4, _floor[1][1][3]), (FORK + 50, _floor[1][1][3]), (JUMP_AT[2] - 20, SHAPE[2][0][0]), (JUMP_AT[2] + SHAPE[2][1][3], _floor[2][1][3]), (L + 200, _floor[2][1][3])]
crests = [(34., 1.4), (64., .9)]
crests_lap = [(c0[0] + 74, .9), (c0[0] + 132, .9), (c0[0] + 190, .9), (c1[0] + 74, .9), (c1[0] + 132, .9), (c1[0] + 190, .9), (P0 + LAP - 72 - 12, 1.2)]
crests += sorted(crests_lap + [(a + LAP, q) for a, q in crests_lap if a < P0 + SPLIT])
CREST_L = 17.; assert all(q - CREST_L > p + SHAPE[k][1][3] or q + CREST_L < p - KICK for q, _ in crests for p, k in _order), 'a crest runs into a jump'
bridges = [LAP0 + 50., at(n0 + 6) + RIGHT / 2, L - 30.]     # where hay can be dropped. Their posts stand where no landing car comes down: twice in the lap, once on the way out
_d, _h = np.array(keys).T; assert np.all(np.diff(_d) > 0), [(round(a), round(b)) for a, b in zip(_d, _d[1:]) if b <= a]


def grade(a):
    a = np.asarray(a, float); i = np.clip(np.searchsorted(_d, a) - 1, 0, len(_d) - 2)
    z = _h[i] + (_h[i + 1] - _h[i]) * ease(_d[i], _d[i + 1], a)
    for p, q in crests: z = z + q * np.clip(1 - np.abs(a - p) / CREST_L, 0, 1) ** 1.35
    for (p, g, m, shelf, gap), (d, s, u1, run) in zip(jumps, fall):
        u = a - p
        z = np.where((u >= -KICK) & (u <= 0), g + m / (2 * KICK) * (KICK + u) ** 2, z)
        z = np.where((u > 0) & (u < run), g + m * KICK / 2 - d - s * u + s * np.maximum(u - u1, 0) ** 2 / (2 * (run - u1)), z)
    return z


def racing(a):
    """Half the width between the kerbs."""
    a = np.asarray(a, float); w = 10 + 1.6 * ease(.07, .36, abs(line(a + 10)[2] - line(a - 10)[2]))
    for p, *_ in jumps: w = np.maximum(w, 10 + 5 * window(p - 20, p, a, 24))
    return w


def width(a):
    w = racing(a)
    for (p, g, m, h, gap), (_, _, _, run) in zip(jumps, fall): w = np.maximum(w, 10 + 14 * window(p + gap + 3, p + run, a, 28) * ease(p, p + gap, a))
    return w


def shoulder(a):
    a = np.asarray(a, float); w = 13. + 0 * a
    for p, *_ in jumps: w = np.maximum(w, 13 + 14 * window(p - 21, p + 1, a, 16))
    for (p, g, m, h, gap), (_, _, _, run) in zip(jumps, fall): w = np.maximum(w, 13 + 14 * window(p, p + run, a, 26))
    return w


def bank(a):
    a = np.asarray(a, float); b = (line(a + 12)[2] - line(a - 12)[2]) * .2
    for p, q in cuts: b = b * ease(46, 72, abs(a - p)) * ease(46, 72, abs(a - q))
    for p in (LAP0, LAP0 + LAP): b = b * np.where(a < p + 13, ease(-80, -100, a - p), 1)          # level where roads meet
    b = b * np.where((a > LAP0 + SPLIT - 13) & (a < LAP0 + SPLIT + 100), ease(80, 100, a - LAP0 - SPLIT), 1)
    return b


def surface(a, u):
    v = np.minimum(np.abs(u), 6.)
    return grade(a) + u * bank(a) - .095 * (v / 10.) ** 2 - .011 * np.maximum(np.abs(u) - 6, 0)


def ramp_z(i, a, u): return surface(a, u) - ease(20, 27, np.abs(u)) * .8 * (np.clip((a - jumps[i][0] + 20) / 20, 0, 1) ** 2)


def cross(a, u=0):
    x, y, t = line(a); return x + np.sin(t) * u, y - np.cos(t) * u, surface(a, u)


# ---- The shortcuts lie on the field itself. The second one goes over a barn that has sunk in up to its roof
BARN = (.5, 15., 3.6)                                      # where on the shortcut, half its length along the way, height of the ridge


def field_way(i, l):
    a, b = cuts[i % 2]; d = cutlen(i % 2); return grade(a) + (grade(b) - grade(a)) * ease(54, d - 54, np.asarray(l, float)) + .7 * window(80, d - 80, l, 25)


def roof(l, u):
    """Height of the barn's roof above the field. It reaches the ground on all four sides."""
    return BARN[2] * np.clip(1 - np.maximum(np.abs(l - BARN[0] * cutlen(1)) / BARN[1], (np.abs(u) - 9.) / 13.), 0, 1) ** 1.12


def deck(i, l, u=0):
    d = cutlen(i % 2); l = np.asarray(l, float); z = field_way(i, l) + .03
    if i % 2: z = z + roof(l, 0)
    return z - .16 * ease(.86, 1., np.abs(u) / shortcut_width(i, l))         # its edge dips under the field, so there's nothing to catch on


def short(i, l, u=0):
    a, b = cuts[i]; x, y, t = line(a); return x + l * np.cos(t) + u * np.sin(t), y + l * np.sin(t) - u * np.cos(t), deck(i, l, u)


if __name__ == '__main__':
    print('finish %.1f, a lap %.1f from station %.1f, the way out at %.1f of it. Straights %.1f and %.1f' % (L, LAP, LAP0, SPLIT, _low, _side)); print('end at %.1f, %.1f heading %.1f' % (_end[1], _end[2], degrees(_end[3])))
    gap = np.array(line(LAP0 + LAP)) - np.array(line(LAP0)); print('the lap closes within', np.abs(gap[:2]).max(), 'heights', float(grade(LAP0 + LAP) - grade(LAP0)))
    a = np.arange(LAP0 + LAP, FORK, .5); print('the repeat differs by at most %.4f m, slope of the cross %.4f' % (np.abs(grade(a) - grade(a - LAP)).max(), np.abs(bank(a) - bank(a - LAP)).max()))
    for i, (p, q) in enumerate(cuts): print('cut %-26s %.1f to %.1f: %.1f m instead of %.1f, ratio %.3f, joins at %.0f degrees' % (cut_names[i], p, q, cutlen(i), q - p, cutlen(i) / (q - p), degrees(line(q)[2] - line(p)[2])))
    print('jumps', [(n, *[round(float(q), 2) for q in j]) for n, j in zip(jump_names, jumps)]); print('hay', [round(b, 1) for b in bridges])
    s = np.arange(-24, L + 1, 1.); g = np.gradient(grade(s), s); ok = np.ones(len(s), bool)
    for p, *_ in jumps: ok &= (s < p - 21) | (s > p + 23)
    k = np.where(ok, abs(g), 0); print('steepest %.2f at %d' % (k.max(), s[k.argmax()]), '| driven without shortcuts %.0f m, with all four %.0f m' % (L, L - sum(q - p - cutlen(i) for i, (p, q) in enumerate(cuts))))
    from PIL import Image, ImageDraw
    x, y, _ = line(s); im = Image.new('RGB', (1500, 1000), 'white'); dr = ImageDraw.Draw(im); sc = min(1400 / np.ptp(x), 780 / np.ptp(y)); P = lambda a, b: (50 + (a - x.min()) * sc, 830 - (b - y.min()) * sc); print('extent', x.min(), x.max(), y.min(), y.max())
    dr.line([P(a, b) for a, b in zip(x, y)], fill='#b0a080', width=int(20 * sc))
    for i in (0, 1): l = np.arange(0, cutlen(i), 4.); xx, yy, _ = short(i, l); dr.line([P(a, b) for a, b in zip(xx, yy)], fill='#2090c0', width=int(13 * sc))
    for v in range(0, int(L), 50): a, b, _ = line(v); dr.text(P(float(a), float(b)), '%d/%.0f' % (v, grade(v)), fill='black')
    for q, c in ((J, 'red'), (bridges, 'purple')):
        for p in q: a, b, _ = line(p); u = P(float(a), float(b)); dr.ellipse([u[0] - 7, u[1] - 7, u[0] + 7, u[1] + 7], fill=c)
    dr.line([(50 + (t + 24) * 1400 / (L + 24), 985 - (h - BASE + 2) * 9) for t, h in zip(s, grade(s))], fill='navy', width=2); im.save('work/route.png')
