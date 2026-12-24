"""The limo's surfboard: the lid of a grand piano, keys and all. Panels, bones, clips and foam are those of ../../car-boards, whose scripts are only read.
board.py package           ../limo-board.blend, ../limo-board-lods.blend and ../limo-board.json
board.py check             everything car-boards measures, with the finished limo standing on it
board.py car|back|top|under|side [percent] [samples]     pictures in ../work"""
import os, sys
SRC_ = os.path.dirname(os.path.abspath(__file__)); ROOT_ = os.path.dirname(SRC_); ART_ = os.path.dirname(ROOT_); CB = ART_ + '/car-boards/source'
sys.path = [CB] + [p for p in sys.path if os.path.abspath(p or '.') != SRC_]; A_ = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; WHAT = (A_ + ['package'])[0]; sys.dont_write_bytecode = True
import common; common.HOME = ROOT_
import boards, cars
from boards import *
NAME = 'Stretch Limo'; LACQUER, INK, GOLD, SHINE, IVORY, EBONY, FELT = '1b1a24', '0e0e14', 'dba02c', 'ffd76a', 'fff6e0', '15151c', 'b3202e'


def note(b, B, x, y, r, up=1, beam=None):
    """A note as tall as a hand is wide. Up points at whoever follows the board."""
    decal(b, B, [(x + r * (cos(t) * 1.12 - sin(t) * .22), y + r * (sin(t) * .78 + cos(t) * .30)) for t in np.linspace(0, tau, 19)[:-1]], SHINE, .014); s = x - r * .98
    top_ = beam or y - r * 4.4 * up; decal(b, B, strip([(s, y), (s, top_)], r * .15), SHINE, .016); return s, top_


def piano(b):
    # the outline of a grand piano: one long straight side, one that swings in
    def swing(u): t = (u + 1) / 1.32; return .34 + .66 * ease(min(1, max(0, t)))
    B = Board(1.60, .60, -2.86, 2.86, 2.55, 1.85, lambda v: 1 - .02 * v, lambda v: 1., swing, None, thick=.34, rise=.80, kick=.26, bands=(.905, .93))
    def paint(part, side, x, y, e):
        if side == 'core': return FELT
        if side == 'bottom': return 'c98a24' if e < .93 else GOLD                 # the gold iron frame that the strings are on
        if part == 'nose': return GOLD if e > .955 else SHINE if .905 < e < .93 else LACQUER
        return SHINE if .905 < e < .93 else GOLD if e > .955 else LACQUER
    panels(b, B, paint, b.level)
    # five lines of music from the nose to the tail, with a tune that nobody can place
    wave = lambda y, k: (k - 2) * .125 + .16 * sin(y * .9) * max(0, min(1, (-y - 2.2) / 1.2))
    if b.level < 2:
        for k in range(5): decal(b, B, strip([(wave(y, k), y) for y in np.linspace(-4.45, 2.5, 30)], .014), GOLD, .008)
        for i, (y, k) in enumerate(((-3.75, 1), (-3.35, 3), (-2.45, 0), (-2.05, 2), (-1.45, 3), (-.95, 1), (-.35, 2), (.15, 4), (.75, 1), (1.25, 3), (1.75, 0), (2.25, 2))): note(b, B, wave(y, k), y, .115)
    lanes(b, B, [(.95, -2.75, 2.75, .25)], FELT, 'd8404c')
    words(b, B, 'ONE-HIT\nWONDER', 3.46, .44, SHINE, edge='8a5410', fit=(2.7, .72), line=.84)
    # the keys, all along the edge that everybody sees
    y0, y1, W = 4.02, B.back + B.tail - .10, 1.46; n = 21; q = 2 * W / n; b.bone = 'tail'; z = lambda y: B.top(0, y, 0); a = degrees(atan2(z(y1) - z(y0), y1 - y0)); lie = lambda x, y, h: at(x, y, z(y) + h) @ rot('X', a); b.d = 1
    if b.level < 2:
        b.box((0, 0, 0), (2 * W + .16, .07, .10), GOLD, lie(0, y0 - .06, .05), .015); b.box((0, 0, 0), (2 * W + .1, .03, .05), FELT, lie(0, y0 - .005, .04), .006)
        for i in range(n):
            low = .035 if i in (4, 6, 8) else 0                    # someone is still playing
            b.box((0, 0, 0), (q - .012, y1 - y0, .09), IVORY, lie(-W + q * (i + .5), (y0 + y1) / 2, .055 - low), .012)
            if i % 7 not in (2, 6) and i < n - 1: b.box((0, 0, 0), (q * .56, (y1 - y0) * .60, .10), EBONY, lie(-W + q * (i + 1), y0 + (y1 - y0) * .30, .125), .015)
        for s in (-1, 1): b.box((0, 0, 0), (.11, y1 - y0 + .06, .20), LACQUER, lie(s * (W + .06), (y0 + y1) / 2, .09), .03)
    else:
        b.box((0, 0, 0), (2 * W, y1 - y0, .09), IVORY, lie(0, (y0 + y1) / 2, .055), 0); [b.box((0, 0, 0), (q * .7, (y1 - y0) * .6, .10), EBONY, lie(-W + q * (i + 1), y0 + (y1 - y0) * .30, .125), 0) for i in range(n - 1) if i % 7 not in (2, 6)]
    # and the candles from its other end, because every star needs a little light
    b.bone = 'nose'; cx, cy = .62, -4.35; c0 = B.top(cx, cy); seg = (14, 9, 5)[b.level]; M = at(cx, cy, c0 - .01)
    b.lathe([(0, 0), (.21, 0), (.20, .035), (.10, .06), (.045, .10), (.07, .15), (.035, .20), (.035, .44), (.075, .49), (.03, .54), (0, .55)], seg, GOLD, M)
    for i, (x, h) in enumerate(((-.30, .52), (0, .62), (.30, .52))):
        if x: b.tube([M @ V((0, 0, .40)), M @ V((x * .55, 0, .33)), M @ V((x * .98, 0, .38)), M @ V((x, 0, h - .02))], .024, max(4, seg // 2), GOLD)
        N = M @ at(x, 0, h); b.lathe([(0, 0), (.075, 0), (.085, .03), (.05, .035)], seg, SHINE, N); b.lathe([(0, .02), (.047, .03), (.043, .24), (.02, .25), (0, .25)], seg, IVORY, N); b.ball((0, 0, .32), (.032, .032, .075), 'ff9a2e', max(5, seg - 4), max(4, seg // 2), N); b.ball((0, -.01, .30), (.02, .034, .04), 'ffe27a', 5, 4, N) if b.level < 2 else None
    b.d = 0
    furniture(b, B, [(.95, -2.15, .48, .17), (.95, 2.15, .48, .17)], brass=GOLD, rubber='2a2430', lit=SHINE, fins=[(0, 3.9, .95, GOLD, SHINE), (1.15, 3.6, .8, LACQUER, SHINE), (-1.15, 3.6, .8, LACQUER, SHINE)])
    if b.level < 2:                                                                                      # the strings underneath
        for i in range(13): x = -1.32 + i * .22; decal(b, B, strip([(x, y) for y in np.linspace(-2.9 - 1.9 * swing(x / 1.6), 3.2, 14)], .010 + .0009 * i), IVORY, .008, 'under')
    under(b, B, 'THIS SIDE\nLOUD', col=INK, edge=SHINE); return B


SPEC = {NAME: dict(make=piano, belly=.24)}
boards.CARS.clear(); boards.CARS.update(SPEC); cars.FILES.clear(); cars.FILES[NAME] = 'stretch-limo/stretch-limo.blend'
cars.STAGE = cars.STAGE + ('Carpet_', 'CarpetBurrito'); cars.HOME = ROOT_
def run(name, *swaps):
    """One of the car-boards scripts, on this board and in this folder."""
    t = open(CB + '/' + name, encoding='utf8').read()
    for a, c in (('car-boards', 'limo-board'), *swaps): assert a in t, (name, a); t = t.replace(a, c)
    exec(compile(t, name, 'exec'), {'__name__': '__main__', '__file__': CB + '/' + name})


if WHAT == 'package': run('package.py')
elif WHAT == 'check': sys.argv = ['check.py']; run('check.py')
else: sys.argv = ['shots.py', *(('car', NAME, *(A_[1:3] or ('50', '16')), *(('back',) if WHAT == 'back' else ())) if WHAT in ('car', 'back') else (WHAT, *A_[1:3]))]; run('shots.py', ('x * 1.03, 1920, 900', '9.4, 1000, 1500'), ('V((x / 2, .1, 0))', 'V((x / 2, -.3, 0))'))
