# Two towers, two washing lines, and everybody who walked into them. Same place and towers as the picture of the lightning link
# PLACE 1 230
from mathutils.bvhtree import BVHTree
W = weapon('static-cling'); TOE = [('Surfer_Cling_Toe', f) for f in (1, 14, 28, 40)]; SHORTS = [('Surfer_Cling_Shorts', f) for f in (4, 12, 20)]; PLOP = [('Surfer_Plop', f) for f in (24, 33)]
surfers(TOE + SHORTS + PLOP, big=(1, 15)); breakers([('Breaker_Cling', 20)])
A_, B_ = [on(D.objects['TowerSquare_%02d' % i].matrix_world.translation) for i in (6, 8)]; mid = (A_ + B_) / 2; u = (B_ - A_).cross(Z).normalized(); side = (B_ - A_).normalized()
C = on(mid - u * 14.5); cam = on(C - u * 8.6 + side * .4, 5.6)


def tower(file, keep, p):
    """A finished tower on its square, turned to the car. Returns its shape, so the line can end on the wall."""
    with D.libraries.load(ART + '/' + file) as (a, b): b.objects = [n for n in a.objects if keep(n)]
    obs = [x for x in b.objects if x]; M = Matrix.Translation(p) @ T(r=(0, 0, yaw(C - p))); vs, fs = [], []
    for x in obs:
        if x.name not in ACT.objects: ACT.objects.link(x)
    bpy.context.view_layer.update()
    for x in obs:
        if x.parent is None or x.parent not in obs: x.matrix_world = M @ x.matrix_world
        x.hide_render = x.type != 'MESH'
    bpy.context.view_layer.update()
    for x in obs:
        if x.type == 'MESH': k = len(vs); vs += [x.matrix_world @ v.co for v in x.data.vertices]; fs += [[k + i for i in q.vertices] for q in x.data.polygons]
    return BVHTree.FromPolygons(vs, fs)


towers = [tower('lightning-tower/lightning-tower.blend', lambda n: n.startswith('LW_'), A_), tower('freezer/freezer.blend', lambda n: n.startswith(('Core_', 'Cap_', 'Bill_')), B_)]
place = T((0, .30, 2.18), (0, 0, 180)); BM = buggy(C, yaw(u), 0, 0, [(fresh(W['FluffCat'], 'Fluff_Zap', 3), place)]); PAW = weapon('lightning-link', LAST)
for x in W.values(): x.hide_render = False


def link(c, wall, p, high, catch, sag):
    """One line from a balloon to the paw on the tower, and what hangs on it: (how far along, what, clip, frame)."""
    a = BM @ place @ W['Cling_Spot_%d' % c].matrix_world.translation; d = V((p.x - a.x, p.y - a.y, 0)).normalized(); hit_ = wall.ray_cast(V((a.x, a.y, p.z + high)), d)[0]; e = hit_ or p + Z * high
    put([m for m in fresh(PAW['Link_Paw'], 'Paw_Knead', 5) if 'Balloon' not in m.name or 'Balloon_%d' % c in m.name], Matrix.Translation(e) @ T(r=(0, 0, yaw(-d)), s=1.5)); e = e - d * .6
    heavy = [t for t, what, *_ in catch if what == 'breaker']
    at = lambda t: a.lerp(e, t) - Z * (sag * 4 * t * (1 - t) + sum(.75 * max(0, 1 - abs(t - h) / .22) for h in heavy)); n = round((e - a).length / 2); tile = D.objects['ClingLine_%d' % c] if 'ClingLine_%d' % c in D.objects else W['ClingLine_%d' % c]
    for i in range(n):
        q0, q1 = at(i / n), at((i + 1) / n); x = D.objects.new('line', tile.data); ACT.objects.link(x); x.matrix_world = Matrix.Translation(q0) @ (q1 - q0).to_track_quat('-Y', 'Z').to_matrix().to_4x4() @ T(s=(1.1, (q1 - q0).length / 2, 1.1))
    peg = {k: [m for m in fresh(W['ClingPeg'], 'Peg_Hold', k) if 'Bow' not in m.name or 'Bow_%d' % c in m.name] for k in (4, 18, 32)}
    for k, (t, what, f) in enumerate(catch):
        q = at(t); face = yaw(cam - q); size = 2.0 if what == 'breaker' else 1.55; tilt_ = (6, -5, 3)[k % 3]; G = Matrix.Translation(q) @ T(r=(0, tilt_, face + U(-14, 14)), s=size); put(peg[(4, 18, 32)[k % 3]], G); grip = G @ T((0, 0, -1.02), s=1 / size)
        if what == 'sock': put(fresh(W['OddSock'], 'Sock_Flap', f), grip)
        elif what == 'breaker': put(ACTS['Breaker_Cling', f], grip)
        else: put(ACTS[what, f], grip @ T(r=(0, 0, U(-24, 24))))
    return at


L1 = link(1, towers[0], A_, 5.4, [(.20, 'sock', 9), (.34, 'Surfer_Cling_Toe', 1), (.47, 'Surfer_Cling_Shorts', 12), (.62, 'Surfer_Cling_Toe', 28), (.76, 'Surfer_Cling_Shorts', 4)], .30)
L2 = link(2, towers[1], B_, 5.4, [(.22, 'Surfer_Cling_Toe', 14), (.37, 'Surfer_Cling_Shorts', 20), (.55, 'breaker', 20), (.72, 'Surfer_Cling_Toe', 40), (.85, 'sock', 30)], .30)
seen = [L1(t) for t in (.3, .5, .7)] + [L2(t) for t in (.3, .5, .7)]
for k, q in enumerate((on(L1(.40) - u * 2.6), on(L2(.44) - u * 2.4))): seen.append(q); put(ACTS[PLOP[k]], Matrix.Translation(q) @ T(r=(0, 0, yaw(cam - q) + 20 - 40 * k)))
crowd(mid - u * 1, u, 50, 9, 17, keep=lambda q: all((q - z).xy.length > 1.8 for z in seen) and (q - A_).xy.length > 4.6 and (q - B_).xy.length > 4.6, look=tuple(C), bigs=.08)
camera(cam, on(C + u * 9, 3.0) + side * .4, 21); render()
