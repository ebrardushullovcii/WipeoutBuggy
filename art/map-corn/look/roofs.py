"""What you jump from: barn roofs, greenhouses, the big ramp and the round kickers, now giant pies.

The car keeps driving on the layout's own shapes. These skins lie a few centimetres above them and stop nobody.
They take their heights from the ground, so when somebody moves a barn, its shingles go along."""
from kit import *


def skin(ht, x, y, deg, lift):
    """From metres along and across a roof to a point relative to its origin."""
    c, s = cos(radians(deg)), sin(radians(deg)); z0 = ht(x, y); return lambda u, v, up=0.: V((u * c - v * s, u * s + v * c, ht(x + u * c - v * s, y + u * s + v * c) - z0 + lift + up))


def barn(ht, x, y, deg, l, h, seed=1):
    """Red shingles in rows round the ridge, a cream band and a hayloft door on each long side."""
    b = Piece(seed); r = b.r; P = skin(ht, x, y, deg, .05); half = l / 2; foot = h / .46 - .9; rows = 11; step = foot / rows

    def line(d, n):
        """n points all the way round the ridge, d metres from it."""
        whole = 4 * half + tau * d; out = []
        for i in range(n):
            t = (i % n) / n * whole
            if t < 2 * half: out.append((half - t, d))
            elif t < 2 * half + pi * d: a = (t - 2 * half) / max(d, 1e-6) + pi / 2; out.append((-half + d * cos(a), d * sin(a)))
            elif t < 4 * half + pi * d: out.append((-half + t - 2 * half - pi * d, -d))
            else: a = (t - 4 * half - pi * d) / max(d, 1e-6) - pi / 2; out.append((half + d * cos(a), d * sin(a)))
        return out
    for k in range(rows):
        d0, d1 = k * step + .25, (k + 1) * step + .33; n = int(round((4 * half + tau * d1) / 1.75)); A, B = line(d0, n), line(d1, n)
        for i in range(n):
            j = (i + 1) % n; hue = CREAM if k == 8 else mix(BARN, r.choice(['d8503a', '8c2430', 'c8372d', 'b8322c']), r.uniform(.2, .9)); e = r.uniform(0, .02)
            b.add([P(*A[i]), P(*A[j]), P(*B[j], .05 + e), P(*B[i], .05 + e), P(*B[j], -.09), P(*B[i], -.09)], [[0, 3, 2, 1], [3, 5, 4, 2]], [hue, mix(hue, INK, .55)], False, None, .05)
    n = 13                                                                   # the ridge: a cream cap with a dark seam between the planks
    for i in range(n): a, c = -half + l * i / n + .04, -half + l * (i + 1) / n - .04; b.add([P(a, -.75, .08), P(c, -.75, .08), P(c, 0, .12), P(a, 0, .12), P(c, .75, .08), P(a, .75, .08)], [[0, 1, 2, 3], [3, 2, 4, 5]], CREAM if i % 2 else 'f0d9ac', False, None, .03)
    for side in (-1, 1):                                                     # a hayloft door as big as a truck, painted on boards
        w, lo, hi = 4.2, 3.2, 8.8; m, q = 14, 9
        for i in range(m):
            for j in range(q):
                u0, u1, v0, v1 = -w + 2 * w * i / m, -w + 2 * w * (i + 1) / m, lo + (hi - lo) * j / q, lo + (hi - lo) * (j + 1) / q; u, v = (u0 + u1) / (2 * w), ((v0 + v1) / 2 - lo) / (hi - lo) * 2 - 1
                rim = i in (0, m - 1) or j in (0, q - 1) or i in (m // 2 - 1, m // 2) and False; cross = abs(abs((u * 2) % 2 - 1) - abs(v)) < .17 if abs(u) > .04 else True; hue = CREAM if rim or cross else mix('8c2430', '6d1c2a', .5 * (i % 2)); f = [P(u0, side * v0, .1), P(u1, side * v0, .1), P(u1, side * v1, .1), P(u0, side * v1, .1)]; b.add(f if side > 0 else f[::-1], [[0, 1, 2, 3]], hue, False, None, .02)
    return b


def greenhouses(ht, g):
    """Four round glass roofs, lit from inside. Two batches: frames, and panes that glow. The tomatoes watch."""
    a, glow = Piece(5), Piece(6); P = skin(ht, g['x'], g['y'], g['deg'], .05); n, gap = g['n'], g['gap']; W = gap * n / 2; L = g['long'] / 2 + 6.5; per = 12; nu, nv = n * per, 14; du, dv = 2 * W / nu, 2 * L / nv; r = Random(3)
    for i in range(nu):
        for j in range(nv):
            u0, v0 = -W + i * du, -L + j * dv; e = .09; k = (i + .5) % per / per; high = sin(pi * k); w = r.random()
            if i % per in (0, per - 1): a.add([P(u0, v0), P(u0 + du, v0), P(u0 + du, v0 + dv), P(u0, v0 + dv)], [[0, 1, 2, 3]], 'c9b28a' if j % 2 else 'b99f78', False, None, .04); continue      # a wooden gutter between two roofs
            hue = mix(mix('1d7f7a', '53c4ad', high), 'ffd98a', .75 * max(0, sin(j * 1.9 + i // per * 2.1)) ** 2 * high) if w > .06 else ('a8ecd8' if w > .03 else '14605f'); c1 = mix(hue, 'e9fff4', .38); q = [P(u0 + e, v0 + e, .01), P(u0 + du - e, v0 + e, .01), P(u0 + du - e, v0 + dv - e, .01), P(u0 + e, v0 + dv - e, .01)]
            glow.add(q, [[0, 1, 2], [0, 2, 3]], [mix(hue, c1, .25), c1], False, None, .03)
    for i in range(nu + 1):                                                  # frames: thicker ones where a roof ends
        if i % per in (0,): continue
        u = -W + i * du; w = .22 if i % per in (1, per - 1) else .1; pts = [-L + j * dv for j in range(nv + 1)]; a.ribbon([P(u - w, v, .045) for v in pts], [P(u + w, v, .045) for v in pts], CREAM)
    for j in range(nv + 1):
        for k in range(n):
            us = [-W + (k * per + i) * du for i in range(1, per)]; v = -L + j * dv; w = .24 if j in (0, nv) else .1; a.ribbon([P(u, v + w, .04) for u in us], [P(u, v - w, .04) for u in us], CREAM)
    for k in range(n):                                                       # tomatoes behind the glass, all looking up at whoever drives over them
        for q in range(5):
            u, v = -W + gap * (k + .5) + r.uniform(-7, 7), -14 + 7 * q + r.uniform(-1.5, 1.5); s = r.uniform(.95, 1.35); disc = lambda x, y, z, rad, m, col: glow.add([P(u + x + rad * cos(tau * i / m), v + y + rad * sin(tau * i / m), z) for i in range(m)], [list(range(m))], col, False, None, .02)
            disc(0, 0, .05, s, 12, 'e2402c'); disc(-s * .3, s * .35, .06, s * .42, 8, 'ff7a55')
            for e in (-1, 1): disc(e * s * .36, 0, .07, s * .3, 8, 'fff8ea'); disc(e * s * .36 + .08, -.06, .08, s * .15, 6, INK)
            for i in range(5): t = pi / 2 + (i - 2) * .55; glow.add([P(u + s * .75 * cos(t + .2), v + s * .75 * sin(t + .2), .07), P(u + s * .75 * cos(t - .2), v + s * .75 * sin(t - .2), .07), P(u + s * 1.35 * cos(t), v + s * 1.35 * sin(t), .07)], [[0, 2, 1]], '4c9a3c', False, None, .02)
    return a, glow


def ramp(ht, x, y, deg, h):
    """The county's long jump: planks with chevrons that point the way, red and cream teeth on the lip, straw down both sides."""
    b = Piece(8); P = skin(ht, x, y, deg, .05); r = b.r; n = 30; long = 24.
    for i in range(n):
        u0, u1 = -long + long * i / n + .03, -long + long * (i + 1) / n - .03
        for j in range(11):
            v0, v1 = -11 + 2 * j, -11 + 2 * (j + 1); vm = abs((v0 + v1) / 2); um = (u0 + u1) / 2; chev = ((um + vm * .7) % 7.) < 2.3 and um < -2.2; hue = (RED if j % 2 else CREAM) if um > -1.7 else mix(ORANGE, 'ffb347', r.random() * .5) if chev else mix(WOOD, r.choice(['b87a48', '7d4e30', 'c78c55']), r.uniform(.3, 1)); b.add([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], [[0, 1, 2, 3]], hue, False, None, .03)
    for side in (-1, 1):                                                     # the sides: bales laid like bricks
        for i in range(12):
            for j in range(5):
                off = 1. if j % 2 else 0.; u0, u1 = max(-long, -long + 2 * i + off + .05), min(0, -long + 2 * i + 2 + off - .05); v0, v1 = 11.05 + 1.5 * j, 12.5 + 1.5 * j; top = h + .45 * (u0 + u1) / 2
                if .5 * (v1 - 11) > top + .6 or u1 - u0 < .3: continue
                f = [P(u0, side * v0, .03), P(u1, side * v0, .03), P(u1, side * v1, .03), P(u0, side * v1, .03)]; b.add(f if side > 0 else f[::-1], [[0, 1, 2, 3]], mix(STRAW, r.choice(['c99a3e', 'f3da86']), r.uniform(.1, .8)), False, None, .03); m = (u0 + u1) / 2; f = [P(m - .07, side * v0, .045), P(m + .07, side * v0, .045), P(m + .07, side * v1, .045), P(m - .07, side * v1, .045)]; b.add(f if side > 0 else f[::-1], [[0, 1, 2, 3]], 'b5472f')
    for i in range(16):                                                      # and down the back
        for j in range(11): u0, u1 = i * 1.15 + .05, i * 1.15 + 1.1; v0, v1 = -11 + 2 * j + .04, -9 + 2 * j - .04; b.add([P(u0, v0, .02), P(u1, v0, .02), P(u1, v1, .02), P(u0, v1, .02)], [[0, 1, 2, 3]], mix(STRAW, r.choice(['c99a3e', 'f3da86', 'b98d3a']), r.uniform(.1, .9)), False, None, .03)
    return b


PROFILE = [(12, -.02), (10.9, .2), (9.8, .5), (8.7, .88), (7.6, 1.33), (6.5, 1.84), (5.6, 2.28), (4.2, 2.28)]          # the layout's kicker


def pie(kind):
    """The kicker, 24 m across: a pie of the county fair on a checkered cloth. The crust is the edge that throws you."""
    b = Piece(30 + kind); r = b.r; n = 36; a, c, fill, deep = [('d8402f', 'fff3dc', 'b3182c', '7c1024'), ('3f63b5', 'fff3dc', '6a3a9c', '44246e'), ('2f8f7c', 'fff3dc', 'e8791e', 'b0520f')][kind]; up = .035
    def z(q): return float(np.interp(-q, [-k[0] for k in PROFILE], [k[1] for k in PROFILE])) if q > 4.2 else 2.28
    # The same 36 sides as the solid shape, so nothing shines through. In between, points lie on the straight edge
    def p(q, i, h=0.):
        k = int(floor(i)); f = i - k; u, w = tau * k / n, tau * (k + 1) / n; return ((1 - f) * q * cos(u) + f * q * cos(w), (1 - f) * q * sin(u) + f * q * sin(w), z(q) + up + h)
    rings = [12.05, 10.9, 9.8, 8.7, 7.6, 6.9]
    for j, (q, w) in enumerate(zip(rings, rings[1:])):
        for i in range(n * 2):
            k = (i // 2 + j) % 2 if j < 4 else 1; hue = a if (i // 2 + j) % 2 == 0 else c; hue = mix(hue, a, .42) if (i // 2 % 2 == j % 2) and False else hue; b.add([p(q, i / 2), p(q, (i + 1) / 2), p(w, (i + 1) / 2), p(w, i / 2)], [[0, 1, 2, 3]], hue if j < 4 else mix(STEEL, 'ffffff', .25 * (i % 2)), False, None, .02)
    for i in range(n * 2):                                                   # a fluted crust, baked darker in the grooves
        g = .05 if i % 2 else -.0; h = .05 if (i + 1) % 2 else -.0; col = [mix('d98a35', 'f3b85a', .5 + .5 * (i % 2)), mix('eaa84a', 'ffd383', .5 + .5 * (i % 2)), 'd98a35']
        for (q, w, e), k in zip([(6.9, 6.2, 0.), (6.2, 5.55, 0.), (5.55, 4.7, 0.)], col): b.add([p(q, i / 2, g), p(q, (i + 1) / 2, h), p(w, (i + 1) / 2, h), p(w, i / 2, g)], [[0, 1, 2, 3]], k, True, None, .03)
    b.add([(4.75 * cos(tau * i / n), 4.75 * sin(tau * i / n), 2.28 + .036) for i in range(n)], [list(range(n))], fill, False, None, 0)
    for i in range(26): t, d = i * 2.4, 4.4 * sqrt((i + .5) / 26); s = r.uniform(.28, .42); m = 7; b.add([(d * cos(t) + s * cos(tau * k / m), d * sin(t) + s * sin(tau * k / m), 2.28 + .045) for k in range(m)], [list(range(m))], mix(fill, 'ffb0a0', .35) if i % 3 else deep, False, None, .05)
    for side in range(2):                                                    # the lattice
        for i in range(-3, 4):
            d = i * 1.28; e = sqrt(max(0, 4.85 ** 2 - (abs(d) + .1) ** 2)); w = .27; q = [(-e, d - w), (e, d - w), (e, d + w), (-e, d + w)]; q = q if side == 0 else [(y, -x) for x, y in q]; b.add([(x, y, 2.28 + .065 + .012 * side) for x, y in q], [[0, 1, 2, 3]], mix('eaa84a', 'ffd383', r.random()), False, None, .03)
    return b
