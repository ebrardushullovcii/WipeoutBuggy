"""The new parts: the slide, its posts, the ruler, the signs, the exit megaphone, Gurgle's long tongue and a few bits of swimming gear.
Runs inside build.py, with the helpers of the kit. Everything is made in world space, seen from the middle between the two squares."""
GX, KX = -SIDE, SIDE
INSIDE, SKIN = T['inside'], (T['purple'], T['lime'])


def flowing(rows, scale=5.):
    """Water with its own picture, which repeats every five metres, so the game can move it along the slide."""
    b = len(G.vs); n = len(rows[0]); G.vs.extend([p for r in rows for p in r]); run = 0.
    for j in range(len(rows) - 1):
        nxt = run + (rows[j + 1][n // 2] - rows[j][n // 2]).length
        for i in range(n - 1):
            G.fs.append([b + j * n + i, b + j * n + i + 1, b + (j + 1) * n + i + 1, b + (j + 1) * n + i]); G.sm.append(True); G.mi.append(1)
            G.uvs.extend([(i / (n - 1), run / scale), ((i + 1) / (n - 1), run / scale), ((i + 1) / (n - 1), nxt / scale), (i / (n - 1), nxt / scale)])
        run = nxt


def sheet(rows, m, uv=None, flip=False, smooth=True):
    b = len(G.vs); n = len(rows[0]); k = len(rows); G.vs.extend([V(p) for r in rows for p in r]); uv = uv or (lambda j, i: (i / (n - 1), j / (k - 1)))
    for j in range(k - 1):
        for i in range(n - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; q = q[::-1] if flip else q; face([b + a * n + c for a, c in q], m(j, i) if callable(m) else m, [uv(a, c) for a, c in q], smooth)


# ---------------------------------------------------------------- the slide
SEC = 4.4; LINE = SLIDE_LINE; N_ = round(LINE.length / .62); STOPS = [LINE.length * i / N_ for i in range(N_ + 1)]
ARC = [radians(-6 + 192 * i / 12) for i in range(13)]       # from the left rim, under the bottom, to the right rim
at_ = lambda s, a, r: (lambda q: q[0] + q[2] * R - q[1] * (r * cos(a)) - q[2] * (r * sin(a)))(LINE.at(s))
section = lambda s: int(s / SEC)
start()
for r, m, flip in ((R, lambda j, i: INSIDE, False), (R + WALL, lambda j, i: SKIN[section(STOPS[j] + .01) % 2], True)):
    sheet([[at_(s, a, r) for a in ARC] for s in STOPS], m, lambda j, i: (i / 12, (STOPS[j] / SEC) % 1 * .9 + .05 if j < N_ else .9), flip)
for a in (ARC[0], ARC[-1]):                                  # a fat soft rim, orange and cream like Kicker's crash barriers
    pipe([at_(s, a, R + WALL / 2) for s in STOPS], .17, orange, 7, colors=lambda i, j: cream if (j // 2) % 3 == 2 else orange)
for k in range(1, int(LINE.length / SEC) + 1):               # a gold flange with bolts where two pieces meet
    s = k * SEC
    if s > LINE.length - .8: break
    for a, b in ((-.11, .11),): sheet([[at_(s + d, q, R + h) for q in ARC] for d, h in ((a, WALL - .02), (a, .30), (b, .30), (b, WALL - .02))], gold, flip=True, smooth=False)
    for q, f in ((ARC[0], True), (ARC[-1], False)): b = len(G.vs); G.vs.extend([at_(s + d, q, R + h) for d, h in ((-.11, WALL - .02), (-.11, .30), (.11, .30), (.11, WALL - .02))]); face([b, b + 1, b + 2, b + 3][::-1 if f else 1], gold, smooth=False)
    for q in ARC[2:-2:2]: p = at_(s, q, R + .29); c, _, up, _ = LINE.at(s); bolt(p, p - (c + up * R), .085, steel)
# the water lies almost flat from wall to wall
wet = [[at_(s, radians(40), R - .01).lerp(at_(s, radians(140), R - .01), i / 8) + LINE.at(s)[2] * (.05 * sin(s * 2.1 + i * 1.7) * (0 < i < 8)) for i in range(9)] for s in STOPS]
flowing(wet, 5.)
FLUME = done('FD_Slide', O, 'FD_Base')
# the elbow behind Gurgle: every toilet has one, this one leads to the slide
TL = Line([(GX, 1.35, 3.2)] + TUBE, step=.42); neck = lambda s: .66 + .34 * min(1, max(0, s * TL.step - 2.15) / 1.5); start()      # slim where it leaves the bowl, below his seat
rows = []
for r, flip in ((R + .14, False), (R - .02, True)):
    q = [[TL.at(s * TL.step)[0] + TL.at(s * TL.step)[2] * R + r * neck(s) * (TL.at(s * TL.step)[1] * cos(tau * i / 24) + TL.at(s * TL.step)[2] * sin(tau * i / 24)) for i in range(25)] for s in range(len(TL.p))]
    sheet(q, porcelain if not flip else INSIDE, lambda j, i: (abs(i / 12 - 1), j / len(TL.p)), flip=not flip)
for s, m, w in ((2.1, gold, .13), (3.5, purple, .20), (5.0, gold, .13), (TL.length - .1, gold, .24)): p, u, v, w_ = TL.at(s); ring(p + v * R, w_, (R + .16) * neck(s / TL.step), w, m, 28, 8)
done('FD_Elbow', O, 'FD_Base')

# ---------------------------------------------------------------- the megaphone at the end: "And the next one, please!"
p, u, v, w = LINE.at(LINE.length); HD = (w + Z * .12).normalized(); HC = p + v * (R - .05); start()
prof = [(-1.05, R + .16), (-1.05, R + .42), (-.75, R + .46), (-.70, R + .30), (.1, R + .40), (.9, R + .64), (1.6, R + 1.00), (2.10, R + 1.36), (2.26, R + 1.42), (2.30, R + 1.27), (2.02, R + 1.08), (1.35, R + .66), (.6, R + .36), (-.4, R + .20), (-1.05, R + .16)]
lat(HC, HD, prof, orange, 40, False, colors=lambda i, j: navy if j < 3 else cream if j in (6, 7, 8) else rubber if j > 9 else orange)
hx = HD.cross(Z).normalized(); hz = hx.cross(HD)
for a in range(6): d = hx * cos(tau * a / 6) + hz * sin(tau * a / 6); bolt(HC - HD * .9 + d * (R + .45), d, .13, steel)
b = HC - hz * (R + .30) + HD * .25                           # its pistol grip hangs below, too big for any hand
pipe(catmull([b + HD * .1, b - hz * .55 - HD * .05, b - hz * 1.15 - HD * .32, b - hz * 1.55 - HD * .42], 3), [.34, .34, .33, .33, .32, .32, .31, .32, .33, .28], navy, 12, flat=.75)
pipe(catmull([b - hz * .30 + HD * .28, b - hz * .55 + HD * .75, b - hz * .95 + HD * .70, b - hz * 1.05 + HD * .10], 3), .085, orange, 7); ball(b - hz * .55 + HD * .36, (.16, .16, .24), red, 10, 6)
done('FD_Megaphone', HC - HD * 1.0, 'FD_Base')
# what comes out besides surfers
start(); rng = random.Random(5); n = 60; ragged = [1 + .30 * sin(i * tau * 9 / n) + .16 * sin(i * tau * 17 / n + 1) for i in range(n)]
for r0, r1, reach, turn in ((R + .30, 2.8, 4.0, 0), (R * .55, 1.8, 5.2, 5)):      # two crowns of water, one inside the other
    rows = []
    for t in (0, .22, .45, .66, .84, 1):
        rows.append([HC + (hx * cos(tau * i / n) + hz * sin(tau * i / n)) * ((r0 + (r1 - r0) * t ** 1.6) * (1 + .05 * sin(i * 1.9 + t * 9))) + HD * (1.1 + reach * t * ((1 - t * .55) + .55 * t * ragged[(i + turn) % n])) - Z * 1.1 * t * t for i in range(n + 1)])
    b = len(G.vs); flowing(rows[:5]); sheet(rows[4:], glove, lambda j, i: (.5, .3 + .3 * j))
    for k in range(len(G.uvs) - 4 * n * 5, len(G.uvs) - 4 * n): u_, v_ = G.uvs[k]; G.uvs[k] = (u_ * 4 % 1.0001, v_)
for i in range(46):
    a = rng.uniform(0, tau); t = rng.uniform(.75, 1.25); r_ = rng.uniform(.8, 3.5) * t; ball(HC + (hx * cos(a) + hz * sin(a)) * r_ + HD * (1.4 + 4.6 * t) - Z * 1.2 * t * t, rng.uniform(.07, .22), (mask, glove, inside)[i % 3], 7, 5)
done('FD_FX_Splash', HC, 'FD_Megaphone')

# ---------------------------------------------------------------- posts and the ruler
start()
def under(s): return at_(s, pi / 2, R + WALL)
def nearest(x, y, lo=0., hi=1e9): return min((s for s in STOPS if lo <= s <= hi), key=lambda s: hypot(LINE.at(s)[0].x - x, LINE.at(s)[0].y - y))
def cradle(s, m=steel):
    """a steel hand that holds the trough from below"""
    c, u, v, w = LINE.at(s); pipe([at_(s, radians(a), R + WALL + .13) for a in range(22, 159, 17)], .13, m, 8); return at_(s, pi / 2, R + WALL + .13)
def post(x, y, s, r=.27, deep=1.4):
    top = cradle(s); foot = V((x, y, -deep)); k = V((x, y, max(1, top.z - 1.5)))
    rod(foot, k, r, cream, 16, .02); pipe(catmull([k - Z * .1, k + Z * .55, top], 3), [r] * 7, steel, 12)
    rod(V((x, y, -deep)), V((x, y, .30)), r + .26, navy, 16, .06); rod(V((x, y, .28)), V((x, y, .42)), r + .16, gold, 16, .04)
    for a in range(6): bolt((x + (r + .26) * cos(tau * a / 6), y + (r + .26) * sin(tau * a / 6), .12), (cos(tau * a / 6), sin(tau * a / 6), 0), .07, steel)
    z = 1.0                                                  # barber's stripes: purple, then lime
    n = 0
    while z < k.z - .7: rod((x, y, z), (x, y, z + .42), r + .02, (purple, lime)[n % 2], 16); z += 1.35; n += 1
    ring((x, y, k.z - .05), Z, r + .05, .09, gold, 18, 6)
POSTS = []
for x, y, lo, hi in ((-3.3, 6.75, 0, 12), (2.3, 6.75, 4, 18), (15.0, 6.15, 18, 28), (-13.62, 3.5, 50, 58)): s = nearest(x, y, lo, hi); POSTS.append((x, y, under(s).z - .5)); post(x, y, s)
RX, RY = 1.72, 1.50; RW, RH = 2.0, 26.35                      # the ruler is the mast
rod((RX, RY + .55, -1.4), (RX, RY + .55, 24.6), .30, steel, 16, .02)
for lo, hi in ((36, 46), (70, 78)):                 # arms from the mast to the second floor and to the lip
    s = nearest(RX if lo < 60 else -1.7, RY + 2 if lo < 60 else -4.2, lo, hi); q = cradle(s); a = V((RX, RY + .55, q.z - 1.3)); pipe(catmull([a, a.lerp(q, .45) - Z * .10, q], 4), [.24] * 9, steel, 12); ball(a, .40, navy, 14, 8)
done('FD_Posts', O, 'FD_Base')
start()
slab((RX, RY, RH / 2 + .02), X, Z, F, [(x, z) for x, z in rect(RW, RH, .55, 5)], .34, wood, .05)
slab((RX, RY - .03, RH / 2 + .02), X, Z, F, [(x, z) for x, z in rect(RW - .2, RH - .2, .47, 5)], .34, yellow, .04)
fy, by = RY - .215, RY + .185
for k in range(5):
    z0, z1 = 5. * k + (.25 if not k else 0), 5. * (k + 1); g = lambda y, s: [(RX - .84 * s, y, z0), (RX + .84 * s, y, z0), (RX + .84 * s, y, z1), (RX - .84 * s, y, z1)]
    for y, s in ((fy, 1), (by, -1)):
        i = len(G.vs); G.vs.extend([V(q) for q in g(y, s)]); lo = .05 if not k else 0; face([i, i + 1, i + 2, i + 3], T['ruler'], [(0, lo), (1, lo), (1, 1), (0, 1)], False)
    for d, y in ((F, fy - .012), (Y, by + .012)): sticker((RX + (.34 if d is F else -.34), y, z1 - .72 if k < 4 else z1 - .80), d, .92, 1.0, numbers, sub=CELL(k))
rod((RX, RY - .6, .16), (RX, RY + 1.0, .16), .62, navy, 18, .1); box((RX, RY + .2, .30), (2.7, 1.9, .62), navy, .08, radius=.2); box((RX, RY + .2, .62), (2.75, 1.95, .10), gold, .03, radius=.22)
done('FD_Ruler', O, 'FD_Base')
# how tall you are, and how tall you must be
start(); yy = RY - .34; box((RX - 1.95, yy, 1.86), (2.3, .18, 1.10), wood, .03); sticker((RX - 2.02, yy - .10, 1.86), F, 2.02, 1.0, you); slab((RX - .50, yy, 1.86), X, Z, F, [(.50, 0), (-.28, .52), (-.28, -.52)], .16, red, .02)
SG = V((RX + 3.35, RY - .42, 21.9)); SW, SH_ = 5.4, 3.3
slab(SG, X, Z, F, rect(SW, SH_, .30, 4), .30, navy, .05); sticker(SG + F * .165, F, SW - .16, SH_ - .16, tall); sticker(SG - F * .165, Y, SW - .16, SH_ - .16, tall)
for z in (-1.0, 1.0): box(SG + V((-3.0, .28, z)), (3.4, .22, .24), steel, .04)
n = 22                                                       # light bulbs all round, like at a fair
for i in range(n):
    t = i / n * 2 * (SW + SH_); e = [(-SW / 2 + t, SH_ / 2), (SW / 2, SH_ / 2 - (t - SW)), (SW / 2 - (t - SW - SH_), -SH_ / 2), (-SW / 2, -SH_ / 2 + (t - 2 * SW - SH_))][0 if t < SW else 1 if t < SW + SH_ else 2 if t < 2 * SW + SH_ else 3]
    ball(SG + V((e[0], -.12, e[1])), .15, yellow, 8, 6)
done('FD_Sign', O, 'FD_Base')
# Gurgle lent his glove: it points at the 25
start(); hx_ = RX + 1.15; c = V((hx_ + 1.35, RY - .30, 25.0)); rod(c + X * 2.7, c + X * 1.85, .62, purple, 22, .10); ring(c + X * 1.9, X, .60, .14, gold, 22, 7); ring(c + X * 2.62, X, .60, .14, gold, 22, 7); rod(c + X * 1.95, c + X * 1.2, .44, glove, 16, .05)
soft([(c + V((.75, 0, 0)), (.72, .40, .62)), (c + V((.35, 0, .30)), c + V((-1.02, -.02, .30)), .25, .21), (c + V((.42, -.10, -.02)), c + V((-.02, -.30, -.05)), .25, .24), (c + V((.42, -.10, -.36)), c + V((.05, -.30, -.36)), .23, .22), (c + V((.62, -.05, -.55)), c + V((.30, -.28, -.60)), .20, .18),
      (c + V((.95, -.12, .45)), c + V((.45, -.40, .78)), .23, .19)], glove, .085, 3)
for z in (-.18, .05, .28): pipe([c + V((1.10, -.405, z)), c + V((.78, -.43, z * 1.05))], .035, navy, 5)
rod(c + V((2.9, .05, 0)), V((RX + .9, RY + .1, 25.0)) + X * 2.2, .16, steel, 10); pipe([c + V((2.7, .30, 0)), c + V((2.7, .62, -.1)), c + V((0, .62, -.3)), V((RX, RY + .4, 24.4))], .15, steel, 10)
done('FD_Glove', c + X * 2.4, 'FD_Base')

# ---------------------------------------------------------------- the way in: his tongue is the carpet
start(); TG = Line(TONGUE[1:], step=.2); m_ = len(TG.p); W_ = lambda j: (1.30 + .22 * sin(pi * j / (m_ - 1))) * sqrt(1 - max(0, 1 - (j * TG.step + .07) / 1.25) ** 2)      # a round tip
def tong(j, i, lift):
    a = -1 + 2 * i / 12; p, u, v, w = TG.p[j], X, TG.v[j], TG.w[j]; return p + u * (a * W_(j)) + v * (lift * (1 - .8 * a ** 8) + .16 * a * a - .13 * exp(-(a / .13) ** 2) * (lift > 0))
sheet([[tong(j, i, .13) for i in range(13)] for j in range(m_)], T['tongue'], lambda j, i: (i / 12, j / m_)); sheet([[tong(j, i, -.17) for i in range(13)] for j in range(m_)], T['tongue'], lambda j, i: (.1 + .3 * i / 12, j / m_), flip=True)
for i in (0, 12): sheet([[tong(j, i, .13), tong(j, i, -.17)] for j in range(m_)], T['tongue'], lambda j, k: (.2 + .1 * k, j / m_), flip=i == 0)
sheet([[tong(0, i, .13) for i in range(13)], [tong(0, i, -.17) for i in range(13)]], T['tongue'], lambda j, i: (.2 + .02 * i, .2 + .1 * j), flip=True)
TP = V((GX, -4.3, 7.2)); done('FD_Tongue', TP, 'FD_Base')
flowing([[tong(j, 6, .0) + X * (1.02 * W_(j) / 1.4 * (k / 6 - .5) * 2) + TG.v[j] * (.17 + .05 * sin(j * 1.05 + k * 1.3) + .10 * abs(k / 3 - 1) ** 2) for k in range(7)] for j in range(m_)]); done('FD_FX_TongueWater', TP, 'FD_Tongue')      # only while he sucks
# he is posh, so the queue gets golden posts and velvet ropes
start(); QP = [(s * 2.35, y) for s in (-1, 1) for y in (-7.9, -5.7)]
for x, y in QP: q = V((GX + x, y, 0)); lat(q, Z, [(-.3, .42), (.05, .42), (.12, .36), (.18, .12), (1.25, .09), (1.30, .15), (1.38, .15), (1.42, .09)], gold, 16); ball(q + Z * 1.55, .19, gold, 12, 7)
for s in (-1, 1): pipe(catmull([(GX + s * 2.35, -7.9, 1.3), (GX + s * 2.42, -7.4, .92), (GX + s * 2.45, -6.8, .78), (GX + s * 2.42, -6.2, .92), (GX + s * 2.35, -5.7, 1.3)], 3), .13, velvet, 9)
q = V((GX - 4.35, -4.55, 0)); sd = V((.18, -1, 0)).normalized(); su = V((-sd.y, sd.x, 0))
for k in (-1, 1): rod(q + su * k * 1.55 - Z * .8, q + su * k * 1.55 + Z * 3.5, .12, gold, 12, .02); ball(q + su * k * 1.55 + Z * 3.62, .20, gold, 10, 6)
sticker_c = q + Z * 2.35; slab(sticker_c, su, Z, sd, rect(2.9, 2.3, .18, 3), .20, navy, .04); sticker(sticker_c + sd * .112, sd, 2.80, 2.20, toilet); sticker(sticker_c - sd * .112, -sd, 2.80, 2.20, toilet)
done('FD_Queue', O, 'FD_Base')

# ---------------------------------------------------------------- swimming gear for Kicker and the kid, and the rope she pulls
def armband(s):
    n = 'L' if s > 0 else 'R'; S_, E_, _ = KP['KK_' + n]; S_, E_ = S_ + X * KX, E_ + X * KX; u = (E_ - S_).normalized(); c = S_.lerp(E_, .52); start()
    a, b, _ = frame(u); m = 9; prof = [(1.0 * -cos(pi * k / m) * .52, .60 + .42 * sin(pi * k / m) ** .6) for k in range(m + 1)]
    lat(c, u, prof, floaty, 26, False, rep=1); q = c + (F * .8 + Z * .5 + X * s * .2).normalized() * .98; rod(q, q + (F * .8 + Z * .5).normalized() * .24, .09, glove, 8, .02)
    done('FD_Armband_' + n, S_, 'KK_UpArm_' + n)
armband(1); armband(-1)
start(); H = V((KX, -1.98, 11.28)); k_ = KID['KS']; c0 = KID['KID0']; warp = lambda p: V((KX, 0, 0)) + c0 + KID['KSH'] + (V(p) - c0) * k_       # the kid is built small and then enlarged
KH = KID['KH']; e = lambda x, y, z: warp(KH + V((x, y, z)))
pipe([e(.44 * cos(a) - .0, -.53 + .30 * abs(cos(a)) ** 2 - .02, .12 + .29 * sin(a)) for a in [tau * i / 26 for i in range(26)]], .115, orange, 8, True)
pipe([e(.545 * sin(a), .02 - .53 * cos(a), .13 + .02 * cos(a)) for a in [radians(55 + 250 * i / 18) for i in range(19)]], .06, navy, 6)
pipe(catmull([e(-.30, -.60, -.34), e(-.50, -.60, -.36), e(-.68, -.44, -.18), e(-.72, -.20, .25), e(-.70, -.10, .70), e(-.70, -.12, .98)], 4), .125, lime, 10, colors=lambda i, j: orange if j > 16 else lime); ball(e(-.30, -.62, -.34), (.16, .12, .13), navy, 10, 6)
done('FD_Snorkel', V((KX, 0, 0)) + KID['HEADPIVOT'], 'KK_Kid_Head')
# the rope from her hand to his flush lever. Its own Z runs along it, its own -Y hangs down
RA = V(ROPE_A); RB = V(ROPE_B); L0 = (RB - RA).length; start(); n = 22; pts = [V((0, -1.25 * 4 * t * (1 - t), L0 * t)) for t in [i / n for i in range(n + 1)]]
pipe(pts, .115, orange, 8, colors=lambda i, j: cream if (i // 2 + j) % 4 == 3 else orange); ring((0, 0, L0), X, .24, .07, red, 14, 6); lat((0, 0, 0), Z, [(-.55, .17), (-.45, .22), (.45, .22), (.55, .15)], navy, 14)
o = done('FD_Rope', O, 'FD_Base'); o['length'] = L0

# every rider gets a swimming ring. One mesh, eight times
start(); ring(O, Z, .50, .215, floaty, 24, 8, rep=1); rod((.50, .36, .14), (.52, .40, .30), .05, glove, 8, .01)
o = done('FD_Ring_1', O, 'FD_Base'); RINGS = o.data; RINGS.name = 'FD_Ring'

# ---------------------------------------------------------------- collision: simple shapes, never drawn
def block(name, pts): hull([V(p) for p in pts], name, 'FD_Base')
def hull(pts, name, parent):
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=bm.verts); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); start(); G.vs = [v.co.copy() for v in bm.verts]
    for f in bm.faces: face([v.index for v in f.verts], teal, smooth=False)
    bm.free(); done(name, O, parent)['collision'] = 'convex'
drum = lambda x, y, r, z0, z1, n=12: [(x + r * cos(tau * i / n), y + r * sin(tau * i / n), z) for i in range(n) for z in (z0, z1)]
block('FD_Col_Gurgle', drum(GX, 0, 3.6, -.4, 14.))
block('FD_Col_Tongue', [(GX + s * 1.6, y, z) for s in (-1, 1) for y, z in ((-8.05, -.4), (-8.05, .3), (-6.3, .8), (-5.4, 3.4), (-4.9, 7.2), (-3.0, 7.2), (-3.0, -.4))])
block('FD_Col_Elbow', [(x, y, z) for x, y in ((GX - 1.8, 3.0), (GX - 1.8, 6.6), (GX - .8, 8.4), (-6.6, 8.7), (-6.6, 5.0), (GX + 1.8, 3.0)) for z in (3.3, 8.3)])
block('FD_Col_Ruler', [(RX + x, RY + y, z) for x in (-1.35, 1.35) for y in (-.75, 1.15) for z in (-.4, .62)] + [(RX + x, RY + y, 26.4) for x in (-1, 1) for y in (-.2, .85)])
for i, (x, y, top) in enumerate(POSTS): block('FD_Col_Post_%d' % (i + 1), drum(x, y, .55, -1.4, top, 8))
# the trough itself is hollow, so it needs its own mesh. Leave it out if nobody can get up there
start(); few = [LINE.length * i / 44 for i in range(45)]; side = [ARC[0] + (ARC[-1] - ARC[0]) * i / 6 for i in range(7)]; rows = [[at_(s, a, R) for a in side] + [at_(s, a, R + .3) for a in side[::-1]] for s in few]
rows = [r + [r[0]] for r in rows]; sheet(rows, teal, flip=False); m_ = len(rows[0])
for r, f in ((rows[0], True), (rows[-1], False)):
    b = len(G.vs); G.vs.extend(r[:-1])
    for i in range(6): q = [b + i, b + i + 1, b + 12 - i, b + 13 - i]; face(q[::-1] if f else q, teal, smooth=False)
done('FD_Col_Slide', O, 'FD_Base')['collision'] = 'mesh'
