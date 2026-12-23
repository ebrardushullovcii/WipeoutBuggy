"""The number 9, as functions. pieces.py makes the finished bus out of it, and the bus station three halves."""
BUS_L, BUS_W = 4.5, 1.5                                                     # half length, half width


def loft(rows, z0, z1, r, tile, cap=True):
    """A box with round corners along Y. rows: (y, how much smaller)."""
    out = []
    for y, inset in rows:
        w, h = 2 * (BUS_W - inset), max((z1 - z0) - 1.2 * inset, .72 * (z1 - z0))           # a thin band stays a band
        out.append([V((x, y, (z0 + z1) / 2 + z)) for x, z in rect(w, h, min(r, h * .45), 2)])
    join(out, tile if not callable(tile) else 0, len(out[0]), True, cap, colors=tile if callable(tile) else None)


def flounder():
    """The driver. Both eyes are on the same side, and it's the wrong one. About 1.5 m tall, looks to -Y."""
    join([[V((.62 * w * cos(tau * i / 18), .17 * w ** .5 * sin(tau * i / 18), z)) for i in range(18)] for z, w in ((-.72, .15), (-.55, .55), (-.25, .92), (.1, 1), (.42, .78), (.62, .40), (.70, .10))], flounder_, 18)
    for x, z, r, d in ((-.10, .36, .15, V((-.75, -1, .5))), (-.36, .22, .19, V((-1, -.8, -.1)))):
        e = V((x, -.15, z)); d = d.normalized()
        ball(e, r, white2, 12, 7); ball(e + d * r * .72, r * .45, rub, 9, 5)
        shell(e, (r * 1.09,) * 3, flounder_, 12, 89, 12, 4, (X, Y, Z), .02)
    pipe(catmull([(.02, -.17, -.02), (.18, -.18, -.08), (.36, -.13, -.02)], 3), .028, mouth, 5)
    lat((.04, 0, .56), (.12, 0, 1), [(0, .30), (.10, .31), (.12, .40), (.26, .42), (.30, .34), (.31, .02)], navy, 16)
    disc((.06, -.40, .78), X, Z, .11, gold, 10)
    for s in (1, -1): pipe([(s * .50, -.05, -.20), (s * .52, -.38, -.28), (s * .30, -.60, -.22)], .09, flounder_, 6)


def bus_body(back=BUS_L, riders=True, double=False, wheels=False):
    """Everything but the wheels, from the front (-4.5) to `back`. A half bus ends in a flat dark wall."""
    f = -BUS_L
    whole = back >= BUS_L
    nose = [(f, .26), (f + .10, .10), (f + .32, .02), (f + .6, 0)]
    tail_ = [(back - .5, 0), (back - .2, .03), (back - .06, .11), (back, .24)] if whole else [(back, 0)]
    middle = [(f + 2.0, 0), (0, 0)] if whole else []
    loft(nose + middle + tail_, .72, 2.40, .24, green)
    out = lambda rows, d: [(y - (y == f) * .02 + (y == back) * .02, i - d) for y, i in rows]      # a little proud, also at the ends
    loft(out(nose + middle + tail_, .035), 2.18, 2.42, .10, cream)
    loft(out(nose + middle + tail_, .03), 1.22, 1.36, .05, orange)
    roof = [(f + .03, .34), (f + .14, .14), (f + .45, .03), (f + .8, 0)] + middle + ([(back - .7, 0), (back - .3, .04), (back - .06, .16), (back, .34)] if whole else [(back, 0)])
    loft(roof, 3.52, 4.44 if not double else 4.05, .34 if not double else .2, cream)
    loft(out(roof, .03), 3.50, 3.62, .05, green)
    box((0, (f + back) / 2, 2.42), (2.6, back - f - .5, .08), dark, 0)
    if not whole: box((0, back - .05, 3.0), (2.9, .06, 1.2), dark, 0)
    posts = [f + .20, f + 2.0, f + 3.7] + ([f + 5.4, f + 7.1, back - .16] if whole else [])
    for y in posts:
        for s in (1, -1): beam((s * (BUS_W - .12), y, 2.38), (s * (BUS_W - .12), y + (.10 if y == posts[0] else 0), 3.58), (.17, .17), cream, .02)
    if whole:                                                                        # a back window, and an exhaust that has seen better days
        for x in (-.5, .5): beam((x, back - .16, 2.38), (x, back - .2, 3.58), .12, cream, .02)
        pipe(catmull([(.9, back - .4, .75), (.9, back + .22, .72), (.95, back + .36, 1.0)], 3), .11, rust, 8)
        for s in (1, -1): rod((s * 1.1, back - .06, 1.70), (s * 1.1, back + .06, 1.70), .17, redlight, 12)
        picture((0, back + .012 - .0, 1.80), -X, Z, 1.2, .62, nine)
    for y in [p + .85 for p in posts[1:-1]] if whole else []:                        # seats
        for s in (1, -1): box((s * .72, y + .35, 2.78), (.95, .14, .75), seat, .04)
    # its face
    for s in (1, -1):
        c = V((s * .98, f + .04, 1.78))
        rod(c + Y * .16, c + F * .10, .37, steel, 18, .03); ball(c + F * .06, (.30, .13, .30), lamp, 16, 8)
        disc(c + F * .20 + V((s * -.05, 0, -.05)), X, Z, .11, rub, 12)
        shell(c + F * .02, (.40, .27, .40), green, 8, 88, 16, 4, (X, Y, Z), .03)
        rod((s * 1.18, f + .1, 1.05), (s * 1.18, f - .02, 1.05), .13, amber, 10)
        pipe(catmull([(s * 1.42, f + .35, 3.1), (s * 1.78, f + .05, 3.2), (s * 1.86, f - .02, 2.9)], 3), .035, steel, 5)
        box((s * 1.88, f - .02, 2.72), (.28, .10, .46), navy, .03)
    for k in range(5): box((0, f - .03, 1.26 + .135 * k), (1.12 - .10 * abs(k - 2), .10, .075), steel, .02)            # the radiator is a moustache
    pipe(catmull([(-1.42, f + .32, .82), (-1.1, f - .10, .84), (0, f - .18, .76), (1.1, f - .10, .84), (1.42, f + .32, .82)], 4), .12, steel, 8)
    box((0, f - .02, 3.92), (2.1, .16, .48), dark, .04); picture((0, f - .105, 3.92), X, Z, 2.0, .40, SIGN['left'])
    for s in (1, -1): picture((s * (BUS_W + .012), f + 1.3, 1.80), Y * s, Z, .62, .62, nine)
    for x in (-.02,): beam((x, f + .20, 2.38), (x, f + .30, 3.58), .08, cream, .01)
    moved(place(.62, f + .95, 2.98, 0, .92), flounder)
    rod((.62, f + .42, 2.62), (.62, f + .34, 2.70), .34, rub, 14)
    if riders:
        spots = [(-1, f + 1.1, 78, fishyellow, 1), (1, f + 2.85, -75, fishorange, 1), (-1, f + 2.85, 100, fishteal, 1)]
        if whole: spots += [(1, f + 4.55, -100, fishteal, 1), (-1, f + 4.55, 74, fishorange, 1), (1, f + 6.25, -80, fishyellow, 1), (-1, f + 6.25, 104, fishyellow, 1), (1, f + 7.7, -95, fishorange, 1)]
        for k, (s, y, t, m, c) in enumerate(spots): moved(place(s * (1.28 + .10 * (k % 2)), y, 3.0 + .05 * (k % 3), -t, 1.15) @ Matrix.Rotation(radians(16), 4, 'X'), fish, m, c)


flounder_ = T['flounder']


def bus_wheel(s=1):
    """Its middle at the origin, X is the axle. s: the side that looks out."""
    lat((-.24, 0, 0), X, [(0, .50), (.02, .68), (.09, .76), (.39, .76), (.46, .68), (.48, .50)], tire, 22, True)
    lat((s * .245, 0, 0), X * s, [(-.02, .46), (.02, .46), (.0, .36), (.05, .20), (.10, .16), (.11, .02)], cream, 18, False)
    for k in range(5): bolt(V((s * .27, .28 * cos(tau * k / 5), .28 * sin(tau * k / 5))), X * s, .055, steel)


def bus_deck():
    """The second deck of the number 9, open at the top."""
    f, b = -BUS_L, BUS_L
    rows = [(f + .10, .12), (f + .3, .02), (f + .6, 0), (0, 0), (b - .5, 0), (b - .12, .05), (b, .16)]
    loft(rows, 3.95, 4.20, .10, green)
    def rim(d, z): return [V((x, y, z)) for x, y in rect(2 * (BUS_W - d), 2 * (BUS_L - .12 - d), .5, 3)]
    outer = [rim(.02, 4.15), rim(-.02, 4.6), rim(.0, 5.10)]
    n = len(outer[0])
    join(outer + [rim(.14, 5.10), rim(.14, 4.18)], green, n, True, False, colors=lambda i, j: cream if j >= 2 else green)
    pipe(rim(.07, 5.14), .085, orange, 7, True)
    pipe([p + Z * .42 for p in rim(.07, 5.14)], .045, steel, 5, True)
    for k in range(0, n, 2): p = rim(.07, 5.14)[k]; rod(p, p + Z * .42, .035, steel, 5)
    grid([[V((x, y, 4.21)) for x in (-1.36, 1.36)] for y in (f + .3, b - .3)], wood, lambda j, i: (i, j), False)
    for y in (-2.6, -1.0, .6, 2.2):
        for s in (1, -1): box((s * .72, y, 4.72), (1.0, .14, .95), seat, .04); box((s * .72, y - .32, 4.50), (1.0, .55, .14), seat, .03)
    who = [(-.72, -3.5, 20, fishorange), (.75, -3.5, -25, fishteal), (.72, -1.55, -70, fishyellow), (-.72, -1.5, 60, fishteal), (.72, .1, 10, fishorange), (-.75, .15, 95, fishyellow), (-.72, 1.75, -10, fishorange), (.75, 1.8, -110, fishteal), (.1, 3.4, 170, fishyellow)]
    for k, (x, y, t, m) in enumerate(who): moved(place(x, y, 5.10 + .08 * (k % 3), -t, 1.25), fish, m, k % 3 != 1)
    pipe(catmull([(-1.0, -3.9, 5.15), (-1.0, -3.95, 6.0), (-1.02, -3.9, 6.9)], 3), .04, wood, 5)                 # a flag, so that nobody gets lost
    grid([[V((-1.0 + .95 * u, -3.9 + .12 * sin(u * 5), 6.85 - .6 * v - .10 * u * (1 - 2 * v) * 2)) for u in (0, .33, .66, 1)] for v in (0, 1)], orange, lambda j, i: (i / 3, j))
    grid([[V((-1.0 + .95 * u, -3.88 + .12 * sin(u * 5), 6.85 - .6 * v - .10 * u * (1 - 2 * v) * 2)) for u in (1, .66, .33, 0)] for v in (0, 1)], orange, lambda j, i: (i / 3, j))
