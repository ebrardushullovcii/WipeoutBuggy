# Three babies are out. One is working, one has a break, and one wants to go home
# PLACE 1 230
W = weapon('roof-tower')
surfers([('Surfer_Aww', f) for f in (6, 13, 30, 42)] + [('Surfer_Swatted', f) for f in (1, 9)] + [('Surfer_Blasted', f) for f in (1, 7)], big=(1, 15))
breakers([('Breaker_Coochie', 3), ('Breaker_Coochie', 20)])
BIGGER = 1.7
_, mine = bring(HOME + '/day-out.blend', lambda n: n.startswith(('Day_', 'Seat_Back', 'Sign_Back')) and '_LOD' not in n)
_.hide_render = True
DAY = {o.name.split('.')[0]: o for o in mine}


def baby(name, clip_, f, q, a):
    M = Matrix.Translation(on(q)) @ T(r=(0, 0, a), s=BIGGER)
    put(still([DAY['Day_' + name]], clip_, f, DAY['Day_%s_Rig' % name]), M)
    return M


# both seats of level 5 are empty, and a sign says when they are back
for n, o in W.items():
    if o.type == 'MESH' and (n.startswith('Baby_') or n == 'Sign_Plate'): o.hide_render = True
SEAT = piece(W['BabySeat'], 'Baby_Suck', 1)
S.frame_set(1)
BACK = still([DAY['Sign_Back']], None, 1, DAY['Seat_Back'])
for m in BACK: m.transform(W['Sign'].matrix_local)
p, d, n = road(PL[0], PL[1])
bp = p + d * 3.0 - n * .6
s_ = spot(SPOTS_['BabySeat'][0])
BM = buggy(bp, yaw(-d) + 8, 0, -1, [(SEAT + BACK, s_ @ T((-.235, 0, 0))), (SEAT + BACK, s_ @ T((.235, 0, 0)))])
cam = on(p + d * 9.6 + n * 2.6, 3.3)
with D.libraries.load(ART + '/water-cannon/water-cannon.blend') as (a, b): b.objects = a.objects
A_ = on(p - d * 27 + n * 9.0)
DAD = [x for x in b.objects if x]
for x in DAD: ACT.objects.link(x)
bpy.context.view_layer.update()
M = Matrix.Translation(A_) @ T(r=(0, 0, yaw(bp - A_) + 4))
for x in DAD:
    if x.parent is None: x.matrix_world = M @ x.matrix_world
# at work: Riptide's baby has the tower breaker right where it wants him
q1, BQ = p + d * 1.9 + n * 2.3, on(p - d * 3.4 + n * 4.6)
B1 = baby('Riptide', 'Day_Fire', 6, q1, yaw(BQ - q1) + 0)
o = B1 @ V((0, -.30, .62))
t0 = BQ + Z * 2.05 + V(((o - BQ).x, (o - BQ).y, 0)).normalized() * .95
for i, u in enumerate((.32, .70)):
    q = o.lerp(t0, u) + Z * .8 * u * (1 - u)
    put(still([W['Shot_Riptide']], 'Shot_Fly', 1 + 4 * i, W['Shot']), Matrix.Translation(q) @ T(r=(-14 + 30 * u, 0, yaw(t0 - o)), s=.95 + .15 * i))
F1 = V(((o - BQ).x, (o - BQ).y, 0)).normalized()
S1 = V((F1.y, -F1.x, 0))
b = B()
b.mat = 'glow'
for k in range(10): a = tau * k / 10; b.tube([t0, t0 + (S1 * cos(a) + Z * sin(a)) * .32 + F1 * .10, t0 + (S1 * cos(a) + Z * sin(a)) * (.62 + .14 * (k % 2)) + F1 * .34], [.10, .065, .015], 'aqua', 7, sm=2, ends=True)
b.ball(t0, (.2, .2, .2), 'aqua', 10, 6)
b.make('Splash')
# a break: Glare's baby. And Gurgle's baby has had enough and toddles back to the car
q2, q3 = p + d * 4.2 - n * 3.0, p + d * 3.3 + n * 4.0
baby('Glare', 'Day_Stand', 45, q2, yaw(cam - q2) - 22)
baby('Gurgle', 'Day_Walk', 4, q3, yaw(bp - q3) + 12)
free = [q1, q2, q3, bp, BQ]
for q, k, f, r in ((p + d * .8 - n * 4.6, 'Surfer_Aww', 13, 20), (p - d * 1.6 - n * 4.6, 'Surfer_Aww', 6, 20), (p + d * 1.0 - n * 5.8, 'Surfer_Aww', 42, 20)):
    q = on(q)
    put(ACTS[k, f], Matrix.Translation(q) @ T(r=(0, 0, yaw(cam - q) + r)))
put(ACTS['Breaker_Coochie', 20], Matrix.Translation(BQ) @ T(r=(0, 0, yaw(o - BQ))))
crowd(p - d * 7, -d, 34, 7, 12, keep=lambda q: (q - A_).xy.length > 5.2, look=tuple(p), bigs=.07)
camera(cam, on(p + d * 1.8 + n * .35, 1.5), 24)
render()
