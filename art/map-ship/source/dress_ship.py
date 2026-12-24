# The big pieces: hull, funnel, slide, cabins, bottle, gate, and what floats around the ship. Runs inside dress.py.
tree = lambda name: BVHTree.FromPolygons([v.co.copy() for v in data.objects[name].data.vertices], [tuple(q.vertices) for q in data.objects[name].data.polygons])
# ================================================================ the hull: white, a blue stripe, red below, and a row of round windows
co = [v.co.copy() for v in data.objects['Ship side'].data.vertices]; faces = [tuple(q.vertices) for q in data.objects['Ship side'].data.polygons]; walls = [f for f in faces if min(co[i].z for i in f) < -5]
segs = [(co[f[3]], co[f[2]]) if co[f[3]].z > co[f[0]].z else (co[f[0]], co[f[1]]) for f in walls]; P = [a for a, b in segs]; nP = len(P)
def outward(i): a, b = P[i], P[(i + 1) % nP]; t = (b - a); t.z = 0; o = V((t.y, -t.x, 0)).normalized(); return o
flip = -1 if sum(outward(i).dot(V((*P[i].xy, 0))) for i in range(nP)) < 0 else 1; OUTS = [outward(i) * flip for i in range(nP)]; OUT = [(OUTS[i] + OUTS[i - 1]).normalized() for i in range(nP)]
run = np.r_[0, np.cumsum([(P[(i + 1) % nP].xy - P[i].xy).length for i in range(nP)])]; around = run[-1]
def hull(u, z, off=.12):
    """A point on the ship's side, u metres round it from the start."""
    u %= around; i = min(int(np.searchsorted(run, u, 'right')) - 1, nP - 1); f = (u - run[i]) / max(1e-6, run[i + 1] - run[i]); j = (i + 1) % nP; q = P[i].lerp(P[j], f); o = OUT[i].lerp(OUT[j], f).normalized(); return V((q.x + o.x * off, q.y + o.y * off, z)), o, P[i].z * (1 - f) + P[j].z * f
def hull_at(x, y): i = min(range(nP), key=lambda i: (P[i].xy - V((x, y)).xy).length); return run[i]
way = 1 if (P[1] - P[0]).normalized().dot(Z_x := V((0, 0, 1)).cross(OUTS[0])) > 0 else -1      # +1: going round is going right, for somebody who looks at the ship from outside
b = Batch('keep'); bands = [(-3., 2.4, 'c7402f'), (2.4, 3.1, white), (3.1, 9.9, white), (9.9, 11.2, teal), (11.2, 99., white)]
for i in range(nP):
    j = (i + 1) % nP
    for lo, hi, c in bands:
        a0, a1, b0, b1 = min(lo, P[i].z), min(hi, P[i].z), min(lo, P[j].z), min(hi, P[j].z)
        if a1 - a0 < .02 and b1 - b0 < .02: continue
        q = [P[i] + OUT[i] * .06, P[j] + OUT[j] * .06]; f = [V((*q[0].xy, a0)), V((*q[1].xy, b0)), V((*q[1].xy, b1)), V((*q[0].xy, a1))]; b.add(f, [(0, 1, 2, 3)] if flip * (1 if way > 0 else 1) and (f[1] - f[0]).cross(f[2] - f[0]).dot(OUTS[i]) > 0 else [(3, 2, 1, 0)], c)
names_ = []                                                               # the name, as big as it fits: both sides, both ends
for x, y, text, size, most in ((-20, 174, 'UNSINKABLE 7', 5.6, 90), (-20, -174, 'UNSINKABLE 7', 5.6, 90), (262, 145, 'UNSINKABLE 7', 5., 60), (262, -145, 'UNSINKABLE 7', 5., 60), (-330, 0, 'UNSINKABLE 7', 5.4, 84), (100, 174, 'EVERYONE ON HOLIDAY SINCE 1987', 2.8, 84), (100, -174, 'EVERYONE ON HOLIDAY SINCE 1987', 2.8, 84), (-120, 174, 'ICEBERGS: PLEASE KNOCK', 2.8, 70), (-120, -174, 'ICEBERGS: PLEASE KNOCK', 2.8, 70)):
    u0 = hull_at(x, y); words(b, text, lambda u, w: hull(u0 + way * u, 6.5 + w, .16)[0], size, navy if size > 4 else coral, most, 1.5); names_.append((u0, min(most, k.width(text, size)) / 2 + 3))
gang_u = [hull_at(x, sd * 190) for x, sd in d.gangways]; round_ = lambda a, c: min((a - c) % around, (c - a) % around); quiet = np.arange(0, around, 7.5)
for u in quiet:
    q, o, z = hull(u, 6.6)
    if z < 12.8 or any(round_(u, a) < w for a, w in names_): continue
    k.porthole(b, q, V((0, 0, 1)).cross(o), .95, '1d4256' if rng.random() < .8 else 'ffd98a')
look('Hull paint', b, k.enamel, deco)
# ---- on the hull's edge, outside the net: flagpoles, and lifeboats on cranes
b = Batch(); poles = []; step = around / round(around / 26)
for i in range(round(around / 26)):
    q, o, z = hull(i * step, 0, -.45)
    ok = z > 12.8 and not (abs(q.y) < 30 and abs(q.x) > 200); poles.append((q, z) if ok else None)
for a, c, i in zip(poles, poles[1:] + poles[:1], range(999)):
    if a: b.pole((*a[0].xy, a[1]), (*a[0].xy, a[1] + 5.6), .11, white, .07, 7); b.ball((*a[0].xy, a[1] + 5.7), .2, gold, 7, 4)
    if a and c and (a[0] - c[0]).length < 34: k.pennants(b, (*a[0].xy, a[1] + 5.4), (*c[0].xy, c[1] + 5.4), 1.3, 1.25, 2.6, .035, i)
look('Hull flags', b, k.cloth, deco)
b = Batch(); k.boat_hanging(b, 'ALSO UNSINKABLE'); boat = None; hung = []
for x in (-240, -140, -90, 30, 82, 132, 246): hung += [(x, 1), (x, -1)]
for x, sd in hung:
    u = hull_at(x, sd * 176); q, o, z = hull(u, 0, -1.)
    if any(round_(u, a) < 32 for a in gang_u) or z < 12.8: continue
    t = atan2(o.y, o.x) - pi / 2; at = (*q.xy, z)
    if boat is None: boat = look('Lifeboat on cranes', b, k.enamel, deco, at, t)
    else: again(boat, 'Lifeboat on cranes', deco, at, t)
# ================================================================ the funnel wears a captain's cap, and counts
fx, fy, fr, fh = d.funnel; F = lambda a, r, z: V((fx + r * cos(a), fy + r * sin(a), d.DECK + z)); b = Batch('keep'); cap = V((fx, fy, d.DECK))
k.lathe(b, [(fr + .08, -2), (fr + .08, 33.), (fr + .1, 33.), (fr + .1, 34.2), (fr + .1, 34.2), (fr + .1, 51.8), (fr + .1, 53.), (fr + .1, 53.), (fr + .1, 57.)], 48, [white, white, gold, coral, coral, coral, gold, white, white], cap)
for z in (4, 12, 20, 28): k.lathe(b, [(fr + .1, z), (fr + .16, z + .1), (fr + .16, z + .5), (fr + .1, z + .6)], 48, 'e3e7e4', cap)
k.lathe(b, [(fr + .3, 56.4), (fr + 1.5, 57.2), (fr + 1.5, 61.6), (fr + 1.7, 61.8), (fr + 1.7, 62.4)], 48, [navy, navy, gold, gold], cap)          # the cap: band, braid, a big soft top
k.lathe(b, [(fr + 1.7, 62.4), (fr + 5.2, 65.6), (fr + 5.6, 67.), (fr + 4.6, 68.6), (fr + 0., 70.2), (6, 71.2), (0, 71.4)], 48, [white, white, 'fbf4e4', white, white, white], cap)
front = radians(-8); n = 30                                               # its peak shades the counter
for lift, c in ((0, '17263c'), (-.7, '0f1a2b')):
    rows = [[F(front + t, fr + 1.3 + q * 8.5 * cos(t * 1.12) ** .8, 57.6 + lift - q * 2.1) for t in np.linspace(-1.35, 1.35, n)] for q in (0, .35, .7, 1.)]; old = b.sheet; b.sheet = 'both'; b.rows(rows, c, True); b.sheet = old
b.sheet = 'both'; b.rows([[F(front + t, fr + 1.3 + (8.5 + .02) * cos(t * 1.12) ** .8, 57.6 - 2.1 + h) for t in np.linspace(-1.35, 1.35, n)] for h in (-.75, .05)], gold, True); b.sheet = 'keep'
R_ = lambda a, w, r=fr + 1.5: F(a, r, w); star = [(3. * (1 if i % 2 == 0 else .52) * sin(tau * i / 16), 3. * (1 if i % 2 == 0 else .52) * cos(tau * i / 16)) for i in range(16)]
for i in range(16): p0, p1 = star[i], star[(i + 1) % 16]; b.add([R_(front, 59.6, fr + 2.5), F(front + p0[0] / 14.6, fr + 1.62, 59.6 + p0[1]), F(front + p1[0] / 14.6, fr + 1.62, 59.6 + p1[1])], [(0, 2, 1)], [gold, 'e0a21c'][i % 2])
words(b, '7', lambda u, w: F(front + u / 15.6, fr + 2.62 - .0, 59.6 + w), 2.6, navy)
for face in (front, front + pi):                                          # the counter, for the deck and for whoever comes from the race
    S = lambda u, w, o=.16: F(face + u / fr, fr + .1 + o, w); W = 15.5
    old = b.sheet; b.sheet = 'keep'
    for i in range(16): u0, u1 = -W + 2 * W * i / 16, -W + 2 * W * (i + 1) / 16; b.add([S(u0, 35.2, .1), S(u1, 35.2, .1), S(u1, 50.6, .1), S(u0, 50.6, .1)], [(0, 1, 2, 3)], 'fff4dc')
    words(b, 'DAYS SINCE WE SANK', lambda u, w: S(u, 48.2 + w), 2.5, navy, 28, 1.5)
    for i in range(4): u0 = -4 + 2 * i; b.add([S(u0, 36.2, .14), S(u0 + 2, 36.2, .14), S(u0 + 2, 46.2, .14), S(u0, 46.2, .14)], [(0, 1, 2, 3)], navy)
    words(b, '0', lambda u, w: S(u, 41.2 + w, .22), 7.6, white, None, 1.2); b.add([S(-4, 41.1, .24), S(4, 41.1, .24), S(4, 41.3, .24), S(-4, 41.3, .24)], [(0, 1, 2, 3)], '0b1526')
    for sd in (-1, 1): words(b, 'SO FAR' if sd < 0 else 'SO GOOD', lambda u, w: S(sd * 9.6 + u, 41.2 + w), 1.7, coral, 9, 1.5); b.sheet = old
if True:                                                                  # King Kelvin does the dishes. He waves, then he hides
    face = radians(18); r = fr + .1; W = lambda u, w, o=0.: F(face + u / r, r + o, w); q = W(0, 5.8, .02); right = V((-sin(face), cos(face), 0)); out = V((cos(face), sin(face), 0)); T = lambda u, w, o=0.: q + right * u + V((0, 0, w)) + out * o
    k.porthole(b, T(0, 0, .15), right, 2.5, '9fd3d8', gold, False); b.sheet = 'both'
    king = np.load(HERE / 'king-window.npz'); kv = king['v'].astype(float) * (.47, .3, .47); b.sheet = 'keep'
    Plain_ = k.Plain.add; Plain_(b, [T(q[0] + .55, q[2] - .95, .75 - q[1]) for q in kv], [tuple(int(i) for i in f) for f in king['t']], [(q / 255.) ** 2.2 for q in king['c'].astype(float)], True)
    for i in range(22): b.ball(T(rng.uniform(-2.0, 2.0), -1.75 + rng.uniform(-.25, .3), rng.uniform(.5, 1.3)), rng.uniform(.22, .46), 'f4feff', 8, 5)
    b.sheet = 'keep'; words(b, 'KITCHEN', lambda u, w: W(u, 9.6 + w, .1), 1.15, navy, None, 1.); words(b, 'DISHES TO GO: 40 412', lambda u, w: W(u, 1.9 + w, .1), .62, coral, None, 1.)
look('Funnel and cap', b, k.enamel, deco)
b = Batch(); [b.ball((fx - 4 - i * 6.5, fy + 2 + 1.8 * i, d.DECK + 74 + i * 5.2 + (i % 2) * 1.5), (3.6 + i * 1.5, 3.2 + i * 1.4, 2.8 + i * 1.1), ['ffffff', 'f7f3ea'][i % 2], 14, 8) for i in range(6)]; look('Funnel steam', b, k.puff, far)
# ---- the slide: struts to the funnel, waves on its outer rim, and which way is up
b = Batch(); turn_ = [(m_, *(lambda a: (a, d.DECK + d.SLIDE_UP * m_))(radians(d.SLIDE_END) - max(0, d.SLIDE_RISE / d.SLIDE_UP - m_) / d.SLIDE_R)) for m_ in np.arange(d.SLIDE_FOOT / d.SLIDE_UP + 13, d.SLIDE_RISE / d.SLIDE_UP, 7.)]
for m_, a, z in turn_:
    e = V((cos(a), sin(a), 0)); c = V((fx, fy, 0)); b.pole(c + e * (fr - .2) + V((0, 0, z - 7.5)), c + e * 24.5 + V((0, 0, z - 1.0)), .42, coral, .34, 9); b.pole(c + e * (fr - .2) + V((0, 0, z - 1.7)), c + e * 25.5 + V((0, 0, z - 1.3)), .3, white, .3, 8)
look('Slide struts', b, k.enamel, deco)
# ================================================================ the cabins, four storeys of balconies. The plain houses inside only stop the car
for o in [o for o in data.objects if o.name.startswith('Cabin house')]: o.data.name = 'Cabin house Solid'; o.name = 'Cabin house Solid'
kinds_ = []
for i, c in enumerate((coral, teal)): b = Batch(); k.cabin(b, c, i); kinds_.append(b)
first = {}
for i, (x, y, z, a) in enumerate(plan['cabins']):
    j = i % 2; t = radians(a); 
    if j not in first: first[j] = look('Cabin %d' % j, kinds_[j], k.enamel, deco, (x, y, z), t)
    else: again(first[j], 'Cabin %d' % j, deco, (x, y, z), t)
# ================================================================ the bottle that never broke
ax = V((cos(ba), sin(ba), 0)); sx = V((-sin(ba), cos(ba), 0)); o_ = V((x0, y0, bz + 3.6)); B_ = lambda u, a, r: o_ + ax * u + (sx * cos(a) + V((0, 0, 1)) * sin(a)) * r; b = Batch('keep')
for sd in (1, -1):
    mid_ = pi / 2 - sd * .62
    for i in range(12): a0, a1 = mid_ - 1.0 + 2. * i / 12, mid_ - 1. + 2. * (i + 1) / 12; f = [B_(-25.6, a0, 4.27), B_(-15.2, a0, 4.27), B_(-15.2, a1, 4.27), B_(-25.6, a1, 4.27)]; b.add(f, [(0, 1, 2, 3) if (f[1] - f[0]).cross(f[2] - f[0]).dot(f[0] - o_ - ax * -25) > 0 else (3, 2, 1, 0)], 'fff1cf')
    for w0, text, size, c in ((1.75, 'NEVER', 2.1, navy), (-.75, 'BROKE', 2.1, coral), (-2.9, 'EST. 1987', .9, navy)): words(b, text, lambda u, w: B_(-20.4 - sd * u, mid_ + sd * (w + w0) / 4.35, 4.34), size, c, 9.4, .8)
k.lathe(bb := Batch('keep'), [(1.75, 0), (1.95, .5), (1.75, 1.)], 14, gold); look('Bottle label', b, k.enamel, deco)
# ================================================================ the gate, and one kicker that hangs over the edge of a wave gets a foot
x, y = plan['gate']; b = Batch()
for sd in (-1, 1):
    for i in range(10): b.box((x, y + sd * 15, 15 + 2 * i), (3.12, 3.12, 1.98), navy if i % 2 else white, 0, .02)
    b.ball((x, y + sd * 15, 37.), 1.5, gold, 12, 8); k.life_ring(b, (x + 1.62, y + sd * 15, 29), (0, 1, 0), (0, 0, 1), 1.5, .38); k.life_ring(b, (x - 1.62, y + sd * 15, 29), (0, -1, 0), (0, 0, 1), 1.5, .38)
b.box((x, y, 37.4), (1.6, 26, 4.2), navy, 0, .15); b.box((x, y, 37.4), (1.7, 25.2, 3.5), 'fff4dc', 0, .1); b.box((x, y, 34.7), (3.14, 33.2, 1.5), coral, 0, .05)
words(b, 'LEAVING SO SOON?', lambda u, w: (x + .9, y + u, 37.4 + w), 2.0, navy, 23.5); words(b, 'WELCOME ABOARD', lambda u, w: (x - .9, y - u, 37.4 + w), 2.2, coral, 23.5)
for i in range(13): b.box((x, y - 13 + 2.1 * i + .4, 33.1), (1.1, 1., 2.52), white, 0, .02)
look('Gate', b, k.enamel, deco)
b = Batch(); shape = [v.co.copy() for v in data.objects['Kicker'].data.vertices]
for o in [o for o in data.objects if o.name.startswith('Kicker')]:
    for i in range(36):
        q = [o.matrix_world @ V((13.4 * cos(tau * j / 36), 13.4 * sin(tau * j / 36), -.74)) for j in (i, i + 1)]; h_ = [ht(*v.xy) for v in q]
        if max(v.z - h for v, h in zip(q, h_)) > .02: b.add([V((*q[0].xy, h_[0] - .15)), V((*q[1].xy, h_[1] - .15)), q[1], q[0]], [(0, 1, 2, 3)], navy)
look('Kicker foot', b, k.enamel, deco)
b = Batch('keep'); prof = [(12.6, -.1), (12, .02), (10.9, .24), (9.8, .54), (8.7, .92), (7.6, 1.37), (6.5, 1.88), (5.6, 2.32), (4.2, 2.32)]; n = 72      # kickers are beach balls, half sunk into the deck
for i in range(n):
    t0, t1 = tau * i / n, tau * (i + 1) / n; c = ball[i // 12]; seam = i % 12 in (0, 11); q = lambda r, z, t: V((r * cos(t), r * sin(t), z))
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): k.Plain.add(b, [q(r0, z0, t0), q(r0, z0, t1), q(r1, z1, t1), q(r1, z1, t0)], [(0, 1, 2, 3)], navy if r0 == 5.6 else rgb(c) * (.72 if seam else 1.), True)
b.add([(4.2 * cos(tau * i / 36), 4.2 * sin(tau * i / 36), 2.32) for i in range(36)], [tuple(range(36))], cream); words(b, 'JUMP', lambda u, w: (u, w, 2.35), 1.9, coral, 6.6)
shown = None
for o in [o for o in data.objects if o.name.startswith('Kicker') and o.get('solid') == 1]:
    shown = shown or look('Beach ball', b, k.enamel, deco); q = shown if 'used' not in shown else again(shown, 'Beach ball', deco, (0, 0, 0)); shown['used'] = 1; q.matrix_world = o.matrix_world.copy()
b = Batch('keep'); hull_ = tree('Lifeboat')                                # letters on the upside-down lifeboats
for sd in (1, -1):
    def on_boat(u, w): x_, y_ = sd * u, -sd * (4.7 - w * 1.); hit = hull_.ray_cast(V((x_, y_, 9)), V((0, 0, -1)))[0]; return V((x_, y_, (hit.z if hit else 0) + .05))
    words(b, 'ALSO UNSINKABLE', on_boat, 1.75, white, 17, .7)
first_ = None
for o in [o for o in data.objects if o.name.startswith('Lifeboat') and o.get('solid') == 1]:
    if first_ is None: first_ = look('Boat letters', b, k.enamel, deco)
    q = first_ if first_.matrix_world.translation.length == 0 and 'used' not in first_ else again(first_, 'Boat letters', deco, (0, 0, 0)); first_['used'] = 1; q.matrix_world = o.matrix_world.copy()
# ================================================================ flags from the funnel to the rest of the ship, and what became of the first six
b = Batch(); top = V((fx, fy, d.DECK + 71.5))
for i, (q, sag) in enumerate((((plan['gate'][0], 15, 38.4), 7), ((plan['gate'][0], -15, 38.4), 7), ((*hull(hull_at(-110, 176), 0, -.5)[0].xy, 22), 12), ((*hull(hull_at(-110, -176), 0, -.5)[0].xy, 22), 14), ((*hull(hull_at(-250, 150), 0, -.5)[0].xy, 22), 9), ((*hull(hull_at(-250, -150), 0, -.5)[0].xy, 22), 9))): k.pennants(b, top, q, sag, 2.1, 4., .05, i)
for x, sd in ((-110, 1), (-110, -1), (-250, 1), (-250, -1)): q = hull(hull_at(x, sd * (176 if x > -200 else 150)), 0, -.5)[0]; b.pole((*q.xy, 13), (*q.xy, 22.4), .3, white, .2, 9); b.ball((*q.xy, 22.6), .4, gold, 8, 5)
look('Long flags', b, k.cloth, deco)
for i, (x, y, t, tilt, dz) in enumerate(((560, 420, 2.4, .25, 4), (150, 640, -1.0, .4, -8), (-420, 560, 1.4, .3, 6), (-760, -60, 1.9, -.2, 0), (-330, -600, 5.6, .35, -10), (420, -560, 3.4, -.3, 4))): b = Batch(); k.wreck(b, str(i + 1), tilt, i); look('Wreck %d' % (i + 1), b, k.enamel, far, (x, y, dz), t)
for i in range(3):
    b = Batch(); k.cloud(b, i); at = [(1500 * cos(t), 1500 * sin(t), rng.uniform(170, 420), t + pi / 2, rng.uniform(1.3, 2.1)) for t in [tau * (i + 3 * j) / 15 + rng.uniform(-.1, .1) for j in range(5)]]; o = look('Cloud %d' % i, b, k.puff, far, at[0][:3], at[0][3], at[0][4]); [again(o, 'Cloud %d' % i, far, q[:3], q[3], q[4]) for q in at[1:]]
print('BIG PIECES done', flush=True)
