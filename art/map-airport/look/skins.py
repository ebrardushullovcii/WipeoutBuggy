"""Everything that is painted onto the ground: runway, taxiways, belts, planes, suitcases, terminal glass, tower stands.

All of it is a skin a few centimetres over the ground, cut along the ground's own triangles. It has no collision, and it is made
new from work/map.json, so it follows whenever the layout moves."""
from tools import *
import design


def runway(L, plan):
    W = plan['runway']; y0 = W['y']; half = W['half']; end = 262.; c = Coat(L, .05); go = lambda u, v: (u, y0 + v); white = 'f6f1ea'; r = np.random.default_rng(3)
    clear = [(x, W['long'] / 2) for x in W['humps']]; roads = [Way(q) for q in plan['roads']]
    on_road = lambda x, y: min(float(np.min(np.hypot(w.q[:, 0] - x, w.q[:, 1] - y))) for w in roads) < 9.5
    for e in (-1, 1):                                                                       # edges
        for k in range(int(-end // 6), int(end // 6)):
            x = k * 6.; col = white if k % 2 else 'ff8638'
            if not on_road(x + 3, y0 + e * 20): c.lay([(x, e * 20.4 - .35), (x + 5.6, e * 20.4 - .35), (x + 5.6, e * 20.4 + .35), (x, e * 20.4 + .35)], col, go)
    for k in range(-20, 21):                                                                # the middle line
        x = k * 12.
        if abs(x) < 222 and all(abs(x - label) > 9 for label in (-198, -160, 68, 202)) and not on_road(x, y0) and all(abs(x - h) > w + 6 for h, w in clear): c.lay([(x - 3.4, -.45), (x + 3.4, -.45), (x + 3.4, .45), (x - 3.4, .45)], white, go)
    # Stop the threshold bars before the outermost tip of a jump chevron.
    # On the other end, leave the whole parking arrow clear of the bars.
    for e in (-1, 1):
        start = max(243., max(e * h for h, _ in clear) + 10.)
        for k in range(10):
            v = -17.1 + k * 3.8
            if 237 < e * plan['engine'][0] < 262 and abs(y0 + v - plan['engine'][1]) < 9.: continue   # the engine test's pad lies here, and two paints in one place flicker
            c.lay([(e * 256, v - 1.1), (e * start, v - 1.1), (e * start, v + 1.1), (e * 256, v + 1.1)], white, go)
    face = lambda x, e: (lambda u, v: (x - e * v, y0 + e * u))                              # letters read by whoever drives with e
    c.text('1', 7, 11, white, face(-198, 1), 0, 0); c.text('ALSO 1', 26, 9, white, face(202, -1), 0, 0)
    c.text('MIND THE BUMPS', 34, 8, 'ffcb35', face(-160, 1), 0, 0); c.text('SORRY ABOUT THE BUMPS', 36, 8, 'ffcb35', face(68, -1), 0, 0)
    for x, w in clear:                                                                      # humps in yellow and dark arrows
        for e in (-1, 1):
            for k in range(-5, 5):
                v = k * 4.; tip = lambda t: abs(((v + t) % 8.) - 4.) * .8
                for t in (0, 2): a, b = v + t, v + t + 2; q = [(x - e * 9.6 + e * tip(t), a), (x - e * 9.6 + e * tip(t + 2), b), (x - e * 5.2 + e * tip(t + 2), b), (x - e * 5.2 + e * tip(t), a)]; c.lay(q, 'ffcb35', go)
        c.lay([(x - .5, -20), (x + .5, -20), (x + .5, 20), (x - .5, 20)], 'ff8638', go, .01)
    for _ in range(46):                                                                     # rubber from landings that went on a bit
        x = r.uniform(-236, 236); v = r.normal(0, 7); l = r.uniform(8, 26); w = r.uniform(.25, .5); bend = r.normal(0, .5)
        if abs(v) > 17: continue
        for s_ in (-1.1, 1.1):
            for j in range(4): a, b = x + l * j / 4, x + l * (j + 1) / 4; f = lambda t: v + s_ + bend * ((t - x) / l) ** 2; c.lay([(a, f(a) - w / 2), (b, f(b) - w / 2), (b, f(b) + w / 2), (a, f(a) + w / 2)], '34323f', go, -.02)
    return c


def taxiways(L, plan):
    """The roads: a yellow line in the middle and double lines at the edges, with a gap where a belt lies."""
    c = Coat(L, .05); W = plan['runway']
    for i, q in enumerate(plan['roads']):
        w = Way(q); gone = [(a - 1.5, b + 1.5) for _, r, a, b, *_ in design.belts if r == i]; s = 4.
        while s < w.length - 6:
            free = not any(a < s + 1.5 < b or a < s < b for a, b in gone); x, y = w(s, 0); run = abs(y - W['y']) < W['half'] + 1
            if free and hypot(x, y) > 19:
                if not run:
                    for e in (-1, 1): w.strip(c, s, s + 3.05, e * 8.3 - .17, e * 8.3 + .17, 'ffcb35'); w.strip(c, s, s + 3.05, e * 7.7 - .1, e * 7.7 + .1, 'ffcb35')
                if int(s // 3) % 3: w.strip(c, s, s + 3.05, -.22, .22, 'ffcb35')
            s += 3.
    # the plaza round the tank: a compass that only knows one direction
    go = frame(0, 0, 0); c.ring(21.6, 22.4, ['ff8638', 'fff2da'], go, n=48); c.ring(18.6, 18.95, 'ffcb35', go, n=48)
    for k in range(8):
        a = pi / 8 + k * pi / 4; P = frame(0, 0, degrees(a)); c.lay([(15.8, -1.1), (18.2, 0), (15.8, 1.1)], 'ff8638' if k % 2 else '1f7d86', P)
    return c


def belts(L, plan):
    """Rubber slats between steel kerbs. The arrows that run along are the game's own."""
    out = []
    for i, b in enumerate(plan['belts']):
        w = Way(b['line']); c = Coat(L, .06); n = int(round(w.length / 2.)); k = w.length / n; H = plan['wide'] / 2
        for j in range(n):
            a = j * k; t = .5 + .5 * sin(j * 2.4 + i); col = mix('3a3e4e', '4b5064', t); w.strip(c, a + .07, a + k - .07, -5.75, 5.75, col, 0., k)
            for e in (-1, 1):
                lo, hi = sorted((e * 5.75, e * 6.25)); w.strip(c, a, a + k, lo, hi, '9fb3bd', .02, k); lo, hi = sorted((e * 6.25, e * H)); w.strip(c, a, a + k, lo, hi, 'ff8638' if j % 2 else 'fff2da', .02, k)
        w.strip(c, 0, w.length, -5.75, 5.75, '272b37', -.02, k)
        for a, d in ((0, 1), (w.length, -1)):                                                # comb plates at both ends
            for m in range(14): v = -7 + m; lo, hi = sorted((a - d * .2, a + d * 1.3)); w.strip(c, lo, hi, v, v + 1, 'ffcb35' if m % 2 else '2a2f3c', .035, 2)
        out.append((b['name'], c))
    return out


def button_rings(L, plan):
    c = Coat(L, .05); R = plan['press']
    for b in plan['belts']: x, y, _ = b['button']; go = frame(x, y, 0); c.ring(R + .35, R + 1.75, ['ffcb35', '2a2f3c'], go, n=24); c.ring(R + 1.75, R + 2.05, 'fff2da', go, n=24)
    return c


# ---- The terminal
def terminal(L, q, sign, seed):
    x, y, deg, l, w, h, top = q; go = frame(x, y, deg); c = Coat(L, .06); g = Coat(L, .09); r = np.random.default_rng(seed); a, b = l / 2, w / 2; FOOT = 13.4
    side = {'E': lambda t, o: (t, -b - o), 'W': lambda t, o: (-t, b + o), 'N': lambda t, o: (a + o, t), 'S': lambda t, o: (-a - o, -t)}      # seen from outside, t runs to the right
    long_ = {'E': a, 'W': a, 'N': b, 'S': b}; rows = [(.9, 4.7), (5.1, 8.9), (9.3, 12.9)]
    for k, P in side.items():
        half = long_[k]; F = lambda t, o, P=P: go(*P(t, o)); n = int(round(2 * half / 4.)); step = 2 * half / n
        for i in range(n): t = -half + i * step; c.lay([(t, 0), (t + step, 0), (t + step, FOOT), (t, FOOT)][::-1], 'fff2da', F)
        c.lay([(-half, FOOT - .1), (half, FOOT - .1), (half, FOOT + 1.), (-half, FOOT + 1.)][::-1], '3fb39c', F)
        for i in range(n):
            t = -half + i * step; mid = t + step / 2
            for j, (o0, o1) in enumerate(rows):
                if k == 'S' and j < 2: continue
                if j == 2 and i % 5 == 2 and k != 'S':                                       # doors, with a striped awning over them
                    for e in range(4): v = t + .25 + e * (step - .5) / 4; g.lay([(v, o0), (v + (step - .5) / 4, o0), (v + (step - .5) / 4, o0 + 1.), (v, o0 + 1.)], 'ff8638' if e % 2 else 'fff2da', F, .03)
                    g.lay([(t + .5, o0 + 1.), (mid - .08, o0 + 1.), (mid - .08, o1), (t + .5, o1)], '1f5f74', F); g.lay([(mid + .08, o0 + 1.), (t + step - .5, o0 + 1.), (t + step - .5, o1), (mid + .08, o1)], '1f5f74', F); continue
                warm = r.random() < .13; col = 'ffd98a' if warm else GLASS[int(r.integers(0, 4))]; s0, s1 = t + .2, t + step - .2; g.lay([(s0, o0), (s1, o0), (s1, o1), (s0, o1)], col, F)
                if not warm: d = .9 + .5 * r.random(); e = s0 + .35; g.lay([(e + 1.5, o0), (e + 1.5 + d, o0), (e + d, o1), (e, o1)], mix(col, 'ffe3e6', .55), F, .01)
                elif j < 2 and r.random() < .7: g.lay([(mid - .45, o0 + 1.5), (mid + .45, o0 + 1.5), (mid + .55, o1), (mid - .55, o1)], '5a4a63', F, .01); g.shape([(p + mid, o0 + 1.05 + v) for p, v in disc(.48, 10)], '5a4a63', F, .01)      # somebody has been waiting here for a while
    for kx, ky, a0 in ((a, b, 0), (-a, b, 90), (-a, -b, 180), (a, -b, 270)):                 # round corners
        F = frame(*go(kx, ky), deg + a0)
        for i in range(6):
            t0, t1 = radians(i * 15), radians(i * 15 + 15); p = lambda o, t: (o * cos(t), o * sin(t)); c.lay([(0, 0), p(FOOT, t0), p(FOOT, t1)], 'fff2da', F); c.lay([p(FOOT - .1, t0), p(FOOT + 1., t0), p(FOOT + 1., t1), p(FOOT - .1, t1)], '3fb39c', F)
            for j, (o0, o1) in enumerate(rows):
                s = .16 / ((o0 + o1) / 2)
                if j or i % 2 == 0: t2 = t1 if j else t1 + radians(15); g.lay([p(o0, t0 + s), p(o1, t0 + s), p(o1, t2 - s), p(o0, t2 - s)], GLASS[int(r.integers(0, 4))], F)
    P = lambda u, v: go(*side['S'](u, 5. - v)); c.lay([(-b, -4.1), (b, -4.1), (b, 4.2), (-b, 4.2)], 'ff8638', P, .02); c.lay([(-b, -4.1), (b, -4.1), (b, -3.6), (-b, -3.6)], 'ffcb35', P, .03); g.text(sign, w - 2.4, 5.2, 'fff2da', P, 0, .15, .05, True)
    n = int(round((l + w) / 3)); m = 0                                                       # the kerb you jump off, in orange and cream
    for k, P in side.items():
        half = long_[k]; F = lambda t, o, P=P: go(*P(t, o)); n = 2 * int(round(half / 2.)); s = 2 * half / n
        for i in range(n): t = -half + i * s; cut0 = 1.4 if i == 0 else 0; cut1 = 1.4 if i == n - 1 else 0; c.lay([(t, .1), (t + s, .1), (t + s - cut1, -1.4), (t + cut0, -1.4)], 'ff8638' if i % 2 else 'fff2da', F, .01)
    for i, u in enumerate((-30, -13, 13, 30)):                                               # skylights in the grass
        e = [(u + p, v) for p, v in oblong(8.4, 5.4, 1.4)]; g.shape(e, 'fff2da', go)
        for p in (-1.9, 1.9):
            col = GLASS[(i + int(p > 0)) % 4]; g.shape([(u + p + s, v) for s, v in oblong(3.4, 4.4, .9)], col, go, .01); g.lay([(u + p - 1., -1.9), (u + p - .3, -1.9), (u + p + 1., 1.9), (u + p + .3, 1.9)], mix(col, 'ffe3e6', .5), go, .02)
    return c, g


# ---- Giant suitcases
def suitcase(L, q, i):
    x, y, deg, l, w, h, top = q; go = frame(x, y, deg); c = Coat(L, .06); base = LEATHER[i]; dark, pale = mix(base, NIGHT, .45), mix(base, CREAM, .28); e = h / design.SLOPE + 2.2
    edge = lambda d, n=6: [(u, v) for u, v in oblong(l + 2 * d, w + 2 * d, max(d, .4) if d > 0 else 1.2, n)]
    c.shape(edge(e - .4), base, go, 0.); c.shape(edge(e * .52 + .35), dark, go, .02, [edge(e * .52 - .35)]); c.shape(edge(.25), pale, go, .02, [edge(-.55)]); c.shape(edge(-2.6), mix(base, CREAM, .1), go, .02, [edge(-2.9)])
    for u in (-l * .27, l * .27):                                                            # straps with a buckle
        for v0, v1 in ((-w / 2 - e + .6, w / 2 + e - .6),): c.lay([(u - 1.15, v0), (u + 1.15, v0), (u + 1.15, v1), (u - 1.15, v1)], '6b4632', go, .04); [c.lay([(u + k - .09, v0), (u + k + .09, v0), (u + k + .09, v1), (u + k - .09, v1)], 'e9c79a', go, .05) for k in (-.85, .85)]
        for v in (-w / 2 - 2.2, w / 2 + 2.2): c.shape(oblong(3.6, 2.9, .6, 3, u, v), 'ffcb35', go, .06, [oblong(2.2, 1.5, .3, 3, u, v)[::-1]]); c.lay([(u - .16, v - 1.2), (u + .16, v - 1.2), (u + .16, v + 1.2), (u - .16, v + 1.2)], 'ffe9a8', go, .07)
    for su in (-1, 1):                                                                       # corner caps with rivets
        for sv in (-1, 1):
            F = lambda a, b, su=su, sv=sv: go(su * (l / 2 + a), sv * (w / 2 + b)); d = e - .4; P = [(-2.6, d), (-2.6, -1.6), (-1.6, -2.6), (d, -2.6)] + [(d * cos(t), d * sin(t)) for t in np.linspace(0, pi / 2, 7)]; c.shape(P, '8d5a3b', F, .03)
            for a, b in ((-1.5, 2.6), (2.6, -1.5), (d * .62, d * .62)): c.shape(disc(.42, 8, a, b), 'ffcb35', F, .05)
    F = lambda u, v: go(u, -w / 2 - e + .3 + v)                                               # the handle lies in the grass
    c.shape([(-4.6, 0), (-4.6, -3.2), (-3.2, -4.6), (3.2, -4.6), (4.6, -3.2), (4.6, 0), (3., 0), (3., -2.6), (2.4, -3.), (-2.4, -3.), (-3., -2.6), (-3., 0)], '4a3428', F, .02)
    # stickers from everywhere this suitcase has been without its owner
    stick = [[('COAST', '1f7d86', 'fff2da', 0, 0, 8.2, -8), ('FRAGILE', 'fff2da', 'e0503f', -9.6, 0, 6.6, 90), ('IT WAS LIKE THIS', 'ffcb35', '22364a', 9.9, 0, 9.4, 90)], [('REDWATER', 'ff8638', 'fff2da', 0, 1, 8.6, 7), ('NOT MINE', 'fff2da', '1f7d86', 10, 0, 8, 90), ('HEAVY', 'f9605f', 'fff2da', -10, 0, 7, 90)],
             [('THE DAM', '3f6fae', 'fff2da', 0, 0, 8.4, -5), ('THIS SIDE DOWN', 'fff2da', 'e0503f', -10, 0, 9.6, 90), ('SOCKS', '3fb39c', 'fff2da', 10, 0, 6.6, 90)], [('SKI VALLEY', 'fff2da', '3f6fae', 0, 0, 8.8, 6), ('FRAGILE', 'ffcb35', 'e0503f', 10, 0, 7, 90), ('STILL LOST', 'f9605f', 'fff2da', -10, 0, 8.4, 90)], [('MOON', '22364a', 'ffcb35', 0, 0, 8, -9), ('DO NOT OPEN', 'ffcb35', 'e0503f', -10, 0, 9, 90), ('OPENED', 'fff2da', '1f7d86', 10, 0, 7, 90)]][i]
    for text, back, ink, u, v, s, t in stick:
        F = (lambda f: lambda a, b: go(*f(a, b)))(frame(u, v, t)); H = s * .4; c.shape(oblong(s, H, .5, 3), 'fffaf0', F, .055); c.shape(oblong(s - .35, H - .35, .4, 3), back, F, .065); c.text(text, s - 1.3, H - 1.2, ink, F, 0, 0, .08)
    # big ones on the slopes, for whoever comes across the grass
    g = e / 2 + .3; out = [lambda a, b: go(-a, w / 2 + g - b), lambda a, b: go(l / 2 + g - b, a), lambda a, b: go(-l / 2 - g + b, -a)]
    side = [('FRAGILE, PROBABLY', 'PARIS? NO', 'TO: SOMEWHERE'), ('LOST SINCE MAY', 'HEAVY', 'SOCKS ONLY'), ('PLEASE JUMP HERE', 'STILL LOST', 'NOT A RAMP'), ('CONTAINS A SNOWMAN', 'THIS WAY UP', 'WAS COLD'), ('FINDERS KEEPERS', 'OOPS', 'WRONG AIRPORT')][i]
    for text, F, s in zip(side, out, (min(l * .46, 15.), min(w * .7, 12.), min(w * .7, 12.))): H = e * .5; c.shape(oblong(s, H, .6, 3), 'fffaf0', F, .07); c.shape(oblong(s - .5, H - .5, .5, 3), ('ffcb35', '3fb39c', 'ff8638')[(i + len(text)) % 3], F, .08); c.text(text, s - 1.6, H - 1.5, NIGHT, F, 0, 0, .095)
    return c


# ---- Planes, sunk in up to the windows
LIVERY = [('LOST AIR', '3fb39c', 'ff8638', 'f4fbf4'), ('MAYBE AIR', 'ff8638', '1f7d86', 'fff6e4'), ('SOGGY AIR', '3f86c4', 'ffcb35', 'f2f8fc'), ('NAP AIR', 'c9568c', 'ffcb35', 'fff1f4'), ('LATE AIR', 'e0503f', 'ffcb35', 'f6efe2')]


def plane_skin(L, go, l, span, h, livery, words_=True, old=False):
    """Paint for a plane in its own metres: nose along u. Works on the parked ones and on Flight 9."""
    name, col, second, base = livery; c = Coat(L, .06); k = h / 4.6; low = .22; R = (h - low) / .45; mid = l / 2 - h / .45 + 2                 # the body is a ridge: R is how far out it meets the grass
    ht = lambda u, v: design.plane(np.array(u, float), np.array(v, float), l, span, h); lead = lambda v: .06 * l - .34 * abs(v); half = lambda v: .09 * l + (.72 * h * (1.04 - abs(v) / (span / 2)) - low) / .4
    tip = span / 2 * (1.04 - low / (.72 * h)); steps = np.linspace(0, tip, 9)
    for e in (-1, 1):                                                                       # wings first, the body lies over them
        F = lambda u, v, e=e: go(u, e * v); wing = lambda f0, f1, v0, v1, cc, up: [c.lay([(lead(a) + f0 * half(a), a), (lead(a) + f1 * half(a), a), (lead(b) + f1 * half(b), b), (lead(b) + f0 * half(b), b)], cc, F, up) for a, b in zip(*(lambda s: (s, s[1:]))(np.linspace(v0, v1, max(2, int((v1 - v0) / 3) + 1))))]
        grey = mix(base, 'b9c4cc', .55); wing(-1, 1, 0, tip, grey, 0.); wing(.62, 1, 3 * k, tip, second, .012); wing(-1, -.62, 7 * k, tip * .8, mix(grey, STEEL, .5), .012); wing(-1, 1, tip * .84, tip, col, .02)
        for f in (7 * k, tip * .44, tip * .8): wing(-1, -.6, f - .12, f + .12, '5d6f7c', .02)
        n0 = tip * .5; c.shape([(lead(n0) + half(n0) * .2 + p, n0 + v) for p, v in oblong(6.4 * k, 3. * k, 1.5 * k, 5)], col, F, .025); c.shape([(lead(n0) + half(n0) * .2 + 2.4 * k + p, n0 + v) for p, v in oblong(1.3 * k, 2.7 * k, .6 * k, 4)], '3a4756', F, .035)      # an engine
        if words_: G = lambda a, b, e=e: go(lead(tip * .36) - half(tip * .36) * .25 - e * b, e * tip * .36 + a) ; c.text('NO STEP', 6 * k, 1.5 * k, 'e0503f', lambda a, b, e=e: go(lead(tip * .68) + .1 * half(tip * .68) - e * b, e * tip * .68 + e * a * 1.), 0, 0, .03)
    hull = lambda r: [(mid + r * cos(t), r * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 13)] + [(-mid + r * cos(t), r * sin(t)) for t in np.linspace(pi / 2, 3 * pi / 2, 13)]
    c.shape(hull(R), base, go, .03); c.shape(hull(R * .30), col, go, .04); c.shape(hull(R * .24), mix(col, base, .3), go, .05)
    for e in (-1, 1):
        F = lambda u, v, e=e: go(u, e * v); line = [(-mid - R * .5, R * .52), (mid + R * .3, R * .52), (mid + R * .3, R * .60), (-mid - R * .5, R * .60)]; c.lay(line, second, F, .04); c.lay([(p, v + R * .09) for p, v in line], col, F, .04)
        n = int((2 * mid - 3 * k) / (2.3 * k))                                              # windows, some with the blind down
        for i in range(n):
            u = -mid + 1.4 * k + i * 2.3 * k
            if i in (1, n - 2): c.shape(oblong(1.9 * k, R * .5, .5 * k, 3, u, R * .8), mix(base, STEEL, .5), F, .05, [oblong(1.55 * k, R * .5 - .4 * k, .4 * k, 3, u, R * .8)[::-1]]); continue
            c.shape(oblong(1.35 * k, 1.65 * k, .5 * k, 3, u, R * .83), '9fb3bd', F, .05); c.shape(oblong(1.05 * k, 1.35 * k, .4 * k, 3, u, R * .83), 'ffe0a0' if i % 5 == 3 else '2c6f8e', F, .06)
            if (i * 7) % 4 == 1: c.lay([(u - .5 * k, R * .83 - .66 * k), (u + .5 * k, R * .83 - .66 * k), (u + .5 * k, R * .83 + .1 * k), (u - .5 * k, R * .83 + .1 * k)], 'fff2da', F, .07)
        if words_: c.text(name, 2 * mid * .62, R * .2, col, lambda a, b, e=e: go(-e * a * -1. if e < 0 else -a, e * (R * .40 - b)), 0, 0, .055)
        a = radians(38); d = R * .60; ex, ey = mid + d * cos(a), d * sin(a)                 # the cockpit: two sleepy eyes
        G = (lambda f: lambda p, q, e=e: go(f(p, q)[0], e * f(p, q)[1]))(frame(ex, ey, 38)); s = R * .30
        c.shape(oblong(s * 1.25, s * 1.7, s * .55, 6), NIGHT, G, .05); c.shape(oblong(s * 1.05, s * 1.5, s * .48, 6), 'f7fbfd', G, .06); c.shape(disc(s * .36, 14, s * .16, -s * .1), NIGHT, G, .07); c.shape(disc(s * .12, 8, s * .26, -s * .2), 'ffffff', G, .08); c.shape([(-s * .52, -s * .5), (-s * .52, s * .5), (-s * .3, s * .74), (-s * .08, s * .74), (-s * .08, -s * .74), (-s * .3, -s * .74)][::-1], second, G, .08)
    G = lambda p, q: go(mid + R * .90 * cos(p), R * .90 * sin(p) * 1.)                       # a small smile at the nose
    for i in range(8): a, b = radians(-28 + 7 * i), radians(-21 + 7 * i); r = lambda t: R * (.86 + .05 * cos(t * 3.2)); w = R * .022; c.lay([(mid + (r(a) - w) * cos(a), (r(a) - w) * sin(a)), (mid + (r(a) + w) * cos(a), (r(a) + w) * sin(a)), (mid + (r(b) + w) * cos(b), (r(b) + w) * sin(b)), (mid + (r(b) - w) * cos(b), (r(b) - w) * sin(b))], NIGHT, go, .05)
    if old:
        r = np.random.default_rng(9)
        for _ in range(16): u, v = r.uniform(-mid, mid), r.uniform(-R * .9, R * .9); s = r.uniform(.6, 1.7); c.shape([(u + s * (1 + .3 * sin(3 * t + u)) * cos(t), v + s * (.7 + .2 * sin(4 * t)) * sin(t)) for t in np.linspace(0, tau, 11)[:-1]], '8fbf6a' if r.random() < .6 else 'c9a27e', go, .055)      # moss from nine years in the queue
        for u, v, t, a, b in ((-8, 0, 'MISSED IT', 'ffcb35', NIGHT), (7, 0, 'SO CLOSE', 'fff2da', 'e0503f')):
            F = lambda p, q, u=u, v=v: go(u - q, v + p); c.shape(oblong(8, 3, .5, 3), a, F, .06); c.text(t, 6.8, 1.7, b, F, 0, 0, .075)
    return c


# ---- The rest
def stairs(L, plan):
    x, y, deg, h, top = plan['stairs']; go = frame(x, y, deg); c = Coat(L, .06); l = 32
    for i in range(16):
        u = -l + i * 2.; c.lay([(u, -11), (u + 2, -11), (u + 2, 11), (u, 11)], mix('f7ead2', 'e3d3c4', .5 * (i % 2)), go); c.lay([(u + 1.55, -11), (u + 2, -11), (u + 2, 11), (u + 1.55, 11)], 'ffcb35' if i % 2 else '3fb39c', go, .01)
    c.lay([(-l, -3.4), (0, -3.4), (0, 3.4), (-l, 3.4)], 'e0503f', go, .02)
    for e in (-1, 1): c.lay([(-l, e * 3.4 - .18), (0, e * 3.4 - .18), (0, e * 3.4 + .18), (-l, e * 3.4 + .18)], 'ffcb35', go, .03)
    for e in (-1, 1):
        for i in range(16): u = -l + 2 * i; lo, hi = sorted((e * 11, e * 12.3)); c.lay([(u, lo), (u + 2, lo), (u + 2, hi), (u, hi)], 'ff8638' if i % 2 else 'fff2da', go, .02)
    for u in (-27, -20.5, -14): c.shape([(u, -2.4), (u + 3.2, 0), (u, 2.4), (u - 1.4, 2.4), (u + 1.8, 0), (u - 1.4, -2.4)], 'fff2da', go, .035)
    P = lambda a, b: go(b - 5.4, -a); c.text('MIND THE GAP', 20, 3.6, 'fff2da', P, 0, 0, .05); c.lay([(-.9, -11), (.35, -11), (.35, 11), (-.9, 11)], 'ff8638', go, .04)
    P = lambda a, b: go(5.6 - b, a); c.lay([(.4, -11), (13, -11), (13, 11), (.4, 11)], '3fb39c', go); c.text('PLANE LEFT IN 2017', 19, 3.4, 'fff2da', P, 0, 0, .03)
    return c


def odd_spots(L, plan):
    """Engine test pad, landing target, halls, gates, tower foot."""
    c = Coat(L, .05); x, y, z = plan['engine']; tx, ty, tz = plan['catch']; t = degrees(atan2(ty - y, tx - x)); go = frame(x, y, t)
    c.ring(4.3, 5.4, ['ffcb35', '2a2f3c'], go, n=24); c.ring(0, 4.3, '86819a', go, n=24); c.shape([(-2.6, -1.1), (.5, -1.1), (.5, -2.3), (3., 0), (.5, 2.3), (.5, 1.1), (-2.6, 1.1)], 'ff8638', go, .035)
    for i in range(3): u = 8 + 3.4 * i; c.shape([(u, -3.4), (u + 2.6, 0), (u, 3.4), (u - 1.4, 3.4), (u + 1.2, 0), (u - 1.4, -3.4)], 'ffcb35', go)
    P = lambda a, b: go(-7.6 - b, a); c.text('PARK HERE', 11, 2.4, 'fff2da', P)   # read by whoever arrives, looking at the engine
    go = frame(tx, ty, t); [c.ring(r0, r1, col, go, n=32) for r0, r1, col in ((8.4, 10, 'f9605f'), (5.2, 6.8, 'fff2da'), (2., 3.6, 'f9605f'), (0, 2., 'fff2da'), (3.6, 5.2, 'fff2da'), (6.8, 8.4, 'fff2da'))]; P = lambda a, b: go(17 + b, -a); c.text('BRAKE NOW', 20, 4, 'f9605f', P); P = lambda a, b: go(52 + b, -a); c.text('OR NOW', 16, 4, 'f9605f', P)
    for i, (hx, hy, ht_, hz) in enumerate(plan['halls']):
        go = frame(hx, hy, ht_)
        for e in (-1, 1): [c.lay([(-13 + 2 * k, e * 9.6 - .4), (-11 + 2 * k, e * 9.6 - .4), (-11 + 2 * k, e * 9.6 + .4), (-13 + 2 * k, e * 9.6 + .4)], 'ffcb35' if k % 2 else '2a2f3c', go) for k in range(13)]
        P = lambda a, b: go(-8 + b, -a); c.text('ABCD'[i], 9, 7.5, 'ffcb35', P)
    x, y, t, z = plan['race_out']; go = frame(x, y, t)
    for i in range(3): u = -26 + 7 * i; c.shape([(u, -4), (u + 3, 0), (u, 4), (u - 1.6, 4), (u + 1.4, 0), (u - 1.6, -4)], 'ffcb35', go)
    for k in range(16): v = -12 + 1.5 * k; c.lay([(-4.5, v), (-4.5, v + .75), (-3., v + 1.5), (-3., v + .75)], 'e0503f', go)
    x, y, t, z = plan['race_in']; go = frame(x, y, t)
    for i in range(3): u = 6 + 7 * i; c.shape([(u, -4), (u + 3, 0), (u, 4), (u - 1.6, 4), (u + 1.4, 0), (u - 1.6, -4)], '3fb39c', go)
    P = lambda a, b: go(-8 + b, -a); c.text('ARRIVALS', 15, 3.4, 'fff2da', P)
    x, y, z = plan['tower']; c.ring(5., 6.4, ['3fb39c', 'fff2da'], frame(x, y, 0), n=24)
    return c


def stands(L, plan):
    """Tower squares are aircraft stands. Mint corners can merge, cream ones stand alone."""
    c = Coat(L, .10)
    for g in plan['groups']:
        E = g['corners']; go = frame(g['x'], g['y'], g['deg']); m = [sum(p[i] for p in E) / len(E) for i in (0, 1)]; c.shape(E, '8d86a0', go); c.shape(E, 'ffcb35', go, .01, [[(m[0] + (p[0] - m[0]) * (1 - .55 / hypot(p[0] - m[0], p[1] - m[1])), m[1] + (p[1] - m[1]) * (1 - .55 / hypot(p[0] - m[0], p[1] - m[1]))) for p in E][::-1]])
    for j, (r, x, y, t, i) in enumerate(plan['sites'], 1):
        go = frame(x, y, degrees(t)); col = '3fb39c' if i else 'f3e4cb'; ink = 'fff2da' if i else '1f7d86'; c.shape(oblong(8, 8, .7, 3), ink, go, .02); c.shape(oblong(7.3, 7.3, .5, 3), col, go, .03)
        for a in range(4): F = (lambda f: lambda u, v: go(*f(u, v)))(frame(0, 0, 90 * a)); c.shape([(3.3, 3.3), (1.5, 3.3), (1.5, 2.9), (2.9, 2.9), (2.9, 1.5), (3.3, 1.5)], 'ffcb35', F, .04)
        c.text(str(j), 3.6, 2.5, ink, go, 0, 0, .04)
    return c
