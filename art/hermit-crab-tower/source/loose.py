"""Loose pieces: the game shows them when they are needed. Runs inside build.py last."""
# ---- the empty square ------------------------------------------------------------------------------------------------------------------------------------
board((0, 0, -.6), (.06, .02, 4.9), .34, .34, wood, F, .05)
lat((.06, .02, 4.88), UP, [(0, .22), (.10, .26), (.34, .04)], mint, 4, phase=pi / 4)
with moved(place(.05, -.24, 3.55, ry=-4)):
    for k in range(3): board((-1.32 - .06 * (k % 2), 0, .78 - .78 * k), (1.32 + .07 * (k == 1), 0, .78 - .78 * k), .76, .14, woodcream, F, .03)
    sticker((0, -.085, 0), F, 2.42, 2.22, back5, k=.02)
    for x in (-1.2, 1.2):
        for z in (.95, -.95): bolt((x, -.07, z), F, .06, steel, 6)
with moved(place(.75, -.02, 4.95, rz=8)):                        # a small crab-shaped key hook, with the spare key everybody can see
    rod((0, .1, -.2), (0, -.12, -.2), .05, brass, 6)
box((.05, -1.95, .05), (2.7, 1.75, .10), wood, .03)
sticker((.05, -1.95, .115), UP, 2.6, 1.65, mat, up=Y, k=.03)
for i in range(9): slab((-1.25 + .325 * i, -2.90, .05), X, Y, UP, rect(.09, .22), .05, sand)
for a in range(9):                                               # sand around the foot
    ball((.45 * cos(a * .7), .45 * sin(a * .7), -.02), (.28, .28, .16), sand, 7, 4, a0=0)
done('HC_Post', O, 'HC_Root')

# ---- knocked out: the shutter ----------------------------------------------------------------------------------------------------------------------------------
SH = V((0, -1.62, 11.75))
box(SH + V((0, .10, .02)), (3.9, .62, .66), mintdark, .08)
for k in range(13): board(SH + V((-1.72, -.02 + .03 * (k % 2), -.42 - .335 * k)), SH + V((1.72, -.02 + .03 * (k % 2), -.42 - .335 * k)), .33, .09, navy, F, .02)
for s in (1, -1): box(SH + V((s * 1.80, .06, -2.3)), (.22, .42, 4.3), mint, .04)
box(SH + V((0, -.05, -4.62)), (3.5, .22, .24), steel, .04)
rod(SH + V((-.35, -.24, -4.62)), SH + V((.35, -.24, -4.62)), .06, brass, 8)
sticker(SH + V((0, -.12, -2.35)), F, 3.3, 3.0, novac, k=.03)
done('HC_KO_Shutter', SH + V((0, 0, .35)), 'HC_House')

# ---- a flowerpot after the flight -----------------------------------------------------------------------------------------------------------------------------------
Rf = random.Random(4)
for i in range(9):
    a, r = tau * i / 9 + Rf.uniform(-.3, .3), Rf.uniform(.35, .95)
    with moved(place(r * cos(a), r * sin(a), .10, rx=Rf.uniform(-50, 50), ry=Rf.uniform(-50, 50), rz=degrees(a))):
        slab(O, X, Y, UP, [(-.17, -.14), (.12, -.20), (.20, .06), (-.04, .20)], .07, shelldark, .015)
ball((0, 0, 0), (.62, .55, .20), earth, 14, 4, a0=0)
for i in range(7): ball((Rf.uniform(-.9, .9), Rf.uniform(-.8, .8), .05), Rf.uniform(.06, .12), earth, 6, 4)
rod((.05, 0, .1), (.62, -.25, .30), .035, hedge, 6)
for k in range(6): ball((.70 + .10 * cos(tau * k / 6), -.30 + .06 * cos(tau * k / 6), .32 + .15 * sin(tau * k / 6)), (.08, .06, .09), pink, 7, 4)
ball((.72, -.35, .32), (.08, .06, .08), yellow, 7, 4)
done('P4_Pot_Broken', O, 'HC_Root')

# ---- worldwide shipping: tape over his mouth, a strap around the box, the mound ----------------------------------------------------------------------------------------
for (a, b_), w_ in ((((-1.75, 6.25), (1.75, 5.45)), .62), (((-1.6, 5.35), (1.7, 6.35)), .62)):
    n0 = len(G.vs)
    a, b_ = V((a[0], 0, a[1])), V((b_[0], 0, b_[1]))
    d = (b_ - a).normalized()
    up_ = V((-d.z, 0, d.x))
    for j in range(3):
        for i in range(13): c = a.lerp(b_, i / 12) + up_ * w_ * (j / 2 - .5) + d * (.08 * (-1) ** j if i in (0, 12) else 0); G.vs.append(on_face(c.x, c.z, .24 + (.03 if w_ and a.z < b_.z else 0)))
    for j in range(2):
        for i in range(12): face([n0 + j * 13 + i, n0 + j * 13 + i + 1, n0 + j * 13 + 14 + i, n0 + j * 13 + 13 + i], tape, [(i / 12, j / 2), ((i + 1) / 12, j / 2), ((i + 1) / 12, j / 2 + .5), (i / 12, j / 2 + .5)])
done('M6_Tape_Mouth', on_face(0, 5.85, .2), 'HC_Body')
if z := 15.0:
    pts = [V((sx * (QX + .24), sy * (QY1 - QY0 + .50) / 2 + (QY0 + QY1) / 2, 0)) for sx, sy in ((-1, -1), (0, -1.02), (1, -1), (1.02, 0), (1, 1), (0, 1.02), (-1, 1), (-1.02, 0))]
    rows = [[p + UP * (z - 4.4 + dz) for p in pts] for dz in (-.36, .36)]
    join(rows, tape, 8, cap=False, rep=4)
done('M6_FX_Tape', V((0, 1.78, 10.6)), 'HC_House')
Rm = random.Random(17)
n_, rows = 40, []
for j, (r, z) in enumerate(((3.3, .05), (3.7, .75), (4.3, 1.25), (5.1, .95), (5.5, .75), (6.0, .38), (6.9, -.08))):
    rows.append([V(((r + Rm.uniform(-.22, .22)) * cos(tau * i / n_), (r + Rm.uniform(-.22, .22)) * sin(tau * i / n_), z * Rm.uniform(.72, 1.25) if 0 < j < 6 else z)) for i in range(n_)])
join(rows[::-1], earth, n_, cap=False, rep=10, rv=1)
b = len(G.vs)
G.vs.extend([V((3.6 * cos(tau * i / n_), 3.6 * sin(tau * i / n_), .16)) for i in range(n_)])
face(list(range(b, b + n_)), T['black'], smooth=False)
for i in range(34):
    a, r = Rm.uniform(0, tau), Rm.uniform(3.6, 7.2)
    q = Rm.uniform(.22, .62)
    with moved(place(r * cos(a), r * sin(a), max(.05, 1.0 - .35 * abs(r - 4.4)), rx=Rm.uniform(0, 90), ry=Rm.uniform(0, 90))): ball(O, (q, q * .8, q * .7), earth, 6, 4)
for i in range(5):                                               # what the drill found
    a = 1.1 + 1.26 * i
    with moved(place(5.3 * cos(a), 5.3 * sin(a), .75, rx=Rm.uniform(-30, 30), ry=Rm.uniform(20, 70), rz=Rm.uniform(0, 360))):
        if i % 2: rod((-.4, 0, 0), (.4, 0, 0), .09, white, 6); [ball((s * .45, q * .09, 0), .13, white, 7, 5) for s in (1, -1) for q in (1, -1)]
        else: slab(O, X, Y, UP, disc(.34, 8), .05, brass)
done('M6_Mound', O, 'HC_Root')
