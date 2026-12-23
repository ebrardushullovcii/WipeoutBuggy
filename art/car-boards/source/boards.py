"""The six boards, one for every car. Each has the same panels, bones and clips, and its own shape, paint and joke."""
from shape import *

TIP = lambda p=2.4, k=.6: lambda v: max(.03, (1 - v ** p) ** k)          # an ordinary nose
SEAM = '16263a'


def lanes(b, B, wheels, col, line):
    """Grip pads where the tyres stand."""
    for x, y0, y1, half in wheels:
        for s in (-1, 1) if x else (1,):
            decal(b, B, [(s * x - half, y0), (s * x + half, y0), (s * x + half, y1), (s * x - half, y1)], col, .006); n = int((y1 - y0) / .3)
            if not b.level:
                for i in range(1, n): y = y0 + (y1 - y0) * i / n; decal(b, B, strip([(s * x - half * .86, y + .07), (s * x, y - .05), (s * x + half * .86, y + .07)], .022), line, .01)


def furniture(b, B, wheels, seams=(.55,), brass='e0a02c', rubber='22303c', lit='ffc93a', fins=None, cants=(0, .12, -.12)):
    """Hinges, wheel wedges and fins. wheels: (x, y, radius, half width)."""
    if b.level < 2:
        for x, y, r, half in wheels:
            for s in (-1, 1) if x else (1,):
                for way in (-1, 1): chock(b, B, s * x, y + way * (sqrt(r * r - (r - .13) ** 2) + .1 if r > .2 else r), half, way, rubber, lit)
        for f in seams:
            for s in (-1, 1): hinge(b, B, s * f * B.w, B.front, 'y', brass); hinge(b, B, s * f * B.w, B.back, 'y', brass)
        for y in (-.32, .32): [hinge(b, B, s * B.hinge, y, 'x', brass) for s in (-1, 1)]
    for (x, y, size, col, tip), c in zip(fins or (), cants): fin(b, B, x, y, size, col, c, tip)


def under(b, B, text='THIS SIDE\nDOWN', col='fff6e0', edge=None, fit=None):
    words(b, B, text, 0, .6, col, 'under', edge, fit or ((B.back - B.front) * .9, B.hinge * 1.75), .02, .95)


# ---------------------------------------------------------------- the buggy: sunset stripes, like the board on its roof
def buggy(b):
    B = Board(1.62, .66, -1.8, 1.86, 2.35, 1.75, TIP(1.9, .72), lambda v: (1 - .34 * v ** 2.2) * max(.05, (1 - v ** 9) ** .5), None, lambda u: .72 + .28 * min(1, abs(u) / .6) ** 1.1, thick=.38, cols={'tail': (-.42, -.14, .14, .42)}, bands=(.745, .811, .878, .945))
    base, rail = '149a98', 'fff1d8'
    def paint(part, side, x, y, e):
        if side == 'core': return 'f3dcae'
        if e > .945: return rail
        if side == 'bottom': return 'ff8f2e'
        v = max(0., (y - B.back) / B.tail)              # sunset stripes along the rail and round the nose. At the tail they make room for the words
        if v > .8 * abs(x) / (B.w * B.wide['tail'](v)): return base
        return next((c for q, c in ((.878, 'ffc93a'), (.811, 'ff8f2e'), (.745, 'e8452f')) if e > q), base)
    panels(b, B, paint, b.level)
    for x, c in ((0, 'fff1d8'), (.17, 'ffc93a'), (-.17, 'ffc93a')): decal(b, B, strip([(x, y) for y in np.linspace(-1.76, 1.8, 6)], .06 if not x else .03), c, .007)
    lanes(b, B, [(1.0, -1.66, 1.72, .245)], '0f6f74', '149a98')
    decal(b, B, disc(0, -2.5, .56, 32), rail, .009); decal(b, B, disc(0, -2.5, .48, 32), 'e8452f', .013); words(b, B, '05', -2.5, .55, 'fffaf0', 'front', fit=(.72, .46))
    words(b, B, 'NO\nBRAKES', 2.5, .5, 'ffc93a', edge='8a3a14', fit=(1.8, .98))
    furniture(b, B, [(1.0, -1.05, .5, .22), (1.0, 1.04, .57, .25)], fins=[(0, 2.55, .85, 'e8452f', 'ffc93a'), (1.0, 2.3, .7, 'e8452f', 'ffc93a'), (-1.0, 2.3, .7, 'e8452f', 'ffc93a')])
    under(b, B); return B


# ---------------------------------------------------------------- the motorcycle: a thin racing board on fire
def flame(x0, y0, length, wide, lean=0.):
    """One licking tongue, from its foot towards the tail."""
    L = [(x0, y0 - wide * 1.1), (x0 - wide * .72, y0 - wide * .8), (x0 - wide, y0), (x0 - wide * .9, y0 + length * .3), (x0 - wide * .35 + lean * .4, y0 + length * .62), (x0 + lean, y0 + length), (x0 + wide * .25 + lean * .5, y0 + length * .6), (x0 + wide * .8, y0 + length * .28), (x0 + wide, y0), (x0 + wide * .72, y0 - wide * .8)]
    P = [V((*p, 0)) for p in L]; out = []
    for i in range(len(P)):
        a, p, q, c = (P[(i + k) % len(P)] for k in (-1, 0, 1, 2))
        for t in (0, .33, .66): out.append(.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - c) * t * t + (3 * p - a - 3 * q + c) * t ** 3))
    return [(p.x, p.y) for p in out]


def motorcycle(b):
    nw = lambda v: max(.03, (1 - v ** 1.5) ** .82); tw = lambda v: max(.05, (1 - v ** 1.9) ** .72)
    B = Board(.86, .42, -1.55, 1.5, 1.95, 1.6, nw, tw, thick=.3, rise=.7, kick=.24)
    ink, hot = '1d2430', 'e8452f'
    def paint(part, side, x, y, e):
        if side == 'core': return 'f3dcae'
        if e > .93: return hot
        if side == 'top': return ink
        return 'ff7a2f'
    panels(b, B, paint, b.level)
    for x, y, l, w in ((0, -3.12, 1.75, .15), (-.25, -2.68, 1.7, .14), (.25, -2.68, 1.6, .14), (-.56, -2.0, 1.75, .14), (.56, -2.0, 1.95, .14)):
        for k, c, h in ((1.28, hot, .006), (.95, 'ff8f2e', .010), (.55, 'ffd84a', .014)):
            decal(b, B, flame(x, y + (1 - k) * .1, l * (.55 + .45 * k), w * k, .05 if x < 0 else -.05 if x > 0 else .04), c, h)
    lanes(b, B, [(0, -.35, 1.42, .3)], '333d4c', '1d2430')
    words(b, B, 'TOO\nHOT', 2.05, .4, 'ffd84a', edge='8a2a14', fit=(.92, .72))
    furniture(b, B, [(0, -.98, .41, .2), (0, .85, .49, .28)], seams=(.62,), fins=[(0, 2.1, .7, 'ffd84a', hot), (.42, 1.85, .5, 'ffd84a', hot), (-.42, 1.85, .5, 'ffd84a', hot)], brass='b9c4cc')
    under(b, B, col='1d2430'); return B


# ---------------------------------------------------------------- the monster truck: two boards, because one was not enough
def monster(b):
    e = lambda u: 1. if u < -.055 else .84
    B = Board(2.2, .84, -2.6, 2.62, 2.5, 1.9, lambda v: max(.04, (1 - v ** 2.4) ** .6), lambda v: (1 - .12 * v ** 2) * max(.05, (1 - v ** 12) ** .5), e, lambda u: .9 if u < -.055 else 1., thick=.5, rise=.95, kick=.3, split=-.13 / 2.2)
    L, R = 'd9402e', '3f7fae'
    def paint(part, side, x, y, q):
        if side == 'core': return 'e8c58c'
        if q > .955: return 'fff1d8'
        return (R if x > -.13 else L) if side == 'top' else ('fff1d8' if x > -.13 else 'ffc93a')
    panels(b, B, paint, b.level)
    decal(b, B, strip([(-.13 + .05 * (-1) ** i, y) for i, y in enumerate(np.linspace(-4.62, 4.2, 34))], .05), SEAM, .01)                          # where the two meet
    for x in (.42, .62): decal(b, B, strip([(x, y) for y in np.linspace(-3.9, 2.55, 14)], .055), 'fff1d8', .007)
    for x in (-.55, -.95): decal(b, B, strip([(x, y) for y in np.linspace(-4.0, 2.55, 14)], .11), 'ffc93a', .007)
    lanes(b, B, [(1.38, -2.45, 2.45, .46)], '2b3744', '46586a')
    tape, shine = 'c3ccd2', 'e4eaee'
    for y, a, l in ((-3.55, 7, 1.25), (-3.05, -5, 1.42), (-1.55, 4, .78), (0, -6, .8), (1.6, 5, .78)):                                             # duct tape, a lot of it
        d = V((cos(radians(a)), sin(radians(a)), 0)); m = V((-.13, y, 0)); decal(b, B, strip([tuple((m + d * k)[:2]) for k in np.linspace(-l, l, 9)], .17), tape, .015); decal(b, B, strip([tuple((m + d * k + V((0, .08, 0)))[:2]) for k in np.linspace(-l * .94, l * .94, 9)], .022), shine, .019)
    for s in (-1, 1): d = V((cos(radians(45 * s + 20)), sin(radians(45 * s + 20)), 0)); m = V((1.12, -3.4, 0)); decal(b, B, strip([tuple((m + d * k)[:2]) for k in np.linspace(-.42, .42, 7)], .13), 'f2c79a', .012 + .005 * (s > 0)); decal(b, B, strip([tuple((m + d * k)[:2]) for k in np.linspace(-.13, .13, 4)], .1), 'fff1d8', .016 + .005 * (s > 0))
    decal(b, B, [(-1.62, 2.86), (1.62, 2.86), (1.62, 4.12), (-1.62, 4.12)], 'ffc93a', .011); decal(b, B, [(-1.54, 2.94), (1.54, 2.94), (1.54, 4.04), (-1.54, 4.04)], SEAM, .015)
    words(b, B, 'MAX LOAD:\n1 SURFER', 3.49, .5, 'ffc93a', edge='8a5a10', fit=(2.75, .88))
    furniture(b, B, [(1.36, -1.42, .93, .4), (1.36, 1.42, .93, .4)], seams=(.3, .8), fins=[(0, 3.6, 1.2, 'ffc93a', SEAM), (1.35, 3.2, 1., L, 'fff1d8'), (-1.35, 3.2, 1., R, 'fff1d8')])
    under(b, B, 'OW.', '16263a', fit=(3.2, 1.3)); return B


# ---------------------------------------------------------------- the tow truck: he's a dog, so it's a bone
def tow(b):
    lobe = lambda u: .60 + .40 * sqrt(max(0., 1 - ((abs(u) - .55) / .47) ** 2)) if abs(u) > .1 else .60 + .40 * sqrt(max(0., 1 - (.45 / .47) ** 2)) * (abs(u) / .1) ** .5
    wide = lambda v: 1 + .24 * ease(v / .5)
    B = Board(1.86, .64, -2.3, 2.42, 2.05, 1.9, wide, wide, lobe, lobe, thick=.46, rise=.75, kick=.3, cols={k: [i / 12 for i in range(-11, 12)] + [-.55, .55] for k in ('nose', 'tail')})
    bone, shade_ = 'fff3dc', 'ecd2a4'
    def paint(part, side, x, y, q):
        if side == 'core': return 'e2bf8a'
        if q > .93: return shade_
        return bone if side == 'top' else '7fb6d2'
    panels(b, B, paint, b.level)
    def paw(x, y, r, a, c='ff8f2e'):
        M = rot('Z', a)
        for px, py, q, w in ((0, .1, .5, .42), (-.52, -.42, .2, .26), (-.19, -.68, .21, .28), (.19, -.68, .21, .28), (.52, -.42, .2, .26)): p = M @ V((px * r, py * r, 0)); decal(b, B, disc(x + p.x, y + p.y, q * r, 14, w * r), c, .012)
    for x, y, r, a in ((-1.15, -3.3, .52, 24), (1.15, -3.1, .52, -20), (0, -2.75, .42, 8), (-.28, -1.4, .3, 12), (.26, -.75, .3, -10), (-.24, -.05, .3, 14), (.26, .7, .3, -8), (-.24, 1.5, .3, 10)): paw(x, y, r, a)
    lanes(b, B, [(1.13, -2.15, 2.28, .46)], '5d99b8', '7fb6d2')
    decal(b, B, strip([(x, 2.62) for x in np.linspace(-1.72, 1.72, 11)], .13), 'd8322f', .011); [decal(b, B, disc(x, 2.62, .05, 10), 'ffc93a', .016) for x in np.linspace(-1.5, 1.5, 8)]     # his collar
    words(b, B, 'FETCH!', 3.2, .6, '2f6f94', edge='173a52', fit=(3.1, .66))
    furniture(b, B, [(1.1, -1.56, .62, .24), (1.14, 1.56, .7, .4)], fins=[(0, 2.9, .95, 'd8322f', 'ffc93a'), (1.3, 3.1, .85, 'd8322f', 'ffc93a'), (-1.3, 3.1, .85, 'd8322f', 'ffc93a')])
    under(b, B); return B


# ---------------------------------------------------------------- the ice cream truck: a giant ice pop on its stick
def ice(b):
    def bite(u):
        if u < .22: return 1.
        t = (u - .22) / .78; return 1 - .42 * ease(t * 4.5) + .1 * (1 - abs(sin(t * pi * 2.5)))
    stick = lambda v: max(.31, 1 - ease((v - .12) / .16) * .69) * (1. if v < .86 else sqrt(max(.02, 1 - ((v - .86) / .14) ** 2)))
    B = Board(1.92, .72, -2.3, 2.42, 2.1, 2.55, lambda v: max(.05, (1 - v ** 3.4) ** .48), stick, bite, thick=.5, rise=.7, kick=.34, cols={'nose': [.2 + i * .035 for i in range(23)]}, grid=('nose', 'tail'))
    pink, cream, mint, wood = 'f2467f', 'fff1d8', '7fdcc4', 'e2b377'; is_stick = lambda y: y > B.back + .27 * B.tail
    def paint(part, side, x, y, q):
        if side == 'core': return cream
        if is_stick(y): return wood if q < .9 else 'c99355'
        c = pink if y < -.7 else cream if y < 1.05 else mint
        if part == 'nose' and x > .4 and (B.front - y) / B.nose > .5: return cream                                          # inside the bite
        return c if side == 'top' else mix(c, 'ffffff', .12)
    panels(b, B, paint, b.level)
    def drips(y, col, seed):
        r = brush.Random(seed); P = [(-1.72, y - .3), (1.72, y - .3)]; x = 1.72
        while x > -1.72:
            w = min(x + 1.72, r.uniform(.26, .42)); l = r.uniform(.1, .5)
            P += [(x - w * k, y + l * sin(pi * k) ** .6) for k in (.02, .12, .28, .5, .72, .88, .98)]; x -= w
        decal(b, B, P, col, .014)
    drips(-.72, pink, 4); drips(1.03, cream, 9)
    for x, y in ((-1.2, -3.0), (-.62, -3.6), (-.3, -2.72), (.35, -2.55), (.95, -2.6), (-1.35, -2.4), (.0, -2.05), (-.45, -1.5), (.42, -1.35)):       # sprinkles
        i = int(abs(x * 31 + y * 17)); a = radians(37 * i); b.bone = B.panel(x, y); b.d = 1; b.tube([V((x + cos(a) * k, y + sin(a) * k, B.top(x + cos(a) * k, y + sin(a) * k) + .02)) for k in (-.11, .11)], .042, 6, ('fff6e0', '7fdcc4', 'ffc93a', '6b3a24')[i % 4]); b.d = 0
    lanes(b, B, [(1.2, -2.15, 2.28, .42)], '6b3a24', '8a5236')
    words(b, B, 'TRY\nAGAIN', 4.02, .4, '8a4f22', edge='6b3a14', fit=(.98, .86))
    furniture(b, B, [(1.15, -1.55, .5, .24), (1.23, 1.5, .66, .35)], fins=[(0, 3.3, .95, 'e8452f', '7a1f1a'), (1.2, 2.5, .8, pink, cream), (-1.2, 2.5, .8, pink, cream)])
    under(b, B, col='6b3a24'); return B


# ---------------------------------------------------------------- the shopping cart: found next to it in the store
def cart(b):
    B = Board(1.56, .7, -2.02, 2.05, 2.5, 1.4, lambda v: max(.03, (1 - v ** 1.75) ** .62), lambda v: (1 - .1 * v) * max(.05, (1 - v ** 10) ** .5), thick=.24, rise=.62, kick=.1)
    cloth, line = '8fd0e6', 'fff6e0'
    def paint(part, side, x, y, q):
        if side == 'core': return 'c3ccd2'
        if q > .945: return 'f2467f'
        return cloth if side == 'top' else 'c3ccd2'
    panels(b, B, paint, b.level); W = lambda y: B.w * (B.wide['nose'](min(1, (B.front - y) / B.nose)) if y < B.front else B.wide['tail'](max(0, (y - B.back) / B.tail)) if y > B.back else 1)
    for i in range(-16, 13):                            # a checked cover, clipped to the board by hand
        y = i * .28; w = W(y) * .88
        if w > .2 and -4.35 < y < 3.2: decal(b, B, strip([(x, y) for x in np.linspace(-w, w, 7 if B.front < y < B.back else 17)], .028), line, .011)
    for x in np.arange(-1.12, 1.2, .28):
        ys = [y for y in np.linspace(-4.4, 3.25, 64) if W(y) * .88 > abs(x)]
        if ys: decal(b, B, strip([(x, y) for y in np.linspace(min(ys), max(ys), 12)], .028), line, .0125)
    iron = [(0, -3.6)] + [(s_ * .44 * sin(pi / 2 * t) ** .8, -3.6 + 1.12 * t) for s_, T in ((1, np.linspace(.08, 1, 9)),) for t in T]; iron = iron + [(-x, y) for x, y in iron[:0:-1]]
    decal(b, B, [(x * 1.16, -3.04 + (y + 3.04) * 1.1) for x, y in iron], 'b98a56', .016); decal(b, B, iron, '5e3a22', .020)                      # somebody forgot the iron
    for x, y in ((0, -3.28), (-.17, -2.98), (.17, -2.98), (-.24, -2.68), (.24, -2.68), (0, -2.8)): decal(b, B, disc(x, y, .05, 10), 'b98a56', .024)
    lanes(b, B, [(.98, -1.9, 1.92, .27)], '4aa3c4', '8fd0e6')
    decal(b, B, [(-1.2, 2.2), (1.2, 2.2), (1.2, 3.12), (-1.2, 3.12)], 'ffc93a', .018); words(b, B, 'NOT A\nSURFBOARD', 2.66, .4, 'd8322f', edge='7a1a18', fit=(2.12, .74))
    furniture(b, B, [(.98, -1.38, .46, .19), (.98, 1.38, .46, .19)], brass='b9c4cc')
    b.bone = 'middle'; z = B.bottom(0, 0)                                                                                    # its folded legs
    for s in (-1, 1):
        b.tube([(s * .5, -1.6, z - .02), (s * .5, -1.5, z - .1), (s * .28, 0, z - .16), (s * .05, 1.5, z - .1), (s * .05, 1.6, z - .02)], .045, 8, 'e4eaee'); b.tube([(-.02 * s, -1.5, z - .09), (s * .52, -1.5, z - .09)], .05, 8, 'f2467f')
    b.bone = 'fins'
    for x in (-.8, .8): y = 2.55; zz = B.bottom(x, y); b.tube([(x, y - .3, zz + .02), (x, y, zz - .5)], .06, 8, 'e4eaee'); b.tube([(x, y + .3, zz + .02), (x, y, zz - .5)], .06, 8, 'e4eaee'); b.ball((x, y, zz - .52), (.13, .13, .1), 'f2467f', 10, 6)
    words(b, B, 'SIZE: XL', -2.75, .3, '16263a', 'under', fit=(1.3, .3)); return B


# car: function, file with the car, the height its belly pack starts from
CARS = {
    'Buggy': dict(make=buggy, belly=.3), 'Motorcycle': dict(make=motorcycle, belly=.28), 'Monster Truck': dict(make=monster, belly=.66),
    'Tow Truck': dict(make=tow, belly=.42), 'Ice Cream Truck': dict(make=ice, belly=.38), 'Shopping Cart': dict(make=cart, belly=.5)}
