"""Sublet himself, and the beach hut that is much too small. Runs inside build.py."""
from joints import *

empty('HC_Root')
empty('HC_Frame', BODY, 'HC_Root')                              # carries body and house, goes up and down with his knees
UP = V((0, 0, 1))


def rim(az):
    """Height angle of the shell's edge: it dips below the mouth."""
    a = atan2(sin(az), cos(az))
    return radians(-4) - radians(40) * exp(-(a / radians(52)) ** 4)


def skin(az, el, grow=0.):
    """The body: a flat ball with fuller shoulders. az 0 is the front."""
    e = .86
    f = lambda q: copysign(abs(q) ** e, q)
    x, y, z = f(sin(az)) * f(cos(el)), -f(cos(az)) * f(cos(el)), f(sin(el))
    return BODY + V((x * (RADII[0] + grow), y * (RADII[1] + grow), z * (RADII[2] + grow)))


# ---- body -----------------------------------------------------------------------------------------------------------------
N = 44
AZ = [tau * i / N for i in range(N)]
rows = [[skin(a, radians(-88) + (rim(a) - radians(-88)) * j / 7) for a in AZ] for j in range(8)]
join(rows, belly, N, cap=False, rv=1)
G.vs.append(skin(0, -pi / 2))
rows = [[skin(a, rim(a) + (radians(88) - rim(a)) * j / 13, .06 * min(1, j)) for a in AZ] for j in range(14)]
join(rows, shell, N, cap=False)
pipe([skin(a, rim(a), .02) for a in AZ], .17, shelldark, 8, closed=True)
top = Skin()
for x, y, r in ((-2.5, -.9, .33), (2.55, -.5, .30), (-2.65, .5, .22), (2.5, 1.0, .36), (-2.2, 1.9, .30), (1.7, 2.6, .30), (-.9, 3.0, .34), (.5, 2.85, .2), (2.2, -1.6, .20), (-2.1, -1.75, .22), (-.55, -2.35, .13), (.72, -2.2, .15), (2.8, .3, .17)): top.spot((x, y, 7.6), r, cream, UP)
for x, z, r in ((-2.62, 6.75, .17), (2.5, 6.95, .20), (-2.25, 7.12, .12), (2.72, 6.55, .11)): top.spot((x, -2.6, z), r, cream, V((x * .4, -1, .3)))
done('HC_Body', BODY, 'HC_Frame')
for a in (58, 80, 104, 128):                                    # the teeth along the edge of a crab's shell
    for s in (1, -1):
        p = skin(radians(a * s), rim(radians(a * s)) + .10, .02)
        d = (p - BODY); d.z = .9; d.normalize()
        lat(p - d * .12, d, [(0, .30), (.18, .27), (.40, .15), (.50, .04)], cream, 9)
done('HC_Spikes', BODY, 'HC_Body')


# ---- mouths, laid on the front of the body ----------------------------------------------------------------------------------
def body_front():
    """The front of the body again, only to lay things on."""
    n = len(G.vs)
    join([[skin(-pi / 2 + pi * i / 60, radians(-60) + radians(120) * j / 40, .06) for i in range(61)] for j in range(41)], shell, 61, cap=False, wrap=False)
    s = Skin()
    start()
    return s


FRONT = body_front()
on_face = lambda x, z, off: (lambda h: h[0] + h[1] * off)(FRONT.hit((x, -3, z), F))


def lips(up, lo, w, r=.10, k=14, m=shelldark):
    xs = [-w * cos(pi * i / k) for i in range(k + 1)]
    pts = [on_face(x, up(x), .05) for x in xs] + [on_face(x, lo(x), .05) for x in xs[::-1][1:-1]]
    pipe(pts, r, m, 8, closed=True)


def fill(up, lo, w, m, off, nx=16, ny=5, x0=None):
    x0 = -w if x0 is None else x0
    b = len(G.vs)
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (w - x0) * i / nx
            G.vs.append(on_face(x, lo(x) + (up(x) - lo(x)) * j / ny, off(x, j / ny) if callable(off) else off))
    for j in range(ny):
        for i in range(nx):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            face([b + a * (nx + 1) + c for a, c in q], m, [(c / nx, a / ny) for a, c in q])


def teeth(up, w, tall, n, gold=None, gap=.035):
    """A row of big square teeth that hangs from the upper lip."""
    for i in range(n):
        a, b = -w + 2 * w * i / n + gap / 2, -w + 2 * w * (i + 1) / n - gap / 2
        t = lambda x, a=a, b=b: up(x) - .02 - tall(x) * (1 - .22 * (2 * (x - a) / (b - a) - 1) ** 4)
        fill(lambda x: up(x) - .02, t, b, brass if i == gold else white, lambda x, v, a=a, b=b: .06 + .10 * sqrt(max(0, 1 - (2 * (x - a) / (b - a) - 1) ** 6)) * (1 - .55 * abs(2 * v - 1) ** 4), 6, 4, a)


GW, GZ = 1.62, 5.92
g_up = lambda x: GZ + .02 + .50 * (x / GW) ** 2
g_lo = lambda x: GZ - .74 + 1.26 * (x / GW) ** 2 - .0 * x
fill(g_up, g_lo, GW, mouth, .03, 20, 5)
teeth(lambda x: g_up(x), 1.36, lambda x: .36 - .16 * (x / 1.36) ** 2, 8, gold=5)
tl = lambda x: max(g_lo(x) + .04, GZ - .66 + .4 * (x / .8) ** 2)
fill(lambda x: GZ - .30 - .28 * (x / .82) ** 2, tl, .80, tongue, lambda x, v: .05 + .10 * sin(pi * v) * cos(x / .8 * pi / 2), 12, 4)
lips(g_up, g_lo, GW)
MOUTH = V((0, -3.0, 5.85))
done('HC_Mouth', MOUTH, 'HC_Body')

w_up, w_lo = (lambda x: 5.98 + .62 * sqrt(max(0, 1 - (x / 1.02) ** 2))), (lambda x: 5.72 - .66 * sqrt(max(0, 1 - (x / 1.02) ** 2)))
fill(w_up, w_lo, 1.0, mouth, .03, 16, 6)
teeth(w_up, .74, lambda x: .30 - .10 * (x / .74) ** 2, 4, gold=2)
fill(lambda x: 5.52 - .3 * (x / .7) ** 2, lambda x: w_lo(x) + .05, .66, tongue, lambda x, v: .05 + .12 * sin(pi * v) * cos(x / .66 * pi / 2), 10, 4)
lips(w_up, w_lo, 1.0)
done('HC_Mouth_Wow', MOUTH, 'HC_Body')

for r, dz in ((.17, .09), (.17, -.09)): pipe([on_face(x, 5.78 + dz * (1 - (x / .5) ** 2) + .05 * sin(x * 9), .10) for x in [-.46 + .92 * i / 10 for i in range(11)]], [r * (.35 + .65 * sqrt(max(0, 1 - ((i - 5) / 5.4) ** 2))) for i in range(11)], shelldark, 8)
for x in (-.62, .62): pipe([on_face(x * (1 + .1 * k), 5.78 + .11 * (k - 1), .03) for k in range(3)], [.02, .045, .02], shelldark, 6)
done('HC_Mouth_Breath', MOUTH, 'HC_Body')

for s, n in ((1, 'L'), (-1, 'R')):                              # cheeks: they swell when he holds his breath
    p, d = FRONT.hit((s * 1.98, -3, 6.05), V((s * .55, -1, .1)))
    u, v, w = frame(d)
    ball(p - d * .30, (.66, .60, .62), shell, 16, 9, ax=(u, v, w))
    Skin().spot(p + d * .3, .30, pink, d, off=.01, rise=.02)
    done('HC_Cheek_' + n, p - d * .25, 'HC_Body')

# ---- collar and a tiny tie ----------------------------------------------------------------------------------------------------
TIE = V((0, -2.62, 5.02))
for s in (1, -1): slab(TIE + V((s * .36, -.10, .06)), X, (UP * .92 + Y * -.38).normalized(), (F * .92 - UP * .38).normalized(), [(-.36 * s, .16), (.40 * s, .24), (.30 * s, -.14), (-.10 * s, -.24)][::s], .09, white, .02)
done('HC_Collar', TIE, 'HC_Body')
slab(TIE + V((0, -.20, -.02)), X, UP, F, [(-.17, .15), (-.11, -.14), (.11, -.14), (.17, .15)], .17, mintdark, .04)
slab(TIE + V((0, -.21, -.40)), X, UP, F, [(-.10, .30), (-.24, -.10), (0, -.30), (.24, -.10), (.10, .30)], .09, mint, .03, side=mintdark)
for z, x in ((-.24, 0), (-.40, .08), (-.40, -.09), (-.54, 0)): sticker(TIE + V((x, -.262, z)), F, .08, .08, navy, round_=True)
done('HC_Tie', TIE + V((0, -.15, .1)), 'HC_Body')

# ---- number plate and doorbell --------------------------------------------------------------------------------------------------
box((0, -2.62, 8.02), (1.62, .12, 1.36), navy, .03)
sticker((0, -2.69, 8.02), F, 1.56, 1.30, plate, k=.08)
for s in (1, -1): rod((s * .5, -2.60, 7.5), (s * .5, -2.35, 7.0), .07, brass, 8)
done('HC_Plate', (0, -2.6, 7.4), 'HC_Body')
BELL = V((-2.42, -1.95, 7.62))
b_d = V((-.42, -.86, .30)).normalized()
rod(BELL + V((.1, .2, -.9)), BELL + b_d * -.05, .10, mintdark, 8)
lat(BELL - b_d * .06, b_d, [(0, .44), (.05, .47), (.12, .44), (.13, .36)], mint, 20)
lat(BELL + b_d * .06, b_d, [(0, .32), (.10, .30), (.17, .20), (.20, .17)], brass, 18)
lat(BELL + b_d * .24, b_d, [(0, .14), (.07, .13), (.12, .06)], red, 12)
done('HC_Doorbell', BELL, 'HC_Body')


# ---- eyes on stalks ---------------------------------------------------------------------------------------------------------------
for n, s in SIDE.items():
    a, e = STALK[n], EYE[n]
    pts = curve(a - V((0, 0, .25)), a + V((s * .02, -.10, 1.2)), e + V((-s * .10, .35, -2.4)), e - V((0, -.10, .75)), 12)
    pipe(pts, smooth1([.60, .50, .44, .42, .42, .44, .50], 2), shell, 14, colors=lambda i, j: cream if j in (4, 7, 10) else shell)
    ring(a + V((0, -.02, .10)), pts[2] - pts[0], .54, .13, shelldark, 18, 6)
    lat(e - V((0, -.08, 1.12)), V((0, -.08, 1)), [(0, .46), (.12, .66), (.30, .74), (.42, .70)], shelldark, 18)
    done('HC_Stalk_' + n, a, 'HC_Body')
    look = V((-s * .12, -1, .02)).normalized()
    ball(e, EYE_R, white, 26, 15, ax=frame(look))
    eye_cap(e, look, EYE_R + .015, 35, iris, 28, 5)
    eye_cap(e, look, EYE_R + .035, 18, black, 22, 4)
    eye_cap(e, V((-.24, -1, .30)), EYE_R + .055, 7.5, white, 14, 2)
    eye_cap(e, V((.17, -1, -.17)), EYE_R + .05, 3.4, white, 10, 1)
    done('HC_Eye_' + n, e, 'HC_Stalk_' + n)
    t = radians(134)
    cup(e, V((0, -cos(t), sin(t))), EYE_R + .10, shell, 0, 89, .06, 26, 6)
    ring(e, V((0, -cos(t), sin(t))), EYE_R + .06, .075, shelldark, 28, 6)
    Skin().spot(e + V((s * .5, .2, 1.1)), .20, cream, V((s * .4, 0, 1)))
    done('HC_Lid_' + n, e, 'HC_Stalk_' + n)
    pipe(catmull([e + V((x * s, -.62 + .10 * abs(x), 1.38 + dz)) for x, dz in ((-.62, -.10), (-.2, .10), (.25, .12), (.72, -.12))], 3), smooth1([.07, .15, .15, .05], 3), navy, 8, flat=.7, up=F)
    done('HC_Brow_' + n, e + V((0, -.6, 1.4)), 'HC_Stalk_' + n)

# ---- six legs with two joints each ---------------------------------------------------------------------------------------------------
for leg in LEGS:
    s = SIDE[leg[0]]
    h, foot = HIP[leg], STAND[leg] + V((0, 0, ANKLE))
    k = ik(h, foot, THIGH, SHIN, h + POLE(leg))
    side = (k - h).cross(foot - h).normalized()                 # across the leg
    out = side.cross((k - h).normalized()) * (1 if (side.cross((k - h).normalized())).z > 0 else -1)
    pts = [h.lerp(k, t) + out * .22 * sin(pi * t) for t in [i / 9 for i in range(10)]]
    pipe(pts, [.42, .56, .66, .70, .70, .67, .62, .56, .50, .42], shell, 12, flat=.74, up=side)
    ball(h, .52, shelldark, 14, 8)
    sk = Skin()
    for t, dx, r in ((.34, -.10, .17), (.55, .14, .21), (.76, -.06, .13)): sk.spot(h.lerp(k, t) + out * .7 + side * dx, r, cream, (out + V((0, -.35, 0))).normalized())
    done('HC_Thigh_' + leg, h, 'HC_Body')
    d = (foot - k).normalized()
    bow = side.cross(d)
    if bow.x * s < 0: bow = -bow
    pts = [k.lerp(foot, t) + bow * .30 * sin(pi * t) for t in [i / 9 for i in range(10)]]
    pipe(pts, [.44, .56, .58, .55, .50, .45, .41, .37, .34, .31], shell, 12, flat=.80, up=side, colors=lambda i, j: cream if j in (6, 8) else shell)
    ball(k, .55, shelldark, 14, 8)
    for t in (.16, .30, .44): p = k.lerp(foot, t) + bow * (.30 * sin(pi * t) + .50 - t * .22); lat(p, bow - d * .25, [(0, .17), (.14, .12), (.27, .02)], cream, 7)
    done('HC_Shin_' + leg, k, 'HC_Thigh_' + leg)
    ball(foot, .36, shelldark, 12, 7)
    lat(foot, V((s * .02, 0, -1)), [(0, .30), (.16, .36), (.34, .35), (.56, .26), (.70, .15), (.755, .05)], cream, 12, colors=lambda i, j: shell if j < 2 else cream)
    done('HC_Foot_' + leg, foot, 'HC_Shin_' + leg)


# ---- claws ---------------------------------------------------------------------------------------------------------------------------
def aim(p, up, front):
    """A frame at p: local Z along up, local -Y towards front."""
    w = V(up).normalized()
    y = -(V(front) - w * V(front).dot(w)).normalized()
    return Matrix.Translation(p) @ Matrix((y.cross(w), y, w)).transposed().to_4x4()


def tipped(z0, m=shell): return lambda p, n: cream if p.z > z0 else m


ARMS = {}
CLAW_M = {'L': aim(WRIST['L'], (-.10, -.16, 1), (-.10, -1, -.1)) @ Matrix.Scale(1.2, 4), 'R': aim(WRIST['R'], (.06, -.42, 1), (.12, -1, .1))}
for n, s in SIDE.items():
    big = n == 'L'
    a, w = SHOULDER[n], WRIST[n]
    e = ik(a, w, *ARM[n], a + ELBOW_POLE[n])
    ARMS[n] = (a, e, w)
    r = .62 if big else .40
    side = (e - a).cross(w - a).normalized()
    pipe([a.lerp(e, t) for t in [i / 7 for i in range(8)]], [r * q for q in (.80, .95, 1.06, 1.1, 1.08, 1.0, .9, .74)], shell, 12, flat=.9, up=side)
    ball(a, r * 1.0, shelldark, 14, 8)
    Skin().spot(a.lerp(e, .55) + V((0, -.6, .3)), r * .40, cream, V((0, -1, .3)))
    done('HC_UpArm_' + n, a, 'HC_Body')
    pipe([e.lerp(w, t) for t in [i / 7 for i in range(8)]], [r * q for q in (.74, .92, 1.0, 1.02, 1.0, .95, .88, .80)], shell, 12, flat=.9, up=side)
    ball(e, r * .98, shelldark, 14, 8)
    d = (w - e).normalized()
    lat(w - d * r * 1.15, d, [(0, r * 1.02), (.02, r * 1.26), (r * .75, r * 1.34), (r * .85, r * 1.30), (r * .80, r * 1.0)], white, 20, cap=False)       # a proper shirt cuff
    side_ = d.cross(X).normalized() if big else d.cross(-X).normalized()
    p = w - d * r * .75
    q = F - d * F.dot(d)
    lat(p + q.normalized() * r * 1.24, q, [(0, r * .26), (.07, r * .26), (.11, r * .15)], mintdark, 10)
    done('HC_Forearm_' + n, e, 'HC_UpArm_' + n)

BIG_TOP = 5.25
with moved(CLAW_M['L']):                                         # the huge one, for work. Local: wrist at 0, points up, flat side to the front
    soft([((0, 0, .15), .58), ((.05, 0, 1.55), (1.42, .92, 1.45)), ((.10, 0, 2.35), (1.35, .86, 1.0)), ((.72, 0, 2.6), (.75, 0, 3.4), .78, .60), ((.75, 0, 3.4), (.55, 0, 4.35), .60, .34), ((.55, 0, 4.35), (.22, 0, 4.85), .34, .16)], shell, .18, 5, tipped(4.05), cut=4.05)
    b_skin = Skin()
    for x, z, r in ((-.62, 1.25, .30), (.35, .95, .20), (.55, 1.85, .34), (-.15, 2.05, .17), (.98, 2.85, .17), (-.95, 1.95, .16)):
        b_skin.spot((x, -1, z), r, cream, F)
        b_skin.spot((-x * .8, 1, z + .3), r, cream, Y)
    for z, r in ((2.95, .22), (3.38, .20), (3.78, .17), (4.12, .13)):
        p = b_skin.hit((0, 0, z), -X, 0)[0]
        h = b_skin.t.ray_cast(V((-.6, 0, z)), X)
        ball(h[0] or p, r, cream, 10, 6)
done('HC_Claw_L', WRIST['L'], 'HC_Forearm_L')
FINGER = {'L': CLAW_M['L'] @ V((-.78, 0, 2.55)), 'R': CLAW_M['R'] @ V((-.30, 0, .98))}
with moved(CLAW_M['L']):
    soft([((-.78, 0, 2.55), .62), ((-.80, 0, 2.6), (-1.18, 0, 3.6), .62, .60), ((-1.18, 0, 3.6), (-.90, 0, 4.6), .60, .38), ((-.90, 0, 4.6), (-.32, 0, 5.18), .38, .17)], shell, .18, 4, tipped(4.35), cut=4.35)
    f_skin = Skin()
    f_skin.spot((-1.15, -1, 3.3), .24, cream, F)
    f_skin.spot((-1.1, 1, 3.5), .26, cream, Y)
    for z, r in ((3.35, .20), (3.78, .18), (4.18, .15)):
        h = f_skin.t.ray_cast(V((.6, 0, z)), -X)
        if h[0]: ball(h[0], r, cream, 10, 6)
done('HC_Finger_L', FINGER['L'], 'HC_Claw_L')

with moved(CLAW_M['R']):                                         # the small one, for shaking hands
    soft([((0, 0, .08), .40), ((.02, 0, .68), (.56, .40, .62)), ((.28, 0, 1.0), (.34, 0, 1.5), .32, .24), ((.34, 0, 1.5), (.10, 0, 1.95), .24, .10)], shell, .10, 4, tipped(1.55), cut=1.55)
    Skin().spot((-.12, -1, .62), .15, cream, F)
done('HC_Claw_R', WRIST['R'], 'HC_Forearm_R')
with moved(CLAW_M['R']): soft([((-.30, 0, .98), .27), ((-.30, 0, .98), (-.46, 0, 1.45), .27, .24), ((-.46, 0, 1.45), (-.12, 0, 2.02), .24, .09)], shell, .10, 3, tipped(1.60), cut=1.60)
done('HC_Finger_R', FINGER['R'], 'HC_Claw_R')

# the clipboard, pinched between the two fingers
CB = CLAW_M['R'] @ place(-.02, -.02, 2.75, rx=8, rz=-4, ry=-5)
with moved(CB):
    slab(O, X, UP, F, rect(1.75, 2.35, .16), .12, wood, .03)
    sticker((0, -.075, -.10), F, 1.56, 1.96, sheet, k=.02)
    sticker((0, .075, 0), Y, 1.4, 1.4, sold, k=.08)
    slab((0, -.10, 1.05), X, UP, F, rect(.72, .22, .08), .16, steel, .03)
    ring((0, -.06, 1.24), F, .13, .04, steel, 14, 6)
    pipe(curve((.80, -.08, 1.0), (1.15, -.1, .7), (1.05, -.1, .1), (1.02, -.1, -.35), 8), .025, rope, 5)
    rod((1.02, -.1, -.30), (.98, -.1, -1.02), .07, yellow, 8)
    lat((.98, -.1, -1.02), (-.04, 0, -.7), [(0, .07), (.17, .015)], navy, 8)
done('HC_Clipboard', CLAW_M['R'] @ V((0, 0, 1.75)), 'HC_Claw_R')
with moved(CLAW_M['R'] @ place(0, -.05, 1.95)):                  # the polishing cloth, only at home
    n_, rows = 14, []
    for j, (z, r) in enumerate(((-.12, .05), (.05, .20), (.22, .34), (.34, .50), (.36, .58))): rows.append([V((r * cos(tau * i / n_) * (1 + .22 * sin(tau * i * 4 / n_) * (j / 4)), r * sin(tau * i / n_) * (1 + .22 * sin(tau * i * 4 / n_) * (j / 4)), z + .10 * sin(tau * i * 3 / n_) * j / 4)) for i in range(n_)])
    join(rows, awning, n_, cap=False, rep=2)
    join([[p + V((0, 0, -.03)) for p in r] for r in rows[::-1]], awning, n_, cap=False, rep=2)
done('HC_Cloth', CLAW_M['R'] @ V((0, 0, 1.9)), 'HC_Claw_R')

# ---- the hut ---------------------------------------------------------------------------------------------------------------------------
empty('HC_House', HOUSE, 'HC_Frame')
Rn = random.Random(5)
HX, HY0, HY1, HB, HT = 2.12, -1.25, 3.75, 6.75, 12.1             # half width, front, back, lower edge, top of the walls


def planks(a, b, out, top, holes=(), n=8, flare=.42):
    """A wall of upright boards from corner a to b. Their feet are pushed outwards by the crab inside."""
    a, b, out = V(a), V(b), V(out)
    w = (b - a).length / n
    for i in range(n):
        t = (i + .5) / n
        p = a.lerp(b, t)
        m = woodmint if i % 2 else woodcream
        bulge = flare * (.55 + .45 * sin(pi * t)) * Rn.uniform(.75, 1.2)
        z1 = top(t)
        spans = [(HB + Rn.uniform(-.25, .25), z1)]
        for t0, t1, h0, h1 in holes:
            if t0 < t < t1: spans = [(lo_, hi_) for lo_, hi_ in ((spans[0][0], h0), (h1, z1)) if hi_ - lo_ > .25]
        for lo_, hi_ in spans:
            jit = V((0, 0, 0)) + out * Rn.uniform(-.02, .03)
            if lo_ < 7.5 and hi_ > 9:
                q = p + jit
                board(q + V((0, 0, 8.9)), q + V((0, 0, hi_)), w * .95, .13, m, out, .03)
                board(q + out * bulge + V((0, 0, lo_)), q + V((0, 0, 8.93)), w * .95, .13, m, out, .03)
                bolt(q + out * .065 + V((0, 0, 9.18)), out, .055, steel, 5)
            elif lo_ < 7.5: board(p + out * bulge + V((0, 0, lo_)), p + out * (bulge * .2) + V((0, 0, hi_)), w * .95, .13, m, out, .03)
            else: board(p + jit + V((0, 0, lo_)), p + jit + V((0, 0, hi_)), w * .95, .13, m, out, .03)


def flesh(p, d, r, flat_=.8, spots=((.2, .25, .3),)):
    """The part of him that did not fit: it bulges out of an opening."""
    u, v, w = frame(d)
    n = len(G.vs)
    ball(p, (r, r, r * flat_), shell, 22, 11, ax=(u, v, w))
    sk = Skin(n)
    for a, b, q in spots: sk.spot(V(p) + u * a * r + v * b * r + w * r, q * r, cream, w)


def hut():
    gable = lambda t: HT + (1 - abs(2 * t - 1)) * 2.05
    flat_top = lambda t: HT
    planks((-HX, HY0, 0), (HX, HY0, 0), F, gable, [(.24, .76, 6.0, 11.35)], 8, .30)
    planks((HX, HY1, 0), (-HX, HY1, 0), Y, gable, [(.36, .64, 9.8, 11.0)], 8, .5)
    for s in (1, -1):
        w0, w1 = ((s * HX, HY0, 0), (s * HX, HY1, 0))
        planks(w0 if s > 0 else w1, w1 if s > 0 else w0, X * s, flat_top, [(.37, .63, 9.25, 11.0)], 9, .55)
        c = V((s * (HX + .06), 1.25, 10.12))
        for q in (.80, -.80):
            box(c + V((s * .06, 0, q * 1.12)), (.20, 2.1, .26), mintdark, .05)
            box(c + V((s * .06, q * 1.05, 0)), (.20, .26, 2.0), mintdark, .05)
        flesh(c - X * s * .42, X * s, .98, .92, ((-.35, .30, .24), (.32, -.22, .17)))
    for x in (HX + .02, -HX - .02):
        for y in (HY0, HY1): box((x, y, (9 + HT) / 2), (.26, .26, HT - 9), mintdark, .05)
    # front opening: posts, a beam, and him
    for s in (1, -1): board((s * 1.18, HY0 - .10, 8.2), (s * 1.12, HY0 - .10, 11.5), .28, .24, mintdark, F, .05)
    board((-1.42, HY0 - .11, 11.42), (1.42, HY0 - .11, 11.50), .32, .26, mintdark, F, .05)
    n_ = len(G.vs)
    ball((0, HY0 + .62, 9.55), (1.50, .98, 1.95), shell, 26, 13)
    sk = Skin(n_)
    for x, z, r in ((-.62, 10.55, .20), (.55, 10.35, .27), (.02, 10.85, .13), (-.25, 9.75, .15), (.75, 9.55, .13)): sk.spot((x, -2, z), r, cream, F)
    # roof: two slopes of boards, lifted a little on one side because he breathed in
    n, ov = 11, .62
    for s in (1, -1):
        e0, r0 = V((s * (HX + .62), 0, HT - .52 + .05)), V((0, 0, HT + 2.32))
        out = V((s * (r0.z - e0.z), 0, abs(e0.x))).normalized()
        for i in range(n):
            y = HY0 - ov + (HY1 - HY0 + 2 * ov) * (i + .5) / n
            j = Rn.uniform(-.05, .05)
            board(e0 + Y * y + out * (.10 + j * .4) + (e0 - r0).normalized() * Rn.uniform(-.06, .14), r0 + Y * y + out * .10, (HY1 - HY0 + 2 * ov) / n * .96, .15, (mintdark if i % 2 else woodcream), out, .035)
    pipe([(0, HY0 - ov - .1, HT + 2.48), (0, HY1 + ov + .1, HT + 2.48)], .19, mintdark, 10)
    for y, d in ((HY0 - ov - .08, F), (HY1 + ov + .08, Y)):       # carved edge, like icing
        for s in (1, -1):
            a, b = V((s * (HX + .72), y, HT - .62)), V((0, y, HT + 2.42))
            board(a, b, .34, .12, woodcream, d, .03)
            for k in range(7):
                p = a.lerp(b, (k + .45) / 7) - V((0, 0, .27))
                slab(p, X, UP, F, disc(.22, 12), .10, mint, .02)
    # a flag, and a sign nobody asked for
    rod((0, HY0 - .3, HT + 2.4), (0, HY0 - .3, HT + 4.05), .06, wood, 8)
    ball((0, HY0 - .3, HT + 4.1), .13, brass, 10, 6)
    rows_ = [[V((.05 + .19 * i, HY0 - .3 + .12 * sin(i * .9), HT + 3.92 - (0 if j else .82) + (.06 * i if not j else -.055 * i))) for i in range(8)] for j in range(2)]
    join(rows_, orange, 8, cap=False, wrap=False)
    join([[p + V((0, .02, 0)) for p in r] for r in rows_[::-1]], orange, 8, cap=False, wrap=False)
    with moved(place(.05, HY0 - .22, HT + .86, ry=-5)):
        box(O, (1.66, .12, 1.36), navy, .03)
        sticker((0, -.07, 0), F, 1.60, 1.30, sold, k=.08)
    ring((0, HY1 + .10, 10.4), Y, .74, .13, mintdark, 20, 6)     # even at the back
    flesh((0, HY1 - .32, 10.4), Y, .80, .95, ((-.3, .25, .2), (.35, -.25, .27)))
    for s, z in ((1, 8.2), (-1, 8.6)):                           # a plaster on the crack
        c = V((s * (HX + .34 - (z - 8) * .2), 3.0, z))
        for q in (38, -38): slab(c, (Y * cos(radians(q)) + UP * sin(radians(q))), (UP * cos(radians(q)) - Y * sin(radians(q))), X * s, rect(1.05, .30, .14), .07, belly, .02)


with moved(place(*HOUSE) @ place(ry=-2.2, rz=-2.0) @ place(*(-HOUSE))): hut()
done('HC_Hut', HOUSE, 'HC_House')
