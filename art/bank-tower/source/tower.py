"""Clamantha as built: the steps, the little bank, the shell with her eyes in it, her arms and the savings. build.py runs this first."""
from shell import *

# ───────── the ground, the steps and the bank ─────────
start()
box(Z * .06, (7.9, 7.9, .12), 'stone', .03)
for s in (-1, 1):
    box(V((0, s * 3.86, .13)), (7.7, .10, .06), 'gold', .01); box(V((s * 3.86, 0, .13)), (.10, 7.7, .06), 'gold', .01)
done('CL_Ground')

start()
STEP = [(-3.62 + .33 * i, .12 + .30 * (i + 1)) for i in range(5)]               # front edge and top of each step
for i, (y, z) in enumerate(STEP):
    y1 = STEP[i + 1][0] + .10 if i < 4 else 3.4
    box(V((0, (y + y1) / 2, (z + .12) / 2)), (5.1, y1 - y, z - .12), 'marble', .035)
    box(V((0, y - .005, z - .045)), (5.1, .06, .07), 'gold', .012)
TOP = STEP[-1][1]
for s in (-1, 1):                                                               # the two blocks that carry the columns
    box(V((s * 3.2, .0, .92)), (1.35, 7.1, 1.6), 'marble', .05); box(V((s * 3.2, .0, .22)), (1.5, 7.25, .22), 'navy', .04); box(V((s * 3.2, .0, 1.68)), (1.48, 7.22, .14), 'gold', .04)
sign(V((3.2, -3.60, .98)), F, 1.30, 1.30, 'plate', .12, 'navy')
sign(V((-3.2, -3.60, .98)), F, 1.30, 1.30, 'hours', .12, 'navy')
done('CL_Steps', 'CL_Ground')

FLOOR, ROOF = 1.62, 4.72                                                        # of the little bank between the columns


def bank(wall, trim, z0=FLOOR, z1=ROOF, wide=2.45):
    'the block behind the columns, without its front'
    zm = (z0 + z1) / 2
    box(V((0, 1.05, zm)), (2 * wide, 4.1, z1 - z0), wall, .05)
    for s in (-1, 1):
        box(V((s * (wide - .12), -1.05, zm)), (.42, .20, z1 - z0 - .1), trim, .04)
        for k in range(3): box(V((s * (wide + .03), -.1 + 1.15 * k, zm + .1)), (.10, .62, (z1 - z0) * .56), 'dark', .02); box(V((s * (wide + .06), -.1 + 1.15 * k, zm + .1)), (.08, .06, (z1 - z0) * .56), 'gold')


def counter():
    box(V((0, -1.42, 2.52)), (3.5, .92, .16), 'wood', .04); box(V((0, -1.30, 2.02)), (3.1, .55, .86), 'navy', .04)
    for k in (-1, 0, 1): box(V((k * .98, -1.60, 2.02)), (.78, .06, .60), 'cream', .02)
    sign(V((0, -1.66, 2.03)), F, 1.10, .56, 'next', .08, 'gold')
    for k in (-1, 1): sticker(V((k * .98, -1.635, 2.02)), F, .72, .36, 'serving' if k < 0 else 'sale')
    lathe(V((1.15, -1.55, 2.60)), Z, [(0, .19), (.04, .19), (.10, .16), (.17, .06), (.19, .03)], 'gold', 14); ball(V((1.15, -1.55, 2.80)), .04, 'gold', 6, 4)      # the bell nobody answers


def back_door(z=FLOOR):
    y = 3.12; box(V((-.9, y, z + 1.15)), (1.5, .10, 2.3), 'gold', .03); box(V((-.9, y + .05, z + 1.12)), (1.26, .10, 2.12), 'navy', .03); ball(V((-.42, y + .14, z + 1.0)), .09, 'gold', 8, 5)
    for k in (0, 1): box(V((-.9, y + .11, z + .62 + .95 * k)), (.86, .04, .66), 'teal', .02)
    sticker(V((1.25, y + .02, z + 2.05)), Y, 1.1, 1.1, 'clock', True); sign(V((1.25, y + .04, z + .82)), Y, 1.0, 1.0, 'bill', .06, 'wood', .06)


start()
bank('teal', 'cream'); counter(); back_door()
box(V((0, -1.02, 3.42)), (3.05, .14, 1.75), 'gold', .05); box(V((0, -1.07, 3.42)), (2.80, .12, 1.52), 'mouth', .02)         # the window of the teller
for i in range(9): rod(V((-1.2 + .3 * i, -1.16, 2.62)), V((-1.2 + .3 * i, -1.16, 4.2)), .045, 'gold', 6)
for z in (3.05, 3.82): rod(V((-1.42, -1.16, z)), V((1.42, -1.16, z)), .05, 'gold', 6)
done('CL_Bank', 'CL_Ground')

COL = V((3.2, -2.45, 0))


def column(x, z0, z1, shaft, trim, flutes=9):
    c = V((x, COL.y, 0)); h = z1 - z0
    box(c + Z * (z0 + .10), (1.16, 1.16, .20), trim, .04); ring(c + Z * (z0 + .28), Z, .44, .12, shaft, 18, 6)
    rows = []
    for t in (0, .04, .5, .96, 1):
        r = .45 - .06 * t + (.05 if t in (0, 1) else 0)
        rows.append([c + polar(tau * i / (flutes * 4)) * (r - (.045 if i % 4 == 2 else .018 if i % 4 else 0) * (0 if t in (0, 1) else 1)) + Z * (z0 + .34 + (h - .95) * t) for i in range(flutes * 4)])
    join(rows, shaft)
    z = z1 - .42
    for s in (-1, 1):                                                           # the curls at the top, the same as in her hair
        for f in (-1, 1): curl(c + V((s * .43, f * .30, z)), s, .27, trim, .085, 1.6, 1, 5, 13)
    box(c + Z * (z + .02), (.80, .62, .30), trim, .05); box(c + Z * (z1 - .10), (1.16, 1.10, .20), trim, .04)


def curl(p, s, r, tile, thick, turns=1.6, up=1, n=7, k=20):
    'a flat spiral in the plane of X and Z that rolls in from the outside'
    pts = []
    for i in range(k + 1):
        t = i / k; a = pi / 2 * up - s * up * tau * turns * t; q = r * (1 - .80 * t); pts.append(V(p) + V((cos(a) * q, 0, sin(a) * q)))
    pipe(pts, [thick * (1 - .35 * i / k) for i in range(k + 1)], tile, n)


start()
for s in (-1, 1): column(s * COL.x, 1.74, ROOF, 'marble', 'gold')
done('CL_Columns', 'CL_Ground')

HEAD = V((0, 0, 5.30))                                                          # all of her above the bank hangs from here


def beam_(z, tile='marble', trim='gold', front='frieze'):
    'the stone beam on the columns with the name of the bank'
    box(V((0, .10, z)), (7.75, 6.3, .52), tile, .05); box(V((0, .10, z + .30)), (8.0, 6.5, .13), trim, .04); box(V((0, .10, z - .27)), (7.6, 6.15, .09), trim, .02)
    sticker(V((0, -3.062, z)), F, 6.6, .46, front)


start(); beam_(ROOF + .24); lathe(V((0, -.6, ROOF + .55)), Z, [(0, 2.3), (.18, 2.1), (.28, 1.6), (.42, 1.5)], 'gold', 30)
done('CL_Beam', 'CL_Ground')
empty('CL_Head', 'CL_Ground', move(HEAD))                                       # its place changes with some tiers, see place() in tiers.py
empty('CL_Nod', 'CL_Head', move(HEAD))                                          # this one moves

# ───────── the shell ─────────
HINGE = V((0, 3.0, 6.95)); LOW, HIGH = 1.62, 1.95; OPEN = -50
start(); half(LOW, -1); lip(-1); put('CL_Shell', 'CL_Nod', move(HINGE))
JAW = move(HINGE) @ turn(OPEN, 'X')
empty('CL_Jaw', 'CL_Nod', JAW)
start(); half(HIGH, 1); lip(1, .27); put('CL_Lid', 'CL_Jaw', JAW)

# her hair: the hinge is brass, with a roll of curls on both sides
start()
rod(HINGE - X * 2.0 + Y * .05, HINGE + X * 2.0 + Y * .05, .34, 'gold', 18, .06)
for x in (-1.5, -.75, 0, .75, 1.5): ring(HINGE + X * x + Y * .05, X, .36, .10, 'brass', 18, 6)
for s in (-1, 1):
    curl(HINGE + V((s * 5.05, -1.55, .35)), s, 1.02, 'gold', .30, 1.7, 1, 8, 20); curl(HINGE + V((s * 4.55, -.75, 1.15)), s, .84, 'brass', .26, 1.6, 1, 8, 17); curl(HINGE + V((s * 5.00, -1.9, -.98)), s, .70, 'brass', .22, 1.6, 1, 7, 15)
    pipe(smooth_line([HINGE + V((s * 1.9, .05, 0)), HINGE + V((s * 3.1, .10, .35)), HINGE + V((s * 4.0, -.4, .9)), HINGE + V((s * 4.7, -1.1, 1.05))]), .24, 'gold', 9)
put_world('CL_Curls', 'CL_Nod', HEAD)

# ───────── the cushion, the eyes ─────────
start()
def cushion(u, v):
    a, b = tau * u, pi * (v - .5); e = lambda c, k: copysign(abs(c) ** k, c)
    p = V((3.15 * e(cos(a), .62) * e(cos(b), .5), 1.62 * e(sin(a), .62) * e(cos(b), .5), .78 * e(sin(b), .8)))
    p.z -= .20 * exp(-((abs(p.x) - 1.28) ** 2 + p.y ** 2) / .9) * (p.z > 0); return p + V((0, -.70, 6.62))
grid(cushion, 36, 12, 'red', lambda u, v: (fold(u * 6 + 1e-6), v))
pipe([cushion(i / 40, .5) * 1.0 for i in range(40)], .085, 'gold', 6, True)
for sx in (-1, 1):
    for sy in (-1, 1):
        c = V((sx * 2.95, -.70 + sy * 1.42, 6.62)); ball(c, .17, 'gold', 8, 5); lathe(c + V((sx * .06, sy * .06, -.08)), V((sx * .5, sy * .5, -1)), [(0, .08), (.08, .15), (.42, .20), (.46, .02)], 'gold', 8)
put_world('CL_Cushion', 'CL_Nod', HEAD)

EYE = {s: V((s * 1.28, -1.05, 7.98)) for s in (-1, 1)}; ER = 1.16


def disc(r, tile, off, cx=0, cz=0, n=26, k=(1, .72, .4, .02), R=ER):
    'a round picture that lies on the eyeball'
    b = len(G.vs)
    for q in k:
        for i in range(n): x, z = cx + r * q * cos(tau * i / n), cz + r * q * sin(tau * i / n); G.vs.append(V((x, -sqrt(max(.01, (R + off) ** 2 - x * x - z * z)), z)))
    for j in range(len(k) - 1):
        for i in range(n):
            q = (i + 1) % n; f = lambda jj, ii: (.5 + .49 * k[jj] * cos(tau * ii / n), .5 + .49 * k[jj] * sin(tau * ii / n))
            face([b + j * n + i, b + j * n + q, b + (j + 1) * n + q, b + (j + 1) * n + i], tile, [f(j, i), f(j, i + 1), f(j + 1, i + 1), f(j + 1, i)])


start(); ball(O, ER, 'pearl', 30, 16, (X, -Z, Y)); disc(.60, 'iris', .015); disc(.34, 'rub', .03, n=22); disc(.13, 'cream', .045, .17, .18, 12, (1, .5, .02)); disc(.065, 'cream', .045, -.17, -.16, 8, (1, .02)); EYEBALL = finish('CL_Eye', MATS)
start()
def upper(u, v): a = pi * (1.0 + u); e = pi / 2 * v * .97; r = ER + .07; return V((r * cos(e) * cos(a), r * cos(e) * sin(a), r * sin(e)))
grid(upper, 26, 8, 'rose', lambda u, v: (u, v)); grid(lambda u, v: upper(u, v) * .955, 26, 6, 'rose', flip=True)
pipe([upper(u / 18, 0) * 1.012 for u in range(19)], .055, 'navy', 6)
def lash(a, l, r=.060):
    d = V((cos(a), sin(a), 0)); p = d * (ER + .06); pipe([p, p + d * l * .55 + Z * l * .10, p + d * l * .85 + Z * l * .42, p + d * l * .92 + Z * l * .82], [r, r * .9, r * .6, .012], 'navy', 5)
LASHES = {}
for s in (-1, 1):
    if s < 0: keep = (list(G.vs), list(G.fs), list(G.uvs), list(G.smooth), list(G.slot))
    else: G.vs, G.fs, G.uvs, G.smooth, G.slot = keep
    for k in range(5): lash(-pi / 2 + s * (.28 + .27 * k), .42 + .10 * k)
    LASHES[s] = finish('CL_Upper', MATS)
start(); arc = [V((x * 1.0, -.06 - .16 * (1 - x * x), .42 * (1 - x * x) ** .8)) for x in [-1 + j / 9 for j in range(19)]]; pipe(arc, [.035 + .085 * (1 - abs(j / 9 - 1) ** 2.2) for j in range(19)], 'navy', 8); BROW = finish('CL_Brow', MATS)
LOOK = {s: (turn(-s * 4, 'Z') @ turn(3, 'X')) for s in (-1, 1)}
for s, n in ((-1, 'L'), (1, 'R')):
    E = move(EYE[s]); link('CL_Eye_' + n, EYEBALL, 'CL_Nod', E @ LOOK[s]); link('CL_Upper_' + n, LASHES[s], 'CL_Nod', E @ turn(s * 5, 'Z') @ turn(-21, 'X'))
    link('CL_Brow_' + n, BROW, 'CL_Nod', E @ move((s * .10, -.45, 1.36)) @ turn(s * 9, 'Y'))

# ───────── the hat with its net ─────────
HAT = V((-1.9, -LONG * 2 + .42, .30))                                           # on the edge of the upper half. Its own up is the way the hat points
start(); lathe(Z * 0, Z, [(-.10, .92), (0, .98), (.08, .96), (.10, .74), (.62, .70), (.70, .62), (.72, .02)], 'teal', 26); lathe(Z * .12, Z, [(0, .755), (.02, .775), (.16, .770), (.18, .74)], 'gold', 26, False)
ball(V((.46, -.52, .28)), .19, 'pearl', 12, 7)
for k in range(3): a = -2.3 + .42 * k; pipe(smooth_line([V((.42, -.50, .25)), V((.62 + .10 * k, -.55, .85 + .12 * k)), V((.95 + .28 * k, -.42, 1.30 - .04 * k)), V((1.42 + .16 * k, -.36, 1.12 - .30 * k))], 4), [.05, .09, .13, .16, .18, .19, .19, .18, .16, .13, .10, .06, .01], ('orange', 'cream', 'orange')[k], 5)
def net(u, v): a = -pi / 2 + (u - .5) * 2.7; r = .92 + .50 * sin(v * 1.5); return V((r * cos(a), r * sin(a), .04 - 1.10 * v ** 1.15))
for i in range(8):
    for sg in (-1, 1): pts = [net(min(1, max(0, i / 7 + sg * t * .38)), t) for t in [q / 4 for q in range(5)] if -.01 <= i / 7 + sg * t * .38 <= 1.01]; len(pts) > 1 and pipe(pts, .017, 'navy', 3)
pipe([net(u / 14, 1) for u in range(15)], .028, 'navy', 4)
HATMESH = finish('CL_Hat', MATS); on_lid = lambda jaw, angle: jaw @ move(HAT) @ turn(-angle, 'X') @ turn(-8, 'Y')
link('CL_Hat', HATMESH, 'CL_Jaw', on_lid(JAW, OPEN))

# ───────── the pearls around her neck ─────────
start()                                                                         # a deep V of big pearls with gold in between. A white row along the lip looks like teeth
for i in range(19):
    if i == 9: continue                                                         # the star hangs there
    t = i / 9 - 1; x = t * 2.35; e = edge(asin(x / WIDE)); round_ = i % 2 == 1
    ball(HINGE + V((x, e.y - .26 - .12 * (1 - abs(t)), -.30 - 1.22 * (1 - abs(t)))), .30 if round_ else .15, 'pearl' if round_ else 'gold', 10 if round_ else 7, 7 if round_ else 4)
c = HINGE + V((0, -2 * LONG - .42, -1.52)); lathe(c, F, [(-.10, .34), (0, .44), (.06, .37), (.08, .02)], 'gold', 16); star(c + F * .16, .40, 'xp')
put('CL_Pearls', 'CL_Nod', move(HINGE + V((0, -2 * LONG, -.2))), HINGE + V((0, -2 * LONG, -.2)))

# ───────── arms: thin, with long satin gloves. Each part points down its own -Z ─────────
ARM = 2.65; SHOULDER = {s: V((s * 4.75, .2, 6.55)) for s in (-1, 1)}


def aim(p, f, n):
    z = -V(f).normalized(); y = -V(n); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = p; return M


def arm(s, W, pole, fingers, palm):
    'world matrices of upper arm, forearm and hand, for a wrist at W. Each turns the short way from the one before, so nothing flips'
    S = SHOULDER[s]; d = W - S; l = min(d.length, 2 * ARM - .01); w = d.normalized(); q = V(pole) - w * V(pole).dot(w)
    E_ = S + w * l / 2 + q.normalized() * sqrt(max(0, ARM * ARM - l * l / 4)); u = (E_ - S).normalized(); w = (W - E_).normalized(); W = E_ + w * ARM; d0 = V((s * .8, 0, -.6))
    U = d0.rotation_difference(u).to_matrix().to_4x4() @ aim(O, d0, F); L = u.rotation_difference(w).to_matrix().to_4x4() @ U
    return move(S) @ U, move(E_) @ L, aim(W, fingers, palm)


start(); ball(O, .36, 'gold', 14, 8); lathe(O, -Z, [(.1, .25), (.9, .26), (1.0, .27)], 'skin', 12, False); lathe(-Z * .98, -Z, [(0, .34), (.05, .39), (.12, .34), (.4, .29), (1.0, .275), (ARM - .98, .28)], 'satin', 14, False); ball(-Z * ARM, .284, 'satin', 12, 7); UPPER = finish('CL_ArmU', MATS)
start(); lathe(O, -Z, [(0, .28), (.6, .29), (1.7, .24), (ARM, .20)], 'satin', 14, False); ball(-Z * ARM, .205, 'satin', 12, 7)
for k in range(4): ball(V((0, -.265 + .012 * k, -1.2 - .26 * k)), .055, 'pearl', 7, 4)
lathe(-Z * (ARM - .62), -Z, [(0, .24), (.03, .32), (.17, .32), (.20, .24)], 'gold', 14); FORE = finish('CL_Fore', MATS)


def hand(s, tile='satin'):
    'thumb and first finger hold something small, the little finger stays out'
    def finger(pts, r): d = (pts[-1] - pts[-2]).normalized() * r[-1]; pipe(pts + [pts[-1] + d * .7], r + [r[-1] * .35], tile, 7)
    lathe(O, -Z, [(-.04, .10), (.0, .165), (.30, .19)], tile, 12, False); ball(-Z * .42, (.33, .21, .44), tile, 14, 8)
    finger([V((s * .22, 0, -.66)), V((s * .26, -.10, -1.02)), V((s * .22, -.36, -1.26)), V((s * .16, -.50, -1.30))], [.11, .115, .10, .06])
    finger([V((s * .06, 0, -.72)), V((s * .05, -.02, -1.14)), V((s * .02, -.22, -1.40)), V((s * .0, -.34, -1.44))], [.11, .115, .10, .06])
    finger([V((s * -.10, .02, -.70)), V((s * -.14, .04, -1.12)), V((s * -.20, -.10, -1.42))], [.11, .11, .055])
    finger([V((s * -.24, .02, -.62)), V((s * -.42, .10, -.94)), V((s * -.58, .10, -1.22))], [.10, .095, .045])
    finger([V((s * .22, -.04, -.30)), V((s * .40, -.22, -.56)), V((s * .34, -.42, -.94)), V((s * .22, -.54, -1.16))], [.11, .115, .10, .06])


HANDS = {}
for s in (-1, 1): start(); hand(s); moved(0, scale(1.28)); HANDS[s] = finish('CL_Hand', MATS)
SIDE = {-1: 'L', 1: 'R'}
REST = {-1: arm(-1, V((-4.6, -5.0, 6.7)), V((-1, .1, -.7)), V((.75, -.45, .25)), V((.3, .8, -.3))),
        1: arm(1, V((4.35, -3.5, 9.0)), V((1, .3, -.8)), V((-.40, -.30, .85)), V((-.4, -.9, -.2)))}
for s in (-1, 1):
    n, M = SIDE[s], REST[s]; link('CL_Arm_' + n, UPPER, 'CL_Nod', M[0]); link('CL_Fore_' + n, FORE, 'CL_Arm_' + n, M[1]); link('CL_Hand_' + n, HANDS[s], 'CL_Fore_' + n, M[2])
start(); star(O, .62); put('CL_Star', 'CL_Hand_R', REST[1][2] @ move((.18, -.76, -1.72)))

# ───────── the savings: the game's own XP drops, in four sizes ─────────
import random


def heap(k, count, wide, high, sides, middle=0, out=2.6, deep=1.3):
    'stars on a hill in the shell, in front of the cushion'
    r = random.Random(40 + k + int(middle)); base = HINGE + V((0, -5.95, -.76))

    def top(x, y): q = abs(x) / wide; return (high + sides * exp(-((abs(x) - out) / .85) ** 2)) * max(0, 1 - q ** 4 - (y / 1.35) ** 2)
    def at(x, y, up): m = x + middle; return base + V((m, y + .058 * m * m, .055 * m * m * .8 + up))      # the shell gets flatter and narrower to the sides
    def hill(u, v): x, y = wide * (1 - .98 * v) * cos(tau * u), deep * (1 - .98 * v) * sin(tau * u); return at(x, y, top(x, y) * .85 - .35 * (v < .01))
    grid(hill, 26, 5, 'xp', lambda u, v: (.5 + .4 * (1 - v) * cos(tau * u), .5 + .4 * (1 - v) * sin(tau * u)))
    for i in range(count):
        q = sqrt((i + .5) / count) * .97; a = i * 2.39996 + r.uniform(-.2, .2); x, y = wide * q * cos(a), deep * .94 * q * sin(a)
        n = V((x / wide * .5, y / 1.3 - .65, .8)) + V((r.uniform(-.4, .4), r.uniform(-.3, .2), 0)); w = V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.2, 1))); n.normalize(); w = (w - n * w.dot(n)).normalized()
        star(at(x, y, .10 + top(x, y)), r.uniform(.40, .56), 'xplight' if i % 3 == 0 else 'xp', (n.cross(w), -n, w), flat=True)


def big_star(x, y, z, size, r, n=None, flat=False):
    n = (n or V((r.uniform(-.35, .35), -.9, r.uniform(.1, .5)))).normalized(); w = V((r.uniform(-.7, .7), r.uniform(-.2, .2), 1)); w = (w - n * w.dot(n)).normalized(); star(HINGE + V((x, y, z)), size, 'xplight' if r.random() < .45 else 'xp', (n.cross(w), -n, w), flat=flat)


def mound(x, y, wide, deep, high, count, size, r, low=.35):
    'a steep solid hill with big stars lying on it all around, so that none of them floats'
    def at(a, v, more=0): q = (1 - v) ** .72; return V((x + (wide * q + more) * cos(a), y + (deep * q + more) * sin(a), low + (high - low) * v + more * .4))
    grid(lambda u, v: HINGE + at(tau * u, v * .995), 14, 4, 'xp', lambda u, v: (.5 + .4 * (1 - v) * cos(tau * u), .5 + .4 * (1 - v) * sin(tau * u)))
    for i in range(count):
        v = .06 + .90 * (i + .5) / count; a = i * 2.39996 + 4.5; p = at(a, v, .10); e = .02; n = (at(a + e, v) - at(a - e, v)).cross(at(a, v + e) - at(a, v - e)).normalized()
        big_star(p.x, p.y, p.z, size * r.uniform(.88, 1.1), r, n + V((r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(-.1, .2))), True)
    big_star(x, y - .05, high + .12, size, r)


def pile(k):
    """A new place fills up each time, so the size shows from far away: a heap on one side, a heap on both sides, high up both sides, and then a mountain behind her eyes that
    runs over her lip. Her eyes stay free. In the moves the pile gets flat when the shell shuts"""
    r = random.Random(9); sides = (1,) if k == 1 else (1, -1)
    if k < 3: [heap(k, 7, 1.15, 1.0, 0, 2.85 * s) for s in sides]
    else: heap(3, 16 if k == 3 else 9, 3.9, .75, .9, 0, 2.9, .85)
    for s in sides:
        mound(3.05 * s, -4.75, .95, .95, 1.75, 10, .56, r) if k < 3 else mound(3.25 * s, -4.55, 1.05, 1.15, 3.05, 17, .60, r)
        if k == 4:                                                              # over the lip and down
            for x, y, z, q in ((3.0, -7.35, .60, .66), (3.7, -6.95, .35, .62), (3.3, -7.45, -.20, .64), (3.0, -7.55, -.85, .52)): big_star(s * x, y, z, q, r, flat=True)
    if k == 4: mound(0, -3.0, 3.5, 1.45, 4.55, 28, .78, r)


for k in (1, 2, 3, 4): start(); pile(k); put_world(f'CL_Pile_{k}', 'CL_Nod', HINGE + V((0, -5.95, -.76)))

# ───────── only for a moment: shut, with a padlock ─────────
start(); grid(lambda u, v: (lambda e: HINGE + V((e.x * .93 * v, -LONG + (e.y + LONG) * .93 * v, wave(pi * (2 * u - 1), 1) * v)))(edge(pi * (2 * u - 1))), 52, 2, 'xplight', flip=True)
grid(lambda u, v: (lambda e: HINGE + V((e.x * .93 * v, -LONG + (e.y + LONG) * .93 * v, wave(pi * (2 * u - 1), 1) * v + .02)))(edge(pi * (2 * u - 1))), 52, 2, 'xplight'); put_world('CL_Glow', 'CL_Nod', HEAD)
start(); c = HINGE + V((0, -2 * LONG - .62, .10))
for s in (-1, 1):
    for i in range(11):                                                         # two chains along her lips
        phi = s * (.10 + .115 * i); e = HINGE + edge(phi) * 1.055 + Z * (wave(phi, 1) + .05); t = (edge(phi + .02 * s) - edge(phi)).normalized(); w = Z if i % 2 else t.cross(Z); m = [e + t * .30 * cos(tau * q / 8) + w * .17 * sin(tau * q / 8) for q in range(8)]; pipe(m, .065, 'steel', 5, True)
pipe([c + V((.42 * cos(a), .0, .52 + .50 * sin(a))) for a in [pi * q / 10 for q in range(11)]], .13, 'steel', 9); [rod(c + V((s * .42, 0, .55)), c + V((s * .42, 0, .1)), .13, 'steel', 9) for s in (-1, 1)]
slab(c + Z * -.42, X, Z, F, rect(1.5, 1.25, .30, 3), .55, 'gold', .08); lathe(c + V((0, -.27, -.34)), F, [(0, .20), (.04, .17)], 'navy', 14); box(c + V((0, -.30, -.60)), (.13, .05, .36), 'navy')
put_world('CL_KO_Padlock', 'CL_Nod', c)
start(); q = c + V((0, -.36, -1.62)); sign(q, F, 2.9, 1.45, 'closed', .12, 'wood', .07)
for s in (-1, 1): rod(q + V((s * 1.1, 0, .66 + s * .08)), c + V((s * .35, 0, -.75)), .035, 'wood', 5)
put_world('CL_KO_Sign', 'CL_Nod', c)
start(); r = random.Random(3)
for i in range(26):
    k = i % 6; y = (STEP[k][0] + .17 if k < 5 else -1.95); z = (STEP[k][1] if k < 5 else TOP); w = V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.3, .3))).normalized(); n = V((r.uniform(-.4, .4), r.uniform(-.8, 0), 1)).normalized(); w = (w - n * w.dot(n)).normalized()
    star(V((r.uniform(-2.2, 2.2), y + r.uniform(-.04, .1), z + r.uniform(.14, .26))), r.uniform(.28, .44), 'xplight' if i % 3 == 0 else 'xp', (n.cross(w), -n, w))
done('CL_KO_Spill', 'CL_Ground', V((0, -1.8, TOP)))
