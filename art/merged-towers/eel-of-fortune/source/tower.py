"""Every piece of the Eel of Fortune. build() fills PARTS with name: (object, bone).

The tower stands on a pair of linked squares: 8 x 8 m each, middles 18 m apart along X. Riptide stands on the square at -X, Livewire on the one at +X,
and the road goes through between them along Y, under the wheel.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
paint_ = _load('eel_paint', HERE + '/paint.py')
THIN, edges = paint_.THIN, paint_.edges                                 # where the fields of the wheel begin

RIP, LIVE = V((-9, 0, 0)), V((9, 0, 0))
C = V((0, 0, 24.6))                                                     # axle of the wheel
DISC = 6.62                                                             # the wheel without the eel
BIG = 1.2                                                               # the head is written at size 1
HEAD = C + V((0, -1.20, 8.75))                                          # middle of the eel's head
GUN = RIP + Z * 12.02                                                   # axle of Riptide's barrel
FACE = LIVE + Z * 8.75                                                  # neck of Livewire

RIPTIDE_PARTS = {'01 • Dock and accumulator': 'root', '02 • Slew carriage [Z]': 'riptide_turn', '03 • Riptide nozzle [X]': 'riptide_gun'}
LIVEWIRE_PARTS = dict(LW_Body='root', LW_Lever='livewire_lever', LW_Neck='root', LW_Head='livewire_head', LW_Jaw='livewire_jaw', LW_Brow_L='livewire_brow_L', LW_Brow_R='livewire_brow_R',
                      LW_Eye_L='livewire_eye_L', LW_Eye_R='livewire_eye_R', LW_Ears='livewire_head', LW_Hair='livewire_head', LW_Electrode='livewire_head', LW_FX_Mouth='livewire_head', LW_FX_Idle='livewire_head')


def around(a, r, y=0.):
    """A point on the wheel: degrees clockwise from the top, distance from the axle."""
    a = radians(a)
    return C + V((r * sin(a), y, r * cos(a)))


def step(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the wheel

def disc():
    k, n = 1900 / 2000, 96
    y = -.42
    i = len(G.vs)
    G.vs.append(C + Y * y)
    G.vs.extend([around(360 * j / n, DISC, y) for j in range(n)])
    at = lambda r, a: ((.25 + .25 * r * sin(a)), .75 + .25 * r * cos(a))
    for j in range(n):
        a, b = tau * j / n, tau * (j + 1) / n
        raw([i, i + 1 + (j + 1) % n, i + 1 + j], [at(0, 0), at(k, b), at(k, a)])
    # the rim, and a back in two colours
    lat(C, F, [(-.42, DISC - .3), (-.42, DISC + .1), (-.30, DISC + .2), (.34, DISC + .2), (.52, DISC + .08), (.52, DISC - .16), (.42, DISC - .2)], gold, n, False)
    lat(C, Y, [(.40, DISC - .1), (.40, 5.0), (.40, 1.0)][::-1], navy, 48, False, colors=lambda i, j: (violet, pink)[i // 2 % 2] if j else (pink, ivory)[i // 4 % 2])
    for r in (2.6, 5.0): ring(C + Y * .42, Y, r, .09, gold, 48, 6)
    # pegs, for the clicking. One on every border and one in the middle of every wide field
    e = edges()
    for j in range(len(e) - 1):
        spots = [e[j]] if e[j + 1] - e[j] < THIN + 1 else [e[j], (e[j] + e[j + 1]) / 2]
        for a in spots:
            p = around(a, DISC - .14, -.5)
            rod(p, p + F * .34, .085, steel, 7)
            ball(p + F * .38, .13, gold, 8, 5)
    # the hub
    lat(C, F, [(.42, 1.42), (.62, 1.42), (.72, 1.30), (.72, 1.1)], gold, 36, False)
    lat(C, F, [(.62, 1.12), (.80, 1.12), (.92, .98), (.96, .9)], violet, 36, False)
    sticker(C + F * .965, F, 1.84, 1.84, hub, True)
    for j in range(12): bolt(C + F * .72 + (X * cos(tau * j / 12) + Z * sin(tau * j / 12)) * 1.27, F, .06, navy)
    lat(C, Y, [(.40, .95), (.9, .9), (1.5, .62), (1.9, .55)], steel, 20)
    part('EF_Wheel', 'wheel', C)


# ---- the eel: s is the way along its body in degrees, from the head to the left, down and around to its own mouth

def thick(s):
    return 1.17 - .10 * step(0, 30, s) + .12 * sin(pi * min(1, s / 230)) - .72 * step(190, 322, s)


END = 322                                                               # here it leaves the wheel


def spine():
    """Points and thickness from the back of the head to the tip of the tail."""
    pts, rad = [], []
    for k in range(107):
        s = 4 + (END - 4) * k / 106
        r = thick(s)
        lift = 1 - step(4, 30, s)
        pts.append(around(-s, DISC + .16 + r + .35 * lift, -1.0 * lift))
        rad.append(r)
    r = rad[-1]
    a = pts[-1]
    w = (pts[-1] - pts[-2]).normalized()
    in_ = lambda x, y, z: HEAD + V((x, y, z)) * BIG
    more = curve(a, a + w * 2.6 + Z * .5, in_(4.0, -2.2, -.55), in_(2.35, -2.62, -.36), 12)[1:]
    more += catmull([in_(2.35, -2.62, -.36), in_(1.45, -2.42, -.28), in_(.75, -1.95, -.28), in_(.20, -1.5, -.28)], 3)[1:]
    pts += more
    rad += [r + (.33 - r) * step(0, len(more), k + 1) for k in range(len(more))]
    return pts, rad


def eel_body():
    pts, rad = spine()
    n, rows, out = 18, [], []
    for k, p in enumerate(pts):
        w = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        o_ = p - C                                                      # the back points away from the axle
        o_.y = 0
        u = (o_ - w * o_.dot(w)).normalized()
        v = w.cross(u)
        out.append((p, u, v, w))
        rows.append([p + rad[k] * (u * cos(tau * j / n) + v * .94 * sin(tau * j / n)) for j in range(n)])
    along = [0]
    for a, b in zip(pts, pts[1:]): along.append(along[-1] + (b - a).length)
    period, part_ = 3.4, 0
    fold = [2 * (d / period / 2 % 1) for d in along]

    def uv(j, i):
        i = i % n
        return tw(along[j] / period), 1 - 2 * abs((i / n + .5) % 1 - .5) * .985
    skin(rows, eel_, uv)
    i = len(G.vs)                                                       # the tip
    G.vs.append(pts[-1] + out[-1][3] * .2)
    b = i - n
    for j in range(n): face([b + j, b + (j + 1) % n, i], eel_, [(.5, .5), (.6, .5), (.55, .6)])
    part('EF_Eel', 'wheel', C, 60)

    # one long fin, with waves in it
    a, m = 12, 112
    fin_rows = []
    for k in range(a, m):
        p, u, v, w = out[k]
        t = (k - a) / (m - 1 - a)
        h = (.95 * sin(pi * min(1, t * 6 + .12) / 2) if t < .15 else .95) * (1 - .55 * step(.55, 1, t)) * (1 + .10 * sin(k * 1.55))
        lean = .30 * sin(k * .78)
        q = p + u * rad[k] * .93
        fin_rows.append([q - v * .11, q + u * h * .55 + v * (lean * .4 - .05), q + u * h + v * lean, q + u * h * .55 + v * (lean * .4 + .05), q + v * .11])
    up = (0, .55, 1, .55, 0)
    skin(fin_rows, fin, lambda j, i: (tw(j * .5), up[i]), False)
    part('EF_Fin', 'wheel', C, 60)

    # the spots of an electric eel are light bulbs
    spots = [out[k] + (rad[k],) for k in range(9, 101, 3)]
    where = []
    for p, u, v, w, r in spots:
        d = (v * (1 if v.y < 0 else -1) * .90 + u * .42).normalized()
        where.append((p + d * r * .965, d, .24 + .10 * (r > .8)))
    for p, d, r in where: socket_(p, d, r * 1.18)
    part('EF_EelSockets', 'wheel', C)
    for k in (0, 1):
        for p, d, r in where[k::2]: lamp(p, d, r)
        part('EF_EelBulbs_' + 'AB'[k], 'wheel', C, bulbs='AB'[k])


# ---- the head of the eel. Heights and angles are measured from HEAD, 0 is the front and + is towards +X

TC = radians(72)
TOPH, LOW = 1.95, -1.55


def wide(h):
    m = -.15
    q = (h - m) / (TOPH - m) if h > m else (m - h) / (m - LOW)
    return 2.12 * max(0, 1 - q ** 2.5) ** (1 / 2.5)


def skull(t, h, off=0.):
    a = wide(h) + off
    snout = .62 * exp(-((h - .10) / .62) ** 2)
    f = max(0, cos(t))
    deep = (a * 1.02 + snout * f ** 1.5) if cos(t) > 0 else a * .92
    return HEAD + V((a * sin(t), -deep * cos(t), h))


def upper_lip(t):
    q = min(1, abs(t) / TC)
    return -.10 + .78 * q ** 2.2 - .05 * cos(t * 9) * (1 - q)


def lower_lip(t):
    q = min(1, abs(t) / TC)
    return -.92 + 1.55 * q ** 2.2


def seam(t):
    return .68 - .30 * (1 - (1 - (abs(t) - TC) / (pi - TC)) ** 2)


up_ = lambda t: upper_lip(t) if abs(t) < TC else seam(t)
lo_ = lambda t: lower_lip(t) if abs(t) < TC else seam(t) - .05
N = 56
THS = [-pi + tau * (i + .5) / N for i in range(N)]
JAW = HEAD + V((0, .55, .55))
EYES = {'L': (V((-.98, -1.32, 1.62)), .84), 'R': (V((.98, -1.32, 1.62)), .92)}       # one is a bit bigger, like Livewire's


def fang(t, h, w, l, down, m, off=-.16):
    q = skull(t, h, off)
    nose = V((sin(t), -cos(t), 0))
    u = V((cos(t), sin(t), 0))
    s = -1 if down else 1
    pl = [(-w / 2, -.12 * s), (w / 2, -.12 * s), (w * .5, l * .55 * s), (w * .34, l * s), (-w * .34, l * s), (-w * .5, l * .55 * s)]
    slab(q, u, Z, nose, pl if s > 0 else pl[::-1], .24, m, .05)


def eel_head():
    green = lambda j, i, k: (tw(i / N * 6), 1)
    k = 14
    rows = [[skull(t, up_(t) + (TOPH - .02 - up_(t)) * (j / k) ** .92) for t in THS] for j in range(k + 1)]
    skin(rows, eelhead, lambda j, i: (tw(i / N * 6), .30 + .68 * j / k))
    face([len(G.vs) - N + i for i in range(N)], eelhead, [(.5 + .2 * cos(tau * i / N), .9 + .08 * sin(tau * i / N)) for i in range(N)])
    # inside of the mouth
    r = lambda h, q: [HEAD + V((wide(h) * q * sin(t), -(wide(h) * q + .1 * cos(t)) * cos(t), h)) for t in THS]
    join([r(-.9, .55), r(-.7, .80), r(-.2, .86), r(.4, .86), r(.75, .92)], mouth, N, True, True)
    join([[skull(t, up_(t)) for t in THS], [skull(t, up_(t), -.34) for t in THS]], mouth, N, True, False)
    lips = [t for t in THS if abs(t) < TC * 1.05]
    pipe([skull(t, up_(t) + .02, .03) for t in lips], [.07 + .10 * cos(t / TC * 1.35) for t in lips], lip, 8)
    # teeth: two big ones in front, one of gold, and room for the tail
    for t, w, l, m in ((-62, .34, .30, tooth), (-46, .46, .48, tooth), (-28, .56, .58, goldtooth), (-9.5, .70, .74, tooth), (9.5, .70, .70, tooth), (28, .54, .30, tooth), (44, .46, .26, tooth), (60, .34, .24, tooth)):
        t = radians(t)
        fang(t, upper_lip(t) + .02, w, l, True, m)
    # nose: two little tubes, like real eels have. Clear skin between nose and mouth
    for s in (-1, 1):
        p = skull(radians(s * 11), .86, -.05)
        d = V((s * .30, -.85, .55)).normalized()
        lat(p, d, [(0, .17), (.18, .13), (.30, .16), (.36, .20), (.36, .13), (.2, .08)], eelhead, 12, False)
        ring(p + d * .36, d, .165, .045, lip, 12, 6)
    # gills, and pink cheeks
    for s in (-1, 1):
        for j in range(3):
            t = s * radians(112 + 13 * j)
            pipe([skull(t + s * .06 * sin(pi * q), .10 + .95 * q - .5, .015) for q in [e / 6 for e in range(7)]], [.02, .06, .075, .08, .075, .06, .02], fin, 6)
        c = skull(radians(s * 63), .98, .0)
        d = (c - HEAD - Z * .4).normalized()
        oval(c, d, .36, .24, lip, .02)
    for s in 'LR':                                                      # sockets
        c, r_ = EYES[s]
        ball(HEAD + c + V((0, .22, -.05)), (r_ * 1.10, r_ * 1.0, r_ * 1.06), eelhead, 20, 10)
    part('EF_Head', 'eel_head', HEAD, 60)

    k = 9
    rows = [[skull(t, LOW + .02 + (lo_(t) - LOW - .02) * (j / k) ** .85, -.012) for t in THS] for j in range(k + 1)]
    face([len(G.vs) + i for i in range(N)][::-1], eelhead, [(.5, .05)] * N)
    skin(rows, eelhead, lambda j, i: (tw(i / N * 6), .04 + .36 * j / k))
    join([[skull(t, lo_(t), -.34) for t in THS], [skull(t, lo_(t), -.012) for t in THS]], mouth, N, True, False)
    pipe([skull(t, lo_(t) - .03, .03) for t in lips], [.08 + .12 * cos(t / TC * 1.35) for t in lips], lip, 8)
    for t, w, l in ((-52, .36, .26), (-34, .46, .32), (-12, .52, .34), (11, .50, .30), (52, .34, .2)):
        t = radians(t)
        fang(t, lower_lip(t) - .02, w, l, False, tooth)
    part('EF_Jaw', 'eel_jaw', JAW, 60)

    for s, side in (('L', -1), ('R', 1)):
        c, r_ = EYES[s]
        c = HEAD + c
        ball(c, r_, eyewhite, 24, 14, (X, Z, F))
        part('EF_Eye_' + s, 'eel_head', c)
        look = V((-side * .10, -1, -.06)).normalized()
        u = Z.cross(look).normalized() * -1
        v = u.cross(look) * -1
        ax = (X, Z, F)
        q = c + F * r_ * .86
        ball(q, (r_ * .50, r_ * .50, r_ * .20), iris, 22, 8, ax)
        ball(q + F * r_ * .07, (r_ * .32, r_ * .32, r_ * .19), black, 18, 8, ax)
        ball(q + F * r_ * .22 + V((-.14, 0, .15)) * r_, r_ * .11, eyewhite, 8, 6)
        ball(q + F * r_ * .20 + V((.14, 0, -.13)) * r_, r_ * .055, eyewhite, 6, 5)
        part('EF_Pupil_' + s, 'eel_pupil_' + s, c)
        # what he sees after the third turn. A shallow dish in front of the eyeball
        rows, m = [], 28
        for e in range(6):
            a = radians(62 * e / 5)
            rows.append([c + V((r_ * 1.03 * sin(a) * cos(tau * i / m), -r_ * 1.03 * cos(a), r_ * 1.03 * sin(a) * sin(tau * i / m))) for i in range(m)])
        b = len(G.vs)
        G.vs.extend(sum(rows, []))
        for e in range(5):
            for i in range(m):
                ids = [(e, i), (e + 1, i), (e + 1, (i + 1) % m), (e, (i + 1) % m)]
                face([b + a_ * m + i_ for a_, i_ in ids], spiral, [(.5 + .1 * a_ * .98 * cos(tau * i_ / m), .5 + .1 * a_ * .98 * sin(tau * i_ / m)) for a_, i_ in ids])
        part('EF_Dizzy_' + s, 'eel_dizzy_' + s, c)
        # upper lid, half up: a professional smile
        shell(c, (r_ * 1.09,) * 3, eelhead, 28, 90, 24, 6, (X, F, Z))
        part('EF_Lid_' + s, 'eel_lid_' + s, c)
        e = c + V((0, -r_ * .62, r_ * 1.02))
        pipe([e + V((side * r_ * .98 * x, .34 * x * x, r_ * (.36 - .30 * x * x - .13 * x + (.16 if s == 'R' else 0)))) for x in [-1 + j / 5 for j in range(11)]], [.05 + .13 * (1 - abs(j / 5 - 1) ** 2.4) for j in range(11)], black, 10)
        part('EF_Brow_' + s, 'eel_brow_' + s, e)


def side_fins():
    """The two small fins behind his cheeks. They flap when he is dizzy."""
    for s, side in (('L', -1), ('R', 1)):
        p = skull(radians(side * 104), -.10, -.25)
        d = V((side * .92, -.18, .10)).normalized()
        u = Z
        n_ = d.cross(u).normalized() * side
        rows, k = [], 12
        for e in (-1, 1):                                                 # front and back
            row = []
            for j in range(k + 1):
                a = radians(-62 + 124 * j / k)
                l = 1.55 * (1 - .10 * (j % 2)) * (1 - .18 * abs(j / k - .5) * 2)
                g = (d * cos(a) + u * sin(a)).normalized()
                row.append([p + g * l * q + n_ * (.05 * e * (1 - q) + .16 * q * q + .05 * (j % 2) * q) for q in (0, .35, .7, 1)])
            order = row if e * side > 0 else row[::-1]
            skin(order, fin, lambda j, i: (tw(j * .5), (0.05, .35, .7, 1)[i]), False)
        ball(p, (.22, .30, .36), eelhead, 10, 6)
        part('EF_SideFin_' + s, 'eel_fin_' + s, p, 60)


def toupee():
    """A magnificent head of hair. Not his."""
    top = HEAD + V((0, .10, TOPH + .05))
    # a rug that follows the skull, and a wave on top that has its own opinion
    rows = []
    for j in range(7):
        a = radians(90 - 13.5 * j)
        rows.append([HEAD + V((1.72 * cos(a) * cos(q) * (1 + .05 * sin(5 * q)), .28 + 1.55 * cos(a) * sin(q), 1.0 + 1.35 * sin(a) + .16)) for q in [tau * i / 26 for i in range(26)]])
    skin(rows[::-1], blond, lambda j, i: (tw(i / 26 * 6), j / 6))
    for x, w, lean, h in ((-1.05, .50, -.55, .95), (-.55, .66, -.25, 1.45), (.04, .74, .10, 1.85), (.64, .66, .42, 1.42), (1.12, .50, .66, .90)):
        a = top + V((x, .95, -.35))
        pts = catmull([a, a + V((lean * .3, -.25, h * .75)), a + V((lean * .7, -1.0, h * 1.12)), a + V((lean, -1.78, h * .95)), a + V((lean * 1.2, -2.12, h * .45)), a + V((lean * 1.1, -1.84, h * .20))], 3)
        m = len(pts) - 1
        pipe(pts, [w * (.55 + .45 * sin(pi * min(1, .25 + .75 * e / m))) * (1 - .55 * step(.62, 1, e / m)) for e in range(m + 1)], blond, 10, up=X, flat=.8)
    # sideburns
    for s in (-1, 1):
        a = HEAD + V((s * 1.62, .15, 1.45))
        pipe([a, a + V((s * .32, -.05, -.42)), a + V((s * .42, -.10, -.95)), a + V((s * .36, -.14, -1.22))], [.34, .32, .22, .04], blond, 8, up=X, flat=.6)
    # the label is still on it
    a = HEAD + V((-1.72, -.30, 2.05))
    b = a + V((-.62, -.42, -.20))
    pipe([a, a.lerp(b, .5) + Z * .16, b], .025, ivory, 5)
    c = b + V((-.10, -.06, -.52))
    box(c, (.92, .05, .92), ivory, .01, (X, F * -1, Z))
    picture(c + F * .03, X, Z, .9, .9, real)
    part('EF_Toupee', 'eel_toupee', HEAD + V((0, .5, 1.75)), 55)


# ---------------------------------------------------------------- what holds it up

def marquee():
    """The sign over the road. EEL OF on the arch, FORTUNE below, and a line of bulbs around it."""
    y = -.95
    low, high = 7.15, 9.8
    outline = [(-5.35, low), (5.35, low), (5.35, high)]
    arch = [(3.45, high + .02)] + [(3.45 * cos(a), high + .55 + 1.25 * sin(a)) for a in [pi * k / 12 for k in range(13)]] + [(-3.45, high + .02)]
    outline += arch + [(-5.35, high)]

    def inset(d):
        """The same outline, d smaller on every side."""
        pts = [V((x, z)) for x, z in outline]
        out = []
        for i, p in enumerate(pts):
            a, b = pts[i - 1], pts[(i + 1) % len(pts)]
            t, r = (p - a).normalized(), (b - p).normalized()
            q = V((-(t.y + r.y), t.x + r.x))
            out.append(p + q * d / max(.35, 1 + t.dot(r)))
        return out
    plate = lambda d, y0, y1, m, be: slab(V((0, (y0 + y1) / 2, 0)), X, Z, F, [(p.x, p.y) for p in inset(d)], abs(y1 - y0), m, be)
    plate(0, .75, y, gold, .07)
    plate(.20, y, y - .12, navy, .03)
    plate(.62, y - .1, y - .2, violet, .03)
    letters('FORTUNE', (0, y - .42, 8.42), 1.46, .42, (yellow, red), -1, 8.5)
    letters('EEL OF', (0, y - .40, 10.32), .98, .36, (ivory, pink), -1, 4.1)
    # the back: they never see the front again
    box((0, .80, 8.5), (9.4, .12, 2.2), wood, .04)
    picture((0, .87, 8.5), -X, Z, 8.8, 2.1, backsign, (.05, .24, .95, .76))
    # bulbs
    line = inset(.41)
    spots, left = [], 0.
    for a, b in zip(line, line[1:] + line[:1]):
        d = (b - a).length
        while left < d:
            spots.append(a + (b - a) * left / d)
            left += .62
        left -= d
    for p in spots: socket_((p.x, y - .13, p.y), F, .19)
    part('EF_Marquee', 'root')
    for k in (0, 1):
        for p in spots[k::2]: lamp((p.x, y - .13, p.y), F, .165)
        part('EF_Bulbs_' + 'AB'[k], 'root', bulbs='AB'[k])


def frame_():
    """Two striped posts beside the road and a frame behind the wheel."""
    for s in (-1, 1):
        x = s * 4.78
        lat((x, .55, -.3), Z, [(0, .78), (.52, .78), (.62, .70), (.62, .5)], navy, 20)
        lat((x, .55, .3), Z, [(0, .56), (.12, .62), (.24, .56)], gold, 20)
        a, b = V((s * 4.5, 1.75, 7.2)), C + V((s * .5, 1.75, 0))
        beam((x, .55, 7.0), (x, 1.75, 7.7), (.7, .7), navy)
        beam(a, b, (.62, .5), violet, .06)
        for t in (.12, .5, .86): box(a.lerp(b, t), (.74, .62, .34), gold, .04, frame(b - a))
    a, b = V((-3.2, 1.75, 12.7)), V((3.2, 1.75, 12.7))
    beam(a, b, (.42, .36), violet)
    box((0, 1.45, 9.7), (9.4, .5, .5), navy, .05)
    lat(C + Y * 1.3, Y, [(0, .7), (.08, .95), (.8, .95), (.9, .8)], navy, 26)
    lat(C + Y * 2.2, Y, [(0, .5), (.1, .5), (.35, .3), (.38, .05)], gold, 18, False)
    for k in range(8): bolt(C + Y * 2.2 + (X * cos(tau * k / 8) + Z * sin(tau * k / 8)) * .74, Y, .08, steel)
    # the power comes from Livewire
    pipe(catmull([C + V((.6, 2.1, -.5)), C + V((2.4, 2.35, -5.0)), V((4.6, 2.35, 10.0)), V((5.9, 2.2, 5.6)), V((7.4, 1.6, 4.2))], 6), .13, black, 7)
    part('EF_Frame', 'root')
    for s in (-1, 1):
        x = s * 4.78
        # a candy stripe that winds up the post
        n, k = 16, 22
        rows = [[V((x + .42 * cos(tau * i / n), .55 + .42 * sin(tau * i / n), .4 + 6.9 * j / k)) for i in range(n)] for j in range(k + 1)]
        base = len(G.vs)
        G.vs.extend(sum(rows, []))
        for j in range(k):
            for i in range(n): face([base + j * n + i, base + j * n + (i + 1) % n, base + (j + 1) * n + (i + 1) % n, base + (j + 1) * n + i], pink if (i + j * 2) % 8 < 4 else ivory)
    part('EF_Stripes', 'root')
    # the arrow. Its tip bends when a peg passes, and it lies down when the head comes by
    q = V((0, -1.75, 11.35))
    box((0, -1.40, 11.15), (.9, .75, .5), gold, .06)
    part('EF_ArrowFoot', 'root')
    beam(q, q + V((0, -.02, 5.5)), (.40, .26), red, .05)
    slab(q + V((0, -.02, 6.25)), X, Z, F, [(-.72, -.85), (.72, -.85), (0, 1.0)], .30, red, .05)
    slab(q + V((0, -.19, 6.16)), X, Z, F, [(-.40, -.55), (.40, -.55), (0, .52)], .06, yellow, .01)
    part('EF_Arrow', 'arrow', q)


# ---------------------------------------------------------------- Livewire is the host

SHOULDER = {'L': LIVE + V((2.35, -.15, 7.35)), 'R': LIVE + V((-2.35, -.15, 7.35))}
HAND = {'L': LIVE + V((3.05, -3.45, 8.75)), 'R': LIVE + V((-4.35, -2.35, 11.75))}
POLE = {'L': LIVE + V((6.5, -.4, 4.5)), 'R': LIVE + V((-5.4, -3.2, 7.2))}
UPPER, LOWER = 2.75, 2.9
ELBOW = {s: ik(SHOULDER[s], HAND[s], UPPER, LOWER, POLE[s]) for s in 'LR'}
FLAT = {'L': V((-.75, .30, .35)), 'R': V((-.35, -1, .10))}               # where the palms look


def jacket():
    space(Matrix.Translation(LIVE))
    prof = [(4.30, 2.10), (4.9, 1.98), (5.5, 1.86), (6.2, 1.95), (6.9, 2.18), (7.45, 2.34), (7.9, 2.12), (8.22, 1.62)]
    heights = [p.x for p in catmull([(z, r, 0) for z, r in prof], 2)]
    radii = [p.y for p in catmull([(z, r, 0) for z, r in prof], 2)]
    gap = lambda z: .10 + .62 * step(5.3, 8.1, z) if z > 5.2 else .10 + .42 * step(5.2, 4.2, z)
    n = 34

    def at(z, r, a, off=0.): return V(((r + off) * 1.06 * sin(a), -(r + off) * .96 * cos(a), z))
    rows = [[at(z, r, gap(z) + (tau - 2 * gap(z)) * i / n) for i in range(n + 1)] for z, r in zip(heights, radii)]
    inner = [[at(z, r, gap(z) + (tau - 2 * gap(z)) * i / n, -.12) for i in range(n + 1)] for z, r in zip(heights, radii)]
    m = len(rows) - 1
    skin(rows, sequin, lambda j, i: (tw(i / n * 5), tw(j / m * 2)), False)
    skin([r[::-1] for r in inner], satin, lambda j, i: (tw(i / n * 4), j / m), False)
    for s in (0, -1):                                                   # the lapels
        edge = [(z, r) for z, r in zip(heights, radii) if z >= 5.3]
        k = len(edge) - 1
        rows = []
        for j, (z, r) in enumerate(edge):
            t = j / k
            w_ = .52 * sin(pi * min(1, t * .86 + .06)) ** .7 + (.18 if .55 < t < .72 else 0)
            side = 1 if s == 0 else -1
            g = gap(z)
            rows.append([at(z, r, side * (g - .04), .05), at(z, r, side * (g + w_ * .5), .13), at(z, r, side * (g + w_), .06)][::side])
        skin(rows, satin, lambda j, i: (i / 2, j / k), False)
        skin([[p * 1 + V((0, .04, 0)) for p in r[::-1]] for r in rows], satin, lambda j, i: (i / 2, j / k), False)
    pipe([at(4.30, 2.10, .52 + (tau - 1.04) * i / 30, 0) for i in range(31)], .09, satin, 6)
    for z in (4.75, 5.25):
        p = at(z, 1.95, .02, .12)
        rod(p, p + F * .1, .16, gold, 14, .03)
    # a pocket with a handkerchief, dry for now
    p = at(6.62, 2.2, .98, .12)
    d = V((sin(.98), -cos(.98), 0))
    u = Z.cross(d)
    for k, (x, h, t) in enumerate(((-.24, .42, -.16), (.22, .40, .14), (0, .56, 0))): slab(p + u * x + d * .03 * k, u, Z, d, [(-.30, -.12), (.30, -.12), (.27, h * .45), (t + .05, h), (t - .05, h), (-.27, h * .45)], .05, (ivory, ivory, yellow)[k], .015)
    box(p + d * .06 - Z * .10, (1.12, .10, .26), satin, .03, (u, d, Z))
    for s in (-1, 1):                                                   # shoulder pads
        ball((s * 2.16, 0, 7.52), (.98, 1.0, .62), sequin, 18, 9)
        for k in range(7): rod((s * (2.75 + .06 * (k % 2)), -.72 + .24 * k, 7.28), (s * (2.92 + .05 * (k % 2)), -.76 + .25 * k, 6.72), .06, gold, 5)
    part('LW_Jacket', 'root', O, 60)
    # the bow tie
    q = V((0, -2.32, 7.95))
    rod(q + Y * .1, q + Y * 1.1, .13, black, 8)
    for s in (-1, 1):
        rows = [[q + V((s * x, d * w_ * .5 - .05, h * w_)) for d, h in ((-.34, 0), (-.24, .8), (0, 1.0), (.24, .8), (.34, 0), (.24, -.8), (0, -1.0), (-.24, -.8))][::s] for x, w_ in ((.12, .20), (.42, .42), (.85, .62), (1.12, .64), (1.18, .52))]
        join(rows, yellow, 8, True, True)
        for x, z in ((.55, .15), (.86, -.22), (.95, .28), (.62, -.2)): ball(q + V((s * x, -.24, z)), (.10, .06, .10), pink, 8, 5)
    ball(q, (.26, .24, .27), pink, 12, 8)
    part('LW_BowTie', 'livewire_bow', q)
    space()


def tube_(p, d, pr, tile):
    """A sleeve whose sequins keep their size along the arm."""
    u, v, w = frame(d)
    n = 16
    rows = [[V(p) + w * h + (u * cos(tau * i / n) + v * sin(tau * i / n)) * r for i in range(n)] for h, r in pr]
    base = len(G.vs)
    G.vs.extend(sum(rows, []))
    for j in range(len(rows) - 1):
        lo, hi = tw(pr[j][0] / 2.4), tw(pr[j + 1][0] / 2.4)
        for i in range(n): face([base + j * n + i, base + j * n + (i + 1) % n, base + (j + 1) * n + (i + 1) % n, base + (j + 1) * n + i], tile, [(tw(q / 8 * .75), t) for q, t in ((i, lo), (i + 1, lo), (i + 1, hi), (i, hi))])


def sleeves():
    for s in 'LR':
        a, e, h = SHOULDER[s], ELBOW[s], HAND[s]
        d = (e - a).normalized()
        ball(a, (.68, .68, .62), sequin, 16, 9)
        tube_(a, d, [(0, .60), (UPPER * .5, .55), (UPPER, .50)], sequin)
        ball(e, .51, sequin, 14, 8)
        part('LW_Sleeve_' + s, 'livewire_arm_' + s, a)
        d = (h - e).normalized()
        L = (h - e).length
        tube_(e, d, [(0, .49), (L * .40, .54), (L * .72, .60), (L * .74, .64), (L * .80, .64), (L * .801, .4)], sequin)
        lat(e, d, [(L * .78, .47), (L * .96, .52), (L * .97, .42)], ivory, 16)
        u = frame(d)[0]
        ball(e + d * L * .88 + u * .52, .10, gold, 8, 6)
        part('LW_Forearm_' + s, 'livewire_fore_' + s, e)


def basis(along, flat):
    """Axes of a hand: across, the way the palm faces, and the way it points."""
    w = V(along).normalized()
    f = V(flat)
    f = (f - w * f.dot(w)).normalized()
    return f.cross(w), f, w


def gloves():
    # the right one presents the wheel, wide open
    s = 'R'
    h, d = HAND[s], V((-.62, -.10, .90))
    u, f, w = basis(d, FLAT[s])                                         # u points to the thumb side
    lat(h - w * .10, w, [(0, .40), (.05, .50), (.20, .50), (.26, .42)], glove, 16)
    ball(h + w * .68, (.64, .30, .66), glove, 18, 10, (u, f, w))
    for k, (x, l, a) in enumerate(((-.48, .78, -.34), (-.17, 1.0, -.10), (.16, 1.02, .10), (.46, .86, .32))):
        p = h + w * 1.02 + u * x
        g = (w * cos(a) + u * sin(a)).normalized()
        pipe([p, p + g * l * .5 + f * -.05, p + g * l + f * .05], [.215, .225, .20], glove, 10)
        ball(p + g * l + f * .05, .205, glove, 10, 6)
    p = h + w * .45 + u * .48
    g = (u * .86 + w * .55).normalized()
    pipe([p, p + g * .42, p + g * .80 + w * .12], [.24, .23, .19], glove, 10)
    ball(p + g * .80 + w * .12, .195, glove, 10, 6)
    for x in (-.22, 0, .22): rod(h + w * .42 + u * x - f * .27, h + w * .86 + u * x * 1.25 - f * .27, .035, black, 6)
    part('LW_Glove_R', 'livewire_hand_R', h)
    # the left one has the microphone
    s = 'L'
    h, axis = HAND[s], V((-.38, .10, 1)).normalized()
    d = V((-.25, -.55, .75)).normalized()
    c = h + d * .55
    lat(h - d * .10, d, [(0, .40), (.05, .50), (.20, .50), (.26, .42)], glove, 16)
    v = axis.cross(F).normalized()
    g = v.cross(axis)
    ball(c, (.50, .46, .56), glove, 16, 10, (v, g, axis))
    for k in range(4):
        q = c + axis * (-.42 + .28 * k)
        pipe([q + (v * cos(a) + g * sin(a)) * .46 for a in [radians(e) for e in range(-10, 231, 30)]], [.10, .16, .17, .17, .17, .17, .17, .15, .10], glove, 8)
    q = c + axis * .52 + g * -.30
    pipe([c + axis * .25 - v * .40, q - v * .26, q + v * .10], [.18, .18, .15], glove, 8)
    lat(c - axis * 1.35, axis, [(0, .12), (.05, .17), (1.0, .20), (2.1, .27), (2.2, .34), (2.32, .34)], violet, 18)
    for z in (.15, 2.02): lat(c + axis * (z - 1.35), axis, [(0, .24 + .05 * (z > 1)), (.08, .26 + .05 * (z > 1)), (.16, .24 + .05 * (z > 1))], gold, 18)
    m = c + axis * 1.36
    ball(m, .56, steel, 18, 11)
    ring(m, axis, .565, .06, gold, 20, 6)
    for a in range(4):
        t = pi * a / 4
        ring(m, (v * cos(t) + g * sin(t)), .562, .022, dark, 24, 4)
    part('LW_Glove_L', 'livewire_hand_L', h)


# ---------------------------------------------------------------- Riptide is the glamorous assistant

def plume(p, d, side, l, w_, tile):
    """One ostrich feather: d is the way it grows, its flat side looks to the front, and the tip falls over."""
    d = V(d).normalized()
    pts = [p + d * l * t + F * (.30 * l * max(0, t - .45) ** 2 * 3.2) + X * side * l * .16 * t * t - Z * l * .32 * max(0, t - .68) ** 1.6 * 2.2 for t in [k / 11 for k in range(12)]]
    shape = [.10, .34, .60, .80, .92, 1.0, 1.02, .98, .90, .76, .52, .10]
    n = 14
    pipe(pts, [w_ * q for q in shape], tile, n, up=F, flat=.30, mod=lambda i, a: 1 + .13 * sin(i * 2.7 + 9 * a) * (abs(cos(tau * a)) > .5))
    pipe([q + F * w_ * .30 * s for q, s in zip(pts[:-1], shape)], [.055] * 9 + [.04, .02], ivory, 5)


def feathers():
    base = GUN + V((0, 2.55, 1.35))
    looks = ((-66, 3.5, .74, plumeviolet), (-42, 4.3, .84, plumepink), (-20, 4.9, .88, plumewhite), (0, 5.3, .95, plumepink), (20, 4.9, .88, plumewhite), (42, 4.3, .84, plumepink), (66, 3.5, .74, plumeviolet))
    for k, (a, l, w_, m) in enumerate(looks):
        r = radians(a)
        d = V((sin(r), .14, cos(r)))
        plume(base + d * .35 + Y * (.10 * (k % 2)), d, sin(r), l, w_, m)
        if k in (1, 4, 6):
            n = {1: 'L', 4: 'M', 6: 'R'}[k]
            part('RT_Plumes_' + n, 'riptide_plumes_' + n, base, 60)
    # the clasp they are stuck in
    lat(base + V((0, -.02, -.15)), V((0, .1, 1)), [(0, 1.0), (.10, 1.12), (.42, .92), (.5, .7)], gold, 26)
    ball(base + V((0, -.95, .15)), (.32, .16, .38), violet, 14, 8)
    for s in (-1, 1): ball(base + V((s * .55, -.80, .10)), (.18, .12, .20), teal, 10, 6)
    part('RT_Clasp', 'riptide_gun', GUN)
    # a small crown between the eyes, lashes on the eyelids
    c = GUN + V((0, -1.30, 1.66))
    for k in range(5):
        x = (k - 2) * .30
        z = -.28 * (abs(x) / .6) ** 2 * .6
        h = (.62, .82, 1.15, .82, .62)[k]
        slab(c + V((x, 0, z + .1)), X, Z, F, [(-.17, 0), (.17, 0), (0, h)], .10, gold, .02)
        ball(c + V((x, 0, z + .1 + h)), .09, eyewhite, 8, 6)
    pipe([c + V((x, 0, .10 - .47 * x * x)) for x in [(-.85 + 1.7 * k / 8) for k in range(9)]], .10, gold, 6)
    ball(c + V((0, -.10, .32)), (.13, .08, .17), pink, 10, 6)
    for s in (-1, 1):
        d = X * s
        n = (d * .849 + F * .419 + Z * .31).normalized()
        U = Z.cross(n).normalized()
        W = n.cross(U).normalized()
        p = GUN + F * 1.337 + d * 1.361 + Z * .625
        a = -s * .316
        e, g = U * cos(a) - W * sin(a), U * sin(a) + W * cos(a)
        m = p + W * .455 + n * .191
        for t in (-.72, -.36, .0, .36, .72):
            q = m + e * .69 * t * 1.05 + n * .34 * sqrt(1 - t * t * .8) - g * .02
            o_ = (n * .85 + e * t * .9 + g * .30).normalized()
            pipe([q, q + o_ * .24 + g * .02, q + o_ * .42 + g * .20], [.055, .05, .012], black, 6)
    part('RT_Glamour', 'riptide_gun', GUN)


def sash_():
    """MISS FORTUNE, from the shoulder to the hip, like at every beauty contest."""
    n = 40
    row = []
    for k in range(n + 1):
        t = k / n
        a = radians(-158 + 146 * t)
        z = 8.35 - 4.15 * t - .25 * sin(pi * t)
        d = polar(a)
        r = 3.52 + .10 * sin(pi * t)
        row.append((RIP + d * r + Z * z, d))
    b = len(G.vs)
    h = .66
    for k, (p, d) in enumerate(row):
        w = (row[min(n, k + 1)][0] - row[max(0, k - 1)][0]).normalized()
        v = d.cross(w).normalized()
        if v.z < 0: v = -v
        G.vs.extend([p - v * h, p + d * .07, p + v * h, p - v * h - d * .05, p - d * .02, p + v * h - d * .05])
    for k in range(n):
        i, j = b + 6 * k, b + 6 * k + 6
        u0, u1 = .5 * k / n, .5 * (k + 1) / n
        for e, (lo, hi) in enumerate(((.378, .4375), (.4375, .497))):
            raw([i + e, j + e, j + e + 1, i + e + 1], [(u0, lo), (u1, lo), (u1, hi), (u0, hi)], True)
            face([i + 3 + e + 1, j + 3 + e + 1, j + 3 + e, i + 3 + e], pink)
        for e, q in ((2, 5), (3, 0)): face([i + e, j + e, j + q, i + q] if e == 2 else [i + 3, j + 3, j, i], gold)
    p, d = row[-1]                                                      # a rosette and two tails at the hip
    p = p + d * .12
    u = Z.cross(d)
    for r, m, o_ in ((.86, pink, 0), (.62, ivory, .10), (.36, gold, .2)):
        slab(p + d * o_, u, Z, d, [((r if k % 2 else r * .84) * cos(tau * k / 28), (r if k % 2 else r * .84) * sin(tau * k / 28)) for k in range(28)], .12, m, .02)
    for s, l in ((-1, 1.75), (1, 1.35)):
        q = p - d * .04 + u * s * .28 - Z * .4
        slab(q - Z * l / 2, u, Z, d, [(-.27, -l / 2), (0, -l / 2 + .26), (.27, -l / 2), (.22, l / 2), (-.22, l / 2)], .06, pink, .01)
    p, d = row[0]                                                       # it goes over the railing
    box(p + Z * .42 - d * .28, (.10, 1.26, .70), pink, .03, (d, Z.cross(d), Z))
    part('RT_Sash', 'root', O, 60)


# ---------------------------------------------------------------- on the ground

def props():
    # today's prize, on its own little pedestal
    p = V((-4.92, -2.75, 0))
    lat(p - Z * .25, Z, [(0, .78), (.40, .78), (.48, .68), (.48, .52)], navy, 24)
    lat(p, Z, [(.22, .52), (1.5, .52)], stripe, 24, False, rep=2)
    lat(p, Z, [(1.48, .56), (1.54, .74), (1.70, .74), (1.76, .66)], gold, 24)
    box(p + V((0, -.60, .92)), (1.16, .10, 1.16), gold, .03, radius=.1)
    picture(p + V((0, -.655, .92)), X, Z, 1.08, 1.08, prize)
    q = p + Z * 1.78
    box(q + Z * .42, (1.06, .62, .74), steel, .08, radius=.2)
    box(q + Z * .06, (1.12, .68, .12), black, .02, radius=.2)
    for y in (-.14, .14): box(q + V((0, y, .785)), (.78, .13, .04), dark, 0)
    for x, y, a in ((-.02, -.14, -4), (.03, .14, 6)):
        r = radians(a)
        box(q + V((x, y, .98)), (.64, .10, .60), toast, .03, (X * cos(r) + Z * sin(r), Y, Z * cos(r) - X * sin(r)), .14)
    box(q + V((.57, 0, .48)), (.10, .16, .12), black, .02)
    for x in (-.24, .24): ball(q + V((x, -.33, .52)), (.115, .05, .13), eyewhite, 12, 6); ball(q + V((x + .02, -.375, .51)), (.05, .03, .06), black, 8, 5)
    pipe([q + V((.20 * t, -.335, .26 - .09 * (1 - t * t))) for t in [-1 + k / 4 for k in range(9)]], .028, black, 5)
    # somebody already tried a fork
    a = q + V((-.20, -.14, .95))
    d = V((-.42, -.05, 1)).normalized()
    rod(a, a + d * .95, .035, steel, 6)
    pipe([a + d * .95, a + d * 1.0, a + d * 1.35], [.035, .05, .06], steel, 6)
    part('EF_Prize', 'root')
    # wet floor. Good
    p = V((4.85, -3.35, 0))
    for s in (-1, 1):
        n_ = V((0, s * .96, .28)).normalized()
        u = X * -s
        v = n_.cross(u)
        c = p + V((0, s * .30, 1.0))
        box(c, (1.24, 1.96, .07), yellow, .015, (u, v, n_), .12)
        picture(c + n_ * .04, u, v, 1.16, 1.16, wetfloor)
    box(p + V((0, 0, 1.96)), (.5, .16, .1), black, .02)
    part('EF_WetFloor', 'root')
    # the mat for contestants
    p = V((0, -4.0, 0))
    lat(p, Z, [(-.04, 1.75), (.035, 1.72), (.045, 1.66)], ivory, 36, False)
    sticker(p + Z * .046, Z, 3.34, 3.34, mat, True, up=Y)
    part('EF_Mat', 'root')


SIGN = V((-13.55, -1.9, 8.35))


def applause_sign():
    """Tells the audience what to do. It has two sides."""
    x, y, z = SIGN
    lat((x, y, -.25), Z, [(0, .72), (.42, .72), (.50, .62), (.50, .3)], navy, 20)
    rod((x, y, .2), (x, y, z - 1.6), .19, steel, 12)
    for h in (.5, z - 1.75): lat((x, y, h), Z, [(0, .26), (.05, .32), (.2, .32), (.25, .26)], gold, 14)
    part('EF_ApplausePost', 'root')
    box(SIGN, (2.95, .42, 2.95), gold, .06, radius=.35)
    picture(SIGN + F * .215, X, Z, 2.72, 2.72, applause_)
    picture(SIGN + Y * .215, -X, Z, 2.72, 2.72, scream)
    part('EF_Applause', 'applause', SIGN)
    for s in (-1, 1):
        for k in range(5): lamp(SIGN + V((s * 1.47, 0, -1.0 + .5 * k)), X * s, .13)
    for k in range(5): lamp(SIGN + V((-1.0 + .5 * k, 0, 1.47)), Z, .13)
    part('EF_ApplauseBulbs', 'applause', SIGN, bulbs='A')


# ---------------------------------------------------------------- lightning, only there for a moment

def bolts():
    """White lightning with a violet edge, in Livewire's own glowing paint."""
    rnd = random.Random(7)
    vs, fs, tone = [], [], []

    def tube(pts, rad, flip, colour_):
        n, base = 5, len(vs)
        u = None
        for k, p in enumerate(pts):
            w = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            if u is None: u, v, w = frame(w)
            else: v = w.cross(u).normalized(); u = v.cross(w)
            vs.extend([p + rad[k] * (u * cos(tau * j / n) + v * sin(tau * j / n)) for j in range(n)])
        for k in range(len(pts) - 1):
            for j in range(n):
                q = [base + k * n + j, base + k * n + (j + 1) % n, base + (k + 1) * n + (j + 1) % n, base + (k + 1) * n + j]
                fs.append(q[::-1] if flip else q)
                tone.append(colour_)

    def bolt_(a, b, r, k, jag):
        a, b = V(a), V(b)
        u, v, w = frame(b - a)
        pts, s = [a], 1
        for i in range(1, k):
            t = (i + rnd.uniform(-.2, .2)) / k
            ph = rnd.uniform(-.6, .6)
            pts.append(a.lerp(b, t) + (u * cos(ph) + v * sin(ph)) * s * jag * rnd.uniform(.6, 1.1))
            s = -s
        pts.append(b)
        rad = [r * (1 - .75 * (i / k) ** 1.5) for i in range(k + 1)]
        tube(pts, rad, False, 15)
        tube(pts, [q * 1.9 + .02 for q in rad], True, 16)
    for a in range(18, 360, 36):                                        # out into the sky. moves.py turns them in steps of 36, so none goes through the face
        l = rnd.uniform(3.2, 5.6)
        p = around(a, 9.0, -.6)
        bolt_(p, p + (around(a + rnd.uniform(-9, 9), 9.0 + l) - around(a, 9.0)) + F * rnd.uniform(.4, 3.0), .25, 6, .70)
    for a in range(5, 360, 45): bolt_(around(a, 6.2, -1.2), around(a + 33, 6.0, -1.3), .15, 6, .5)      # along the rim
    for a in (100, 172, 236, 318): bolt_(around(a, 6.6, -1.2), around(a + 20, 1.5, -1.3), .15, 7, .5)       # to the hub
    finish_zap('EF_FX_Zap', vs, fs, tone)
    vs, fs, tone = [], [], []                                           # the second piece, on its own bone
    for x in (-3.6, -1.2, 1.4, 3.9): bolt_(around(180 - x * 6, 8.9, -1.3), V((x * 1.6, -8.5 - abs(x), .2)), .27, 9, .90)      # and down to the wet ones
    finish_zap('EF_FX_ZapDown', vs, fs, tone)


def finish_zap(name, vs, fs, tone):
    me = bpy.data.meshes.new(name)
    me.from_pydata([p - C for p in vs], [], fs)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for t in tone for _ in range(4) for c in ((t % 5 + .5) / 5, (4 - t // 5 + .5) / 5)])
    me.materials.append(bpy.data.materials['M_Livewire_Glow'])
    me.polygons.foreach_set('use_smooth', [True] * len(fs))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = C
    PARTS[name] = (o, 'zap_down' if name.endswith('Down') else 'zap')


def build():
    globals().update(eel_=T['eel'], applause_=T['applause'])
    materials()
    borrow('water-cannon', RIPTIDE_PARTS, Matrix.Translation(RIP))
    borrow('lightning-tower', LIVEWIRE_PARTS, Matrix.Translation(LIVE))
    start()
    disc()
    eel_body()
    space(Matrix.Translation(HEAD) @ Matrix.Scale(BIG, 4) @ Matrix.Translation(-HEAD))
    eel_head()
    side_fins()
    toupee()
    space()
    marquee()
    frame_()
    jacket()
    sleeves()
    gloves()
    feathers()
    sash_()
    props()
    applause_sign()
    bolts()
