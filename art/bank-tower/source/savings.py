"""The Savings path: her shell, the pile and everything on top. Runs inside build.py, after tower.py."""
import random
# ───────── 1 Long gloves: four white gloves on arms that stretch, each with a net ─────────
REACH = 3.4
GLOVES = [(V((-4.5, 3.2, 7.5)), V((-.46, -.02, .88))), (V((-4.7, 2.9, 7.0)), V((-.76, .0, .50))), (V((4.5, 3.2, 7.5)), V((.46, -.02, .88))), (V((4.7, 2.9, 7.0)), V((.76, .0, .50)))]


def lattice():
    'a folding arm along its own Z'
    n = 5; h = REACH / n; w = .44; lathe(Z * -.15, Z, [(0, .34), (.05, .40), (.22, .40), (.28, .30)], 'gold', 14)
    for i in range(n):
        for s in (-1, 1): beam(V((s * w, s * .05, i * h + .05)), V((-s * w, s * .05, (i + 1) * h + .05)), (.13, .06), 'brass' if s > 0 else 'gold'); bolt(V((s * w, -.08, i * h + .05)), F, .10, 'navy')
        bolt(V((0, -.09, (i + .5) * h + .05)), F, .11, 'navy')


def netted(k):
    'a white glove that holds a small net'
    lathe(Z * -.12, Z, [(0, .20), (.05, .34), (.30, .40), (.42, .34), (.46, .24)], 'glove', 16); ring(Z * .16, Z, .385, .05, 'gold', 16, 6)
    first = here(); ball(-Z * .42, (.34, .24, .46), 'glove', 14, 8)
    for i in range(4): x = (i - 1.5) * .17; pipe([V((x, -.02, -.70)), V((x, -.22, -.88)), V((x, -.40, -.72)), V((x, -.36, -.50))], [.115, .115, .11, .07], 'glove', 6)
    pipe([V((-.28, -.04, -.28)), V((-.34, -.28, -.40)), V((-.18, -.46, -.56)), V((.02, -.50, -.60))], [.11, .115, .10, .06], 'glove', 7)
    moved(first, turn(180, 'X') @ scale(1.35)); a = V((-.95, .33, .95)); b = V((1.05, .33, .95)); rod(a, b, .065, 'wood', 8)
    c = b + X * .72; ring(c, V((0, .25, 1)), .72, .06, 'gold', 20, 6)
    tip = lambda u, v: c + V((cos(u) * .70 * (1 - v) ** .6, sin(u) * .70 * (1 - v) ** .6 - .30 * v, -1.25 * v))
    for i in range(8):
        for s in (-1, 1): pipe([tip(tau * (i / 8 + s * .12 * j), j / 3 * .97) for j in range(4)], .02, 'cream', 3)
    if k % 2: star(c + V((0, 0, -.30)), .42, 'xp', (X, V((0, .8, .6)), V((0, -.6, .8))))


start(); lattice(); LATTICE = finish('S1_Arm', MATS)
for k, (p, d) in enumerate(GLOVES):
    q = Z.rotation_difference(d.normalized()).to_matrix().to_4x4(); M = move(p) @ q; link(f'S1_Arm_{k + 1}', LATTICE, 'CL_Nod', M)
    start(); netted(k); s = 1 if p.x > 0 else -1
    if s < 0: G.vs = [V((-v[0], v[1], v[2])) for v in map(V, G.vs)]; G.fs = [f[::-1] for f in G.fs]; out = []; i = 0
    if s < 0:
        for f in G.fs: out += G.uvs[i:i + len(f)][::-1]; i += len(f)
        G.uvs = out
    put(f'S1_Glove_{k + 1}', 'CL_Nod', move(p + d.normalized() * REACH) @ q @ turn(-s * (-8 if k % 2 == 0 else -34), 'Y'))

# ───────── 2 Bigger vault: a steel door, 5 m across, on the side of the shell ─────────
VAULT = V((5.35, -3.05, 6.62)); OUT = V((.80, -.60, 0)); VAULTM = move(VAULT) @ aim(O, V((0, 0, 1)), OUT)
start(); lathe(OUT * -.55, OUT, [(0, 1.7), (.25, 2.25), (.42, 2.25), (.44, 2.5), (.92, 2.5), (1.0, 2.40), (1.02, 2.02), (.94, 1.98), (.94, 1.5), (1.04, 1.46), (1.06, .02)], 'steel', 44, True, lambda i, j: 'iron' if j in (1, 6, 7) else 'gold' if j == 2 else 'steel')
pins(OUT * .46, OUT, 2.23, 18, .13, 'gold'); u, v, w = frame(OUT); sticker(OUT * .52, OUT, 1.9, 1.9, 'dial', True)
for k in range(8): a = tau * (k + .5) / 8; d = u * cos(a) + v * sin(a); rod(d * 2.30 + OUT * .12, d * 2.72 + OUT * .12, .17, 'steel', 9, .03)
side = V((.6, .8, 0))
for z in (-1.1, 1.1): rod(side * 2.35 + Z * z + OUT * .25, side * 2.75 + Z * z + OUT * .0, .30, 'iron', 12, .04); beam(side * 2.4 + Z * z - OUT * .1, side * 1.4 + Z * z * .9 - OUT * 1.1, (.4, .3), 'iron', .04)
put('S2_Vault', 'CL_Nod', move(VAULT))
start(); rod(OUT * .45, OUT * .98, .26, 'gold', 14, .04); ring(OUT * .92, OUT, 1.12, .12, 'gold', 28, 8)
for k in range(5): a = tau * k / 5 + .3; d = u * cos(a) + v * sin(a); rod(OUT * .92, OUT * .92 + d * 1.42, .085, 'gold', 8); ball(OUT * .92 + d * 1.48, .17, 'red', 9, 6)
put('S2_Wheel', 'S2_Vault', move(VAULT))

# ───────── 3 Gold card: the shell is gold, wide open, with a fan of giant cards behind it ─────────
OPEN_GOLD = -80
start(); half(LOW, -1, 'goldout', 'pearl', 'gold'); lip(-1); put('S3_Shell', 'CL_Nod', move(HINGE))
JAWG = move(HINGE) @ turn(OPEN_GOLD, 'X'); empty('S3_Jaw', 'CL_Nod', JAWG)
start(); half(HIGH, 1, 'goldout', 'pearl', 'gold'); lip(1, .27); put('S3_Lid', 'S3_Jaw', JAWG); link('S3_Hat', HATMESH, 'S3_Jaw', on_lid(JAWG, OPEN_GOLD))
start(); hub = V((0, 5.5, 7.1)); lathe(hub + Y * .3, F, [(0, .7), (.1, .85), (.5, .85), (.6, .6)], 'gold', 20); rod(hub, V((0, 3.0, 5.35)), .22, 'gold', 10)
for k in range(7):
    a = radians((k - 3) * 15.5); d = V((sin(a), 0, cos(a))); u = V((cos(a), 0, -sin(a))); far = (9.35, 9.05)[k % 2]; c = V((0, 4.45 + .16 * (k % 2), 7.1)) + d * far
    pipe(smooth_line([hub, hub + d * 3.2 + Y * .1, V((0, 4.75, 7.1)) + d * 6.4, c + Y * .12]), .10, 'gold', 6)
    slab(c, u, d, F, rect(2.55, 3.8, .28, 3), .14, 'gold', .035); i = here(); r_ = rect(1, 1, .06, 2); G.vs.extend([c + F * .078 + u * 2.42 * x + d * 3.66 * y for x, y in r_]); face(list(range(i, here())), 'card', [(x + .5, y + .5) for x, y in r_], False)
put_world('S3_Cards', 'CL_Head', HEAD)

# ───────── 4 Coupons: a cash register, 6 m high, that spits out a strip down to the ground ─────────
REG = V((-7.05, -.55, 7.55)); REGM = move(REG) @ turn(-14, 'Z')
start(); first = here()
box(V((0, 0, .18)), (3.3, 2.7, .36), 'gold', .06); box(V((0, 0, .82)), (3.05, 2.45, .95), 'wood', .06); box(V((0, .1, 1.35)), (3.2, 2.5, .16), 'gold', .04)
slab(V((0, 0, 2.5)), Y, Z, X, [(-1.15, -1.1), (1.15, -1.1), (1.15, 1.35), (-.15, 1.35), (-.55, .85), (-1.0, -.35)], 2.95, 'orange', .10)
t = V((0, .45, 1.2)).normalized(); n = V((0, -t.z, t.y)); m = V((0, -.80, 2.72))
for j in range(4):
    for i in range(4): c = m + X * (i - 1.5) * .62 + t * (j - 1.5) * .37; rod(c - n * .05, c + n * .26, .07, 'steel', 6); lathe(c + n * .24, n, [(0, .19), (.05, .22), (.12, .20), (.13, .02)], ('cream', 'cream', 'cream', 'red')[i], 10)
box(V((0, .45, 4.15)), (2.7, 1.0, .85), 'gold', .08); box(V((0, -.06, 4.15)), (2.35, .10, .62), 'dark', .02); box(V((0, .45, 3.78)), (2.95, 1.25, .16), 'gold', .04)
for i in range(3): sign(V(((i - 1) * .78, -.13, 4.42)), F, .74, .40, 'coupon', .05, 'cream')
curl(V((-.62, .45, 4.95)), -1, .42, 'gold', .13); curl(V((.62, .45, 4.95)), 1, .42, 'gold', .13); star(V((0, .30, 5.32)), .56, 'xp')
rod(V((1.5, .1, 2.6)), V((1.95, .1, 2.6)), .16, 'steel', 10); pipe([V((1.90, .1, 2.6)), V((1.92, -.2, 3.2)), V((1.92, -.55, 3.75))], .09, 'steel', 7); ball(V((1.92, -.60, 3.85)), .20, 'red', 10, 6)
put('S4_Register', 'CL_Head', REGM)
start(); box(V((0, -.35, 0)), (2.7, 1.5, .10), 'wood', .02); box(V((0, -1.12, .22)), (2.85, .12, .56), 'gold', .03); ball(V((0, -1.22, .22)), .12, 'red', 8, 5)
for s in (-1, 1): box(V((s * 1.33, -.35, .18)), (.08, 1.5, .40), 'wood', .02)
for i in range(6): star(V(((i - 2.5) * .42, -.45 + .25 * (i % 2), .22)), .34, 'xp', (X, V((0, .5 * (-1) ** i, 1)).normalized(), V((0, -1, .5 * (-1) ** i)).normalized()))
put('S4_Drawer', 'S4_Register', REGM @ move((0, -.30, .62)))
start(); w = lambda x, y, z: REGM @ V((x, y, z)); rod(w(0, .4, .1), V((-3.7, .6, 5.1)), .26, 'gold', 12); rod(w(0, .9, .1), V((-3.7, 2.4, 5.1)), .20, 'gold', 10)
hang = smooth_line([w(1.2, -.55, 1.55 + 1.9), w(1.25, -1.35, 3.55), w(1.35, -1.95, 2.6), V((-5.1, -3.5, 7.4)), V((-3.85, -3.85, 4.6)), V((-3.62, -3.90, 3.4)), V((-3.60, -3.93, 2.2)), V((-3.60, -3.95, .75)), V((-3.5, -3.95, .22)), V((-3.0, -3.99, .16)), V((-2.5, -4.0, .30)), V((-2.9, -4.02, .46))], 5)
steps = [0]
for a, b in zip(hang, hang[1:]): steps.append(steps[-1] + (b - a).length)
count = round(steps[-1] / 1.55); side = V((-.72, .69, 0)); pts = [];
for i in range(count * 3 + 1):                                                  # equal steps along the line, three to a coupon
    s = steps[-1] * i / (count * 3); j = max(k for k in range(len(steps)) if steps[k] <= s + 1e-6); j = min(j, len(hang) - 2); pts.append(hang[j].lerp(hang[j + 1], (s - steps[j]) / (steps[j + 1] - steps[j])))
for k in range(count): ribbon(pts[3 * k:3 * k + 4], .82, 'coupon', side, .02, lambda u, s: (s, 1 - u), 'cream')
put_world('S4_Coupons', 'CL_Head', HEAD)

# ───────── 5 Rainy day fund: a see-through umbrella, upside down and full of coins ─────────
CUP = V((0, 4.4, 18.85)); start(); foot = V((0, 6.0, 6.2)); axis = (CUP - foot).normalized()
rod(foot, CUP - axis * .5, .15, 'gold', 10); rod(CUP - axis * .75, CUP + axis * .1, .30, 'steel', 12, .05, .20); ball(foot, .30, 'gold', 10, 6); beam(foot + axis * 1.7, V((0, 3.1, 5.45)), (.3, .3), 'gold', .04)      # the stand
top = CUP + Z * 4.1; rod(CUP, top, .11, 'steel', 10); rod(top - Z * .5, top + Z * .1, .19, 'gold', 12, .03)                                                                # and its own handle, on top now
pipe(smooth_line([top, top + V((0, 0, .75)), top + V((.30, 0, 1.30)), top + V((.92, 0, 1.38)), top + V((1.30, 0, .90)), top + V((1.32, 0, .45))]), .20, 'orange', 10)
def canopy(a, t): n = 8; dip = abs(sin(a * n / 2)); r = 4.25 * t * (1 - .07 * (1 - dip) * t); return CUP + V((r * cos(a), r * sin(a), 2.55 * t ** 2.1))
for k in range(8): a = tau * k / 8; pipe([canopy(a, t / 6) + Z * .02 for t in range(7)], [.075, .07, .07, .065, .06, .05, .04], 'navy', 5); ball(canopy(a, 1), .13, 'orange', 7, 5)
pipe([canopy(tau * i / 48, 1) for i in range(48)], .07, 'orange', 6, True); r = random.Random(8)
def heap(u, v): q = (1 - v) * .995; a = tau * u; p = canopy(a, .86 * q); return V((p.x, p.y, CUP.z + 1.75 + 1.15 * (1 - q * q)))
grid(heap, 30, 5, 'coin', lambda u, v: (.5 + .4 * (1 - v) * cos(tau * u), .5 + .4 * (1 - v) * sin(tau * u)))
for i in range(46):
    q = sqrt((i + .5) / 46) * .97; p = heap((i * .381966) % 1, 1 - q); n = V((r.uniform(-.6, .6), r.uniform(-.6, .6), 1)).normalized()
    if i % 6 == 3: star(p + Z * .16, .42, 'xp', frame(n)[:1] + (n, frame(n)[1]))
    else: lathe(p + Z * .04, n, [(0, .30), (.02, .34), (.09, .34), (.11, .30)], 'gold' if i % 2 else 'coin', 10)
put_world('S5_Umbrella', 'CL_Head', HEAD)
start()
for f in (False, True): grid(lambda u, v: canopy(tau * u, .02 + .98 * v), 48, 7, 'glass:glassy', flip=f)
put_world('S5_Glass', 'CL_Head', HEAD)

# ───────── 6 Dividend Day: a fountain of three golden shells. She sits on top in an evening gown ─────────
BOWL = [(8.35, 6.3, 1.9), (12.7, 4.7, 1.5), (16.5, 3.3, 1.2)]                   # edge height, radius, depth
SCALE6, SIT = .60, 18.55                                                        # her size up there, and the height of her neck
start(); lathe(Z * 5.2, Z, [(0, 2.4), (.2, 2.2), (.5, 1.2), (.9, .85), (1.2, 1.0), (1.35, .8), (5.0, .55), (5.3, .8), (5.5, .55), (9.3, .42), (9.6, .62), (9.8, .4), (11, .35)], 'gold', 24)


def scallop(a, n=13): return 1 + .035 * cos(a * n)
for z, R_, dep in BOWL:
    n = 52; ribs = lambda a, t: .11 * cos(a * 13) * t * t
    prof = lambda t: (t ** .8, -dep * (1 - t ** 2.2))
    grid(lambda u, v: (lambda a, q: V((R_ * q[0] * scallop(a) * cos(a), R_ * q[0] * scallop(a) * sin(a), z + q[1] + ribs(a, v) - .1)))(tau * u, prof(.06 + .94 * v)), n, 7, 'goldout', lambda u, v: (u, v), flip=True)
    grid(lambda u, v: (lambda a, q: V((R_ * .965 * q[0] * scallop(a) * cos(a), R_ * .965 * q[0] * scallop(a) * sin(a), z + q[1] + ribs(a, v) + .12)))(tau * u, prof(.45 + .55 * v)), n, 4, 'pearl', lambda u, v: (.5 + .45 * (.45 + .55 * v) * cos(tau * u), .5 + .45 * (.45 + .55 * v) * sin(tau * u)))
    pipe([V((R_ * scallop(a) * .985 * cos(a), R_ * scallop(a) * .985 * sin(a), z + ribs(a, 1) + .02)) for a in [tau * i / n for i in range(n)]], .13, 'gold', 6, True)
put_world('S6_Fountain', 'CL_Ground', O)
start(); r = random.Random(12)
for (z, R_, dep), n in zip(BOWL, (34, 20, 10)):                                 # each shell is full
    grid(lambda u, v: V((R_ * .86 * (1 - v * .98) * cos(tau * u), R_ * .86 * (1 - v * .98) * sin(tau * u), z - .30 + .06 * sin(u * tau * 7) * (1 - v) + .55 * v)), 36, 3, 'xp', lambda u, v: (.5 + .45 * (1 - v) * cos(tau * u), .5 + .45 * (1 - v) * sin(tau * u)))
    for i in range(n): a = i * 2.39996; q = R_ * .80 * sqrt((i + 3) / (n + 3)); w = V((r.uniform(-.5, .5), r.uniform(-1, 0), 1)).normalized(); star(V((q * cos(a), q * sin(a), z - .02 + .5 * (1 - q / R_))), r.uniform(.42, .62), 'xplight' if i % 3 == 0 else 'xp', (frame(w)[0], w, frame(w)[1]))
put_world('S6_XP', 'CL_Ground', O)
start(); FALLS = []
for lv, (z, R_, dep) in enumerate(BOWL[1:], 1):
    low = BOWL[lv - 1][0] - .1
    for i in range(0, 13, 1 if lv == 1 else 2):
        a = tau * (i + .5) / 13; d = polar(a); t = Z.cross(d); line = [d * (R_ * .93) + Z * (z - .05), d * (R_ * 1.02) + Z * (z + .02), d * (R_ * 1.10) + Z * (z - .45), d * (R_ * 1.14) + Z * (z - 1.4), d * (R_ * 1.16) + Z * low]; line = smooth_line(line, 2); ribbon(line, [.34 + .30 * (j / 8) ** .5 + .06 * (-1) ** j for j in range(9)], 'xp', t, .10, lambda u, s: (.2 + .6 * u, 1 - s), 'xplight'); FALLS.append((d * (R_ * 1.17), z - .3, low + .2, d))
put_world('S6_Falls', 'CL_Ground', O)
start(); DROP = 1.05                                                            # the stars on the falls. Move this part down by DROP and start again: a loop
for k, (p, top, low, d) in enumerate(FALLS):
    z = top - (k * .37) % DROP
    while z > low + DROP: a = z * 2.1 + k; u = Z.cross(d); star(V((p.x, p.y, z)) + u * .16 * sin(a) + d * .12, .30, 'xplight', (u * cos(a) + Z * sin(a), -d, Z * cos(a) - u * sin(a))); z -= DROP
put_world('S6_Stars', 'CL_Ground', O)
start()                                                                         # the gown: she sits on the edge, one leg over the other
lathe(V((0, 0, 16.5)), Z, [(-.2, 1.45), (.25, 1.5), (.6, 1.2), (.95, .78), (1.35, .72), (1.75, .95), (2.0, 1.02), (2.1, .8)], 'navy', 24, rep=2)
for s, dx, dz in ((-1, -.42, 0), (1, .30, .28)): pipe(smooth_line([V((dx, -.5, 16.75 + dz)), V((dx * 1.3, -2.1, 17.0 + dz)), V((dx * 1.1, -3.15, 16.75 + dz)), V((dx * .5, -3.55, 15.6 + dz)), V((dx * .2, -3.6, 14.6 + dz))], 2), [.72, .69, .65, .58, .53, .46, .38, .31, .25], 'navy', 12); ball(V((dx * .2, -3.85, 14.42 + dz)), (.20, .46, .16), 'gold', 10, 6, (X, V((0, 1, .45)).normalized(), V((0, -.45, 1)).normalized())); rod(V((dx * .2, -3.55, 14.5 + dz)), V((dx * .2, -3.5, 13.95 + dz)), .05, 'gold', 6)
def train(u, v): a = -pi * .15 + pi * 1.3 * u; q = 1.3 + 2.55 * v ** .8; return V((q * cos(a), q * sin(a), 17.35 - .75 * v + .10 * sin(a * 11) * v - (1.9 * max(0, v - .72) / .28)))
grid(train, 34, 7, 'navy', lambda u, v: (fold(u * 4 + 1e-6), v)); grid(lambda u, v: train(u, v) - Z * .05, 34, 7, 'red', lambda u, v: (fold(u * 4 + 1e-6), v), flip=True); pipe([train(i / 34, 1) for i in range(35)], .07, 'gold', 6)
for i in range(16): a = i * 2.39996; q = .3 + .65 * ((i * .618) % 1); p = train((i * .618) % 1, q); star(p + Z * .06, .15, 'glow', (X, V((0, .3, 1)).normalized(), V((0, 1, -.3)).normalized()), .15)
ring(V((0, 0, 17.55)), Z, .76, .10, 'gold', 22, 6)
put_world('S6_Gown', 'CL_Ground', O)
