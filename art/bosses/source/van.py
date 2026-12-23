"""PARTY WAVE, the surf van. Forward is -Y, metres, origin on the ground between the axles."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

T0 = time.time()
AX, WX, WR = 3.65, 2.62, 1.5          # axle y, wheel centre x, wheel radius
P_ = {}


def paints():
    p = P_
    def add(k, *a, **q): p[k] = Paint('SV ' + k, *a, **q); return p[k]
    pl = projector('l', (3, 0, 4.9), (0, 1, 0), Z, 12, 6.6, 3.2); pr = projector('r', (-3, 0, 4.9), (0, -1, 0), Z, 12, 6.6, 3.2)
    pf = projector('f', (0, -5, 4.9), X, Z, 6.4, 6.6, 3.4); pb = projector('b', (0, 5, 4.9), -X, Z, 6.4, 6.6, 3.4)
    pt = projector('t', (0, 0, 7.9), X, -Y, 6, 11.4, 2.4)
    pt.matrix_basis = Matrix((X * 6, V((0, 0, -2.4)), V((0, -11.4, 0)))).transposed().to_4x4(); pt.matrix_basis.translation = V((0, 0, 7.9))
    bpy.context.view_layer.update()
    b = add('body', 'e8371f', .3, wear=.55, grain=.55, shade=(1.6, 3.6, '7a1a1c', .55))
    b.decal('van_ends', pf, .5).decal('van_ends', pb, .5).decal('van_side_l', pl, .42).decal('van_side_r', pr, .42).decal('van_roof', pt, .8)
    b.decal('van_party', projector('pl', (3, 0, 4.42), (0, 1, 0), Z, 3.06, 2.19, 1.6), .5).decal('van_party', projector('pr', (-3, 0, 4.42), (0, -1, 0), Z, 3.06, 2.19, 1.6), .5)
    add('navy', '1b3354', .42, .15, wear=.8, wear_col='7f96ad', grain=.6)
    add('ram', '20395c', .38, .35, wear=1, wear_col='a9bccb', grain=.7).decal('hazard', projector('hz', (0, -6.6, 1.5), X, Z, 6.6, 1.5, 3), .35, mode='MIX', strength=0)
    add('gold', 'ffae1f', .3, .35, wear=.5, grain=.5)
    add('cream', 'fff0d2', .38, wear=.35, wear_col='c9a878', grain=.4)
    add('tooth', 'fff3d4', .3, wear=.6, wear_col='c99f62', grain=.7, ao=.8)
    add('red', 'ee3a22', .38, wear=.4, grain=.5)
    add('teal', '10aeb0', .36, wear=.45, grain=.5)
    add('orange', 'ff7a22', .38, wear=.4, grain=.5)
    add('tire', '262a33', .82, wear=.75, wear_col='6d6964', grain=.6, bump=.12, bump_scale=9)
    add('steel', 'b9c3c9', .26, .85, wear=.4, grain=.4)
    add('dark', '141a26', .6, wear=.3, wear_col='3d4a60', grain=.4)
    add('pink', 'ff3f8e', .5, wear=0, grain=.5)
    add('cabin', '7a2468', .6, wear=.2, grain=.6, ao=.5)
    add('foam', 'ffb91f', .55, wear=.35, wear_col='ffe08a', grain=.6, ao=.75)
    add('wood', 'a9682f', .62, wear=.6, wear_col='e0a765', grain=1.2)
    add('rope', 'e2bd80', .8, wear=.4, grain=.8)
    add('soap', 'f4fbff', .35, wear=0, grain=.12, ao=.45)
    add('plaster', 'f2b98c', .7, wear=.2, grain=.4)
    for i in range(4): add('eyes%d' % i, 'ffcf55', .22, wear=0, grain=.1, ao=.35).decal('van_eyes%d' % i, projector('e%d' % i, (0, -4.9, 5.86), X, Z, 5.02, 2.11, 3), .2)
    add('sign', '141a26', .4, wear=.2, grain=.1).decal('van_sign', projector('s', (0, -5, 7.42), X, Z, 4.05, .73, 4), .5)
    add('sticker', 'ffb41c', .5, wear=.3).decal('van_sticker', projector('st', (0, 6, 6.05), -X, Z, 2.75, 1.01, 3), .5)
    add('plate', 'fff0cf', .5, wear=.3).decal('van_plate', projector('pp', (0, 6, 1.75), -X, Z, 1.6, .6, 3), .5)
    add('emblem', 'ee3a22', .35, wear=.2).decal('emblem', projector('em', (0, -6.5, 1.75), X, Z, 1.5, 1.5, 4), .3)
    add('board1', 'ffb52a', .3, wear=.4); add('board2', '18b5b0', .3, wear=.4); add('board3', 'ff6a4a', .3, wear=.4)
    return {k: v.finish() for k, v in p.items()}


# ------------------------------------------------------------------ body field
def shell(P):
    x, y, z = P
    up = np.maximum(z - F(4.6), 0)
    t = np.clip(up / F(3.6), 0, 1)
    xs = x / (1 - F(.12) * t ** F(1.6))
    ys = y - F(.21) * up * np.clip(-y / F(4), 0, 1) + F(.07) * up * np.clip(y / F(4), 0, 1)
    a = rbox((0, 0, 4.95), (3.0, 5.35, 3.2), 1.0)((xs, ys, z))
    b = rbox((0, 0, 3.05), (3.1, 5.5, 1.1), .5)((x, y, z))
    return smin(a, b, F(.5))


shell.box = (np.array((-3.25, -5.75, 1.7)), np.array((3.25, 5.75, 8.3)))


def on(fn, box=None):
    """Turn a function into a primitive with bounds."""
    fn.box = tuple(np.array(b, float) for b in box) if box else shell.box
    return fn


def inlay(o2, axis, side, depth, box):
    """Region between the surface and depth below it, inside a 2D outline."""
    return on(lambda P: np.maximum(np.maximum(o2(P), -(shell(P) + F(depth))), -side * P[axis]), box)


def slab(o2, axis, side, lo, hi, r, box):
    """Plate that follows the bodywork from lo to hi metres off the surface."""
    return on(lambda P: smax(smax(o2(P), np.maximum(shell(P) - F(hi), F(lo) - shell(P)), F(r)), -side * P[axis] + F(.2), 0), box)


DOOR = (0, 4.58, 1.62, 2.38, .32)   # centre y, centre z, half y, half z, corner radius
PANES = [[(.14, 5.02), (2.3, 5.12), (2.42, 5.4), (2.3, 6.62), (2.1, 6.74), (.14, 6.74)]]


def pane(P, grow=0):
    return poly2(np.abs(P[0]), P[2], PANES[0]) - F(grow)


def build_body(M):
    pr = [('+', shell, 0)]
    for s in (-1, 1):
        for y in (-AX, AX): pr.append(('-', cyl((s * 2.75, y, WR), 0, 1.84, 1.35, .12), .14))
    door = on(lambda P: rect2(P[1], P[2], *DOOR), ((-3.4, -1.8, 2), (3.4, 1.8, 7.2)))
    pr.append(('-', door, .06))
    pr.append(('-', rbox((0, 0, 4.6), (2.5, 2.2, 2.42), .3), .02))
    pr.append(('-', inlay(lambda P: pane(P, .07), 1, -1, .16, ((-2.7, -6, 4.8), (2.7, -3.6, 7))), .03))
    # grille mouth
    pr.append(('-', inlay(lambda P: rect2(P[0], P[2], 0, 3.72, 1.42, .52, .4), 1, -1, .3, ((-1.7, -6, 3), (1.7, -4.4, 4.5))), .05))
    # portholes
    for s in (-1, 1):
        for y in (-3.5, 3.5):
            pr.append(('-', inlay(lambda P, y=y: np.sqrt((P[1] - F(y)) ** 2 + (P[2] - F(6.05)) ** 2) - F(.62), 0, s, .14, ((2 if s > 0 else -3.3, y - .9, 5.2), (3.3 if s > 0 else -2, y + .9, 6.9))), .03))
        # seams
        for y in (-2.02, 2.02):
            pr.append(('-', inlay(lambda P, y=y: np.abs(P[1] - F(y)) - F(.028), 0, s, .06, ((1 if s > 0 else -3.3, y - .1, 1.8), (3.3 if s > 0 else -1, y + .1, 7.9))), .02))
    pr.append(('-', on(lambda P: np.maximum(np.abs(P[2] - F(7.02)) - F(.03), -(shell(P) + F(.05)))), .02))
    ax, d = sculpt(pr, (-3.35, -5.8, 1.6), (3.35, 5.8, 8.35), .06)
    o = field_mesh('SV_S01_Body', ax, d, 9200, M['body'])
    me = o.data; me.materials.append(M['cabin']); me.materials.append(M['dark'])
    for f in me.polygons:
        c, n = f.center, f.normal
        if abs(c.y) < 2.2 and 2.1 < c.z < 7.05 and (abs(c.x) < 2.56): f.material_index = 1
        elif c.z < 3.5 and min(abs(c.y - AX), abs(c.y + AX)) < 1.86 and (V((0, c.y - math.copysign(AX, c.y), c.z - WR)).length < 1.86 and abs(c.x) < 3.02): f.material_index = 2
        elif abs(c.x) < 1.4 and 3.2 < c.z < 4.24 and c.y < -5 and float(shell([np.array([v], F) for v in c])[0]) < -.1: f.material_index = 2
    # the beaten body keeps the same faces, only pushed in
    q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = 'SV_S23_Body'; bpy.context.scene.collection.objects.link(q)
    co = np.empty(len(q.data.vertices) * 3, F); q.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    for c, r, dv in [((2.9, -3.9, 5.0), 1.1, (-.42, .05, 0)), ((-2.9, 3.3, 4.6), 1.35, (.5, 0, 0)), ((-1.9, -5.3, 4.5), .9, (.05, .42, 0)), ((1.4, .6, 8.1), 1.5, (0, 0, -.42)), ((-1.8, -2.6, 8), 1.2, (0, 0, -.36)), ((2.6, 4.9, 6.6), 1.2, (-.3, -.4, 0)), ((-3, -2.4, 6.9), .9, (.32, 0, -.1)), ((1.9, 5.4, 3), .8, (0, -.3, 0))]:
        w = np.clip(1 - np.linalg.norm(co - np.array(c, F), axis=1) / r, 0, 1); w = w * w * (3 - 2 * w)
        co += w[:, None] * np.array(dv, F)
    q.data.vertices.foreach_set('co', co.ravel()); q.data.update()
    q.data.normals_split_custom_set_from_vertices([v.normal for v in q.data.vertices])
    return [o, q]


def doors(M):
    out = []
    for s, tag in ((1, 'L'), (-1, 'R')):
        bx = ((2 if s > 0 else -3.4, -1.9, 2), (3.4 if s > 0 else -2, 1.9, 7.3))
        for nm, zc, zh in (('Ramp', 3.94, 1.70), ('Hatch', 6.315, .625)):
            f = on(lambda P, zc=zc, zh=zh: smax(np.maximum(rect2(P[1], P[2], 0, zc, 1.57, zh, .27), np.abs(shell(P) + F(.13)) - F(.16)), F(1.8) - s * P[0], 0), bx)
            pr = [('+', f, 0)]
            if nm == 'Ramp':  # step grooves inside
                for i in range(6):
                    pr.append(('-', on(lambda P, i=i: np.maximum(np.abs(P[2] - F(2.65 + i * .52)) - F(.05), shell(P) + F(.2)), bx), .02))
            o = solid('x', pr, 1200 if nm == 'Ramp' else 480, M['body'], .045, box=bx)
            o.data.materials.append(M['navy'])
            for q in o.data.polygons:
                if q.normal.x * s < -.4: q.material_index = 1
            m = Mesh()
            if nm == 'Ramp':
                for i in range(5):
                    z = 2.92 + i * .52; m.box((s * (2.74 + .035 * (z < 4.2)), 0, z), (.05, 1.32, .055), M['gold'], .03)
                for y in (-.62, .62): m.tube([(s * 3.05, y - .22, 5.28), (s * 3.2, y - .2, 5.28), (s * 3.2, y + .2, 5.28), (s * 3.05, y + .22, 5.28)], .055, M['gold'], 8)
                z = 2.3; hinge = (s * 2.95, 0, 2.26)
            else:
                m.tube([(s * 3.02, -.5, 5.86), (s * 3.16, -.46, 5.86), (s * 3.16, .46, 5.86), (s * 3.02, .5, 5.86)], .05, M['navy'], 8)
                hinge = (s * 2.72, 0, 6.93)
            k = m.build('k'); o = join('SV_S0123_%s_%s' % (nm, tag), [o, k])
            out.append(pivot(o, hinge)); o['bone'] = '%s_%s' % (nm.lower(), tag)
    # frame around each opening
    m = Mesh()
    for s in (-1, 1):
        ring = []
        for a in range(40):
            t = tau * a / 40; e = 7; c, q = cos(t), sin(t); r = (abs(c) ** e + abs(q) ** e) ** (-1 / e)
            y, z = r * c * (DOOR[2] + .1), DOOR[1] + r * q * (DOOR[3] + .08)
            ring.append(surf_x(y, z, s, .0))
        m.tube(ring, .095, M['gold'], 8, closed=True)
    o = m.build('SV_S0123_Door_Frames'); out.append(o)
    return out


def surf_x(y, z, s=1, off=0):
    lo, hi = 1.0, 4.5
    for _ in range(24):
        c = (lo + hi) / 2
        if float(shell([np.array([v], F) for v in (c, y, z)])[0]) < off: lo = c
        else: hi = c
    return V((s * lo, y, z))


def surf_y(x, z, s=-1, off=0):
    lo, hi = 2.0, 7.5
    for _ in range(24):
        c = (lo + hi) / 2
        if float(shell([np.array([v], F) for v in (x, s * c, z)])[0]) < off: lo = c
        else: hi = c
    return V((x, s * lo, z))


def surf_z(x, y, off=0):
    lo, hi = 5.0, 9.5
    for _ in range(24):
        c = (lo + hi) / 2
        if float(shell([np.array([v], F) for v in (x, y, c)])[0]) < off: lo = c
        else: hi = c
    return V((x, y, lo))


def face(M):
    out = []
    bx = ((-2.7, -6, 4.8), (2.7, -3.6, 7))
    for i in range(4):
        o = solid('SV_S%d_Eyes' % i, [('+', on(lambda P: smax(np.maximum(pane(P, .05), P[1]), np.abs(shell(P) + F(.13)) - F(.05), F(.03)), bx), 0)], 420, M['eyes%d' % i], .045, box=bx)
        out.append(o)
    m = Mesh()
    for s in (-1, 1):  # window rubber
        q = [surf_y(s * x, z, -1, -.0) for x, z in curve([(.1, 5.0), (1.2, 5.0), (2.36, 5.06), (2.52, 5.4), (2.38, 6.66), (2.14, 6.82), (1.1, 6.82), (.1, 6.82)], 3, True)]
        m.tube(q, .085, M['navy'], 8, closed=True)
        h = surf_y(s * 2.12, 3.72)
        m.lathe(h + Y * .35, -Y, [(0, .62), (.3, .64), (.5, .6), (.58, .54)], M['gold'], 22, cap=False)
        m.lathe(h + Y * .2, -Y, [(0, .56), (.33, .53)], M['navy'], 22)
        for a in range(8):
            t = tau * a / 8; m.bolt(h + V((cos(t) * .6, -.13, sin(t) * .6)), -Y, .05, M['navy'])
    for i in range(-3, 4):  # grille bars
        x = i * .38; h = .5 - .1 * abs(i) / 3 - (.1 if abs(i) == 3 else 0); y = surf_y(x, 3.72).y
        m.tube([(x, y + .1, 3.72 - h), (x, y - .02, 3.72 - h * .6), (x, y - .05, 3.72), (x, y - .02, 3.72 + h * .6), (x, y + .1, 3.72 + h)], (.085, .1), M['gold'], 8)
    for s in (-1, 1):  # portholes
        for y in (-3.5, 3.5):
            c = surf_x(y, 6.05, s); n = (surf_x(y, 6.4, s) - surf_x(y, 5.7, s)); ax = V((s * n.z, 0, -s * n.x)).normalized()
            m.lathe(c - ax * .06, ax, [(0, .74), (.1, .76), (.16, .7), (.16, .6), (0, .58)], M['gold'], 24, cap=False)
            m.lathe(c - ax * .16, ax, [(0, .62), (.05, .5), (.09, .001)], M['dark'], 20, cap=False)
            m.tube([c + ax * .02 + V((0, -.32, .1)), c + ax * .03 + V((0, -.1, .33))], .03, M['cream'], 6)
            for a in range(6): t = tau * a / 6 + .3; m.bolt(c + ax * .09 + V((0, cos(t) * .66, sin(t) * .66)) - V((s * n.x / n.z * -sin(t) * .66 * s, 0, 0)), ax, .05, M['navy'])
    out.append(m.build('SV_S0123_Trim'))
    m = Mesh()  # lamps
    for s in (-1, 1):
        h = surf_y(s * 2.12, 3.72); m.ball(h + V((0, -.12, 0)), (.5, .16, .5), M['amber'], 20, 8)
    out.append(m.build('SV_S012_Headlights'))
    # brow visors: the van's eyebrows
    for s, tag in ((1, 'L'), (-1, 'R')):
        m = Mesh(); hy = surf_y(s * 1.25, 6.9).y
        rows = []
        for i in range(9):
            t = i / 8; x = .16 + 2.45 * t; r = .62 * sin(pi * min(1, .28 + t * .62)) ** .6
            c = V((s * x, hy + .02 + .16 * t * t, 6.96)); d = V((0, -1, -.22)).normalized()
            rows.append((c + d * r * .75, d * r, V((0, d.z, -d.y)) * .13))
        m.loft(rows, M['navy'], 14, k=.75)
        edge = [r[0] + r[1] * .98 for r in rows]; m.tube(edge, .075, M['gold'], 8)
        for i in (1, 3, 5, 7): m.bolt(rows[i][0] + Z * .12, Z, .08, M['gold'])
        o = m.build('SV_S0123_Brow_' + tag); o['bone'] = 'brow_' + tag; out.append(pivot(o, (s * 1.3, hy, 6.96)))
    m = Mesh()  # destination sign
    y0 = surf_y(0, 7.42).y
    m.box((0, y0 + .02, 7.42), (2.16, .34, .46), M['navy'], .12); m.box((0, y0 - .32, 7.42), (2.03, .05, .37), M['sign'], .02)
    o = m.build('SV_S0123_Sign'); out.append(o); o['bone'] = 'sign'; pivot(o, (0, y0 + .2, 7.0))
    m = Mesh()
    for i in range(13):
        for z in (6.97, 7.87): m.ball((-2.04 + .34 * i, y0 - .32, z), .075, M['amber'], 6, 3)
    k = m.build('b'); pivot(k, o.location); out[-1] = join('SV_S0123_Sign', [o, k]); out[-1]['bone'] = 'sign'
    return out


def armour(M):
    """Heavy bolted plates. Front corners fall off as it takes damage."""
    out = []
    def plate(name, s, pts, bolts, bone=None, tris=420):
        ys = [p[0] for p in pts]; zs = [p[1] for p in pts]
        bx = ((1.8 if s > 0 else -3.6, min(ys) - .2, min(zs) - .2), (3.6 if s > 0 else -1.8, max(ys) + .2, max(zs) + .2))
        o = solid('p', [('+', slab(lambda P: poly2(P[1], P[2], pts, .06), 0, s, -.05, .13, .1, bx), 0)], tris, M['navy'], .045, box=bx)
        m = Mesh()
        for y, z in bolts: c = surf_x(y, z, s, .1); m.bolt(c, (s, 0, 0), .1, M['gold'])
        o = join(name, [o, m.build('b')]); out.append(o)
        if bone: o['bone'] = bone
        c = surf_x(sum(ys) / len(ys), sum(zs) / len(zs), s); pivot(o, c); return o
    for s, tag in ((1, 'L'), (-1, 'R')):
        # upper guards over the front and back wheels
        F1 = [(-5.05, 3.62), (-1.95, 3.62), (-1.95, 4.2), (-2.35, 4.62), (-4.75, 4.62), (-5.05, 4.3)]
        B1 = [(-y, z) for y, z in F1]
        plate('SV_%s_Guard_Front_%s' % ('S01' if s > 0 else 'S012', tag), s, F1, [(-4.75, 3.85), (-2.2, 3.85), (-4.6, 4.38), (-2.6, 4.38), (-3.5, 4.4)], 'guard_front_' + tag)
        plate('SV_%s_Guard_Rear_%s' % ('S012' if s > 0 else 'S01', tag), s, B1, [(4.75, 3.85), (2.2, 3.85), (4.6, 4.38), (2.6, 4.38), (3.5, 4.4)], 'guard_rear_' + tag)
    # fender arches
    m = Mesh()
    for s in (-1, 1):
        for y in (-AX, AX):
            q = [];
            for i in range(17):
                t = pi * (-.02 + 1.04 * i / 16); q.append((s * 3.08, y + 1.9 * cos(t), WR + 1.9 * sin(t)))
            m.tube(q, (.26, .12), M['navy'], 10, axis=X, k=.8)
            m.tube([(s * 3.33, a[1], a[2]) for a in q], .05, M['gold'], 6)
    # sills with step bars and the frame underneath
    for s in (-1, 1):
        m.tube([(s * 3.02, -1.75, 2.0), (s * 3.02, 1.75, 2.0)], (.17, .15), M['navy'], 10, k=.7)
        m.tube([(s * 1.15, -5.3, 1.62), (s * 1.15, 5.4, 1.62)], (.24, .3), M['dark'], 8, k=.6)
    for y in (-AX, AX):
        m.tube([(-2.1, y, WR), (2.1, y, WR)], .2, M['dark'], 10); m.ball((0, y, WR), (.46, .4, .44), M['gold'], 14, 8)
        for s in (-1, 1):
            m.tube([(s * 1.45, y, 1.5), (s * 1.45, y, 2.6)], .1, M['steel'], 8)
            m.tube([(s * 1.45 + cos(t) * .24, y + sin(t) * .24, 1.62 + t * .026) for t in np.arange(0, 4 * tau, tau / 7)], .06, M['red'], 4)
    m.box((0, 0, 1.75), (1.5, 1.8, .22), M['dark'], .1)
    out.append(m.build('SV_S0123_Chassis'))
    return out


def wheels(M):
    m = Mesh(); w = .72
    m.lathe((0, 0, 0), X, [(-w + .1, .86), (-w, 1.0), (-w + .02, 1.2), (-w + .16, 1.34), (w - .16, 1.34), (w - .02, 1.2), (w, 1.0), (w - .1, .86)], M['tire'], 30, cap=False)
    N = 12
    for i in range(N):
        for s in (-1, 1):
            t = tau * (i + (.5 if s > 0 else 0)) / N; R = Matrix.Rotation(-t, 3, 'X')
            m.box(R @ V((s * .36, 0, 1.4)), (.33, .23, .13), M['tire'], .05, R @ Matrix.Rotation(s * .3, 3, 'Z'))
            m.box(R @ V((s * .69, 0, 1.24)), (.07, .21, .16), M['tire'], .04, R @ Matrix.Rotation(s * .35, 3, 'Y'))
    m.lathe((0, 0, 0), X, [(.5, .9), (w - .02, .92), (w + .05, .87), (w + .02, .78), (.44, .7)], M['gold'], 28, cap=False)
    m.lathe((0, 0, 0), X, [(.44, .72), (.48, .4), (.62, .34), (.8, .3), (.88, .2), (.9, .001)], M['red'], 20, cap=False)
    m.lathe((0, 0, 0), X, [(-.5, .9), (-.3, .3), (-.3, .001)], M['dark'], 16, cap=False)
    for i in range(5):
        t = tau * i / 5; d = V((0, cos(t), sin(t))); e = V((0, -sin(t), cos(t)))
        m.loft([(d * .28 + X * .6, e * .17, X * .1), (d * .55 + X * .62, e * .12, X * .09), (d * .8 + X * .66, e * .16, X * .07)], M['cream'], 8, k=.6)
    for i in range(10):
        t = tau * i / 10 + .3; m.bolt((w + .03, cos(t) * .84, sin(t) * .84), X, .05, M['navy'])
    o = m.build('SV_S0123_Wheel_FL'); out = [o]
    for nm, s, y in (('FL', 1, -AX), ('FR', -1, -AX), ('RL', 1, AX), ('RR', -1, AX)):
        if nm != 'FL': o = out[0].copy(); o.name = 'SV_S0123_Wheel_' + nm; bpy.context.scene.collection.objects.link(o); out.append(o)
        o.location = (s * WX, y, WR); o.rotation_euler.z = 0 if s > 0 else pi; o['bone'] = 'wheel_' + nm
    return out


def ram(M):
    """A bulldog underbite on two pistons."""
    prof = [(-6.95, .5), (-6.55, .42), (-6.12, .62), (-6.0, 1.5), (-6.12, 2.5), (-6.4, 2.86), (-6.78, 2.78), (-6.62, 2.3), (-6.55, 1.7), (-6.66, 1.1)]
    def blade(P):
        x, y, z = P; ax = np.abs(x)
        yy = y - F(.075) * ax * ax * F(.55) + F(0) * z
        return smax(poly2(yy, z + F(.03) * ax, prof, .05), ax - F(3.28), F(.25))
    on(blade, ((-3.4, -7.2, .2), (3.4, -5, 3.1)))
    pr = [('+', blade, 0)]
    for s in (-1, 1): pr.append(('+', cone((s * 1.15, -6.2, 1.6), (s * 1.15, -5.7, 1.62), .42, .34), .15))
    o = solid('b', pr, 2300, M['ram'], .055, box=((-3.5, -7.3, .2), (3.5, -5.2, 3.1)))
    m = Mesh()
    Yf = lambda x: .041 * x * x
    lip = [(x, -7.0 + Yf(x), .62 - .03 * abs(x)) for x in np.linspace(-3.2, 3.2, 27)]
    for i in range(26):  # striped rubber lip
        m.tube(lip[i:i + 2], .27, M['cream' if (i // 2) % 2 else 'red'], 10, axis=Z, cap=i in (0, 25))
    top = [(x, -6.6 + Yf(x), 2.84 - .03 * abs(x)) for x in np.linspace(-3.15, 3.15, 15)]
    m.tube(top, (.2, .1), M['gold'], 8, axis=Y)
    for s in (-1, 1):
        for x in (.5, 1.25):
            m.tube([(s * x, -6.6 + Yf(x), 2.75), (s * x, -6.64 + Yf(x), 3.1), (s * x, -6.62 + Yf(x), 3.42)], [(.3, .2), (.25, .18), (.1, .07)], M['tooth'], 10, axis=X, k=.7)
        for i in range(4): m.bolt((s * (.98 + i * .68), -6.62 + Yf(.98 + i * .68), 1.45), -Y, .13, M['gold'])
        m.tube([(s * 1.15, -5.9, 1.62), (s * 1.15, -4.0, 1.62)], .17, M['steel'], 12)
    m.lathe((0, -6.5, 1.72), -Y, [(0, .78), (.2, .8), (.26, .72)], M['gold'], 28, cap=False); m.lathe((0, -6.5, 1.72), -Y, [(.1, .74), (.2, .74)], M['emblem'], 28)
    o = join('SV_S0123_Ram', [o, m.build('r')]); o['bone'] = 'ram'; out = [pivot(o, (0, -5.4, 1.62))]
    def tusk(s, broke):
        q = Mesh(); x = 2.3; b = V((s * x, -6.6 + Yf(x), 2.7))
        pts = [(0, 0, 0), (s * .1, -.1, .5), (s * .16, -.14, 1.0), (s * .1, -.05, 1.5), (-s * .02, .1, 1.9)]; rs = [.44, .42, .34, .2, .03]
        if broke: pts, rs = pts[:3], [.44, .42, .36]
        c = curve([(*p, r) for p, r in zip(pts, rs)], 3); q.tube([b + V(p[:3]) for p in c], [max(p[3], .02) for p in c], M['tooth'], 14)
        q.lathe(b - Z * .05, Z, [(0, .52), (.1, .55), (.22, .5)], M['gold'], 16)
        if broke: q.lathe(b + V(pts[2]) - Z * .03, Z, [(0, .3), (.16, .22), (.05, .12), (.13, .001)], M['tooth'], 7, cap=False, flat=True)
        return q
    for s, tag, st in ((1, 'L', 'S0123'), (-1, 'R', 'S01')):
        o = tusk(s, False).build('SV_%s_Tusk_%s' % (st, tag)); o['bone'] = 'ram'; out.append(pivot(o, (0, -5.4, 1.62)))
    o = tusk(-1, True).build('SV_S23_Tusk_R_Broken'); o['bone'] = 'ram'; out.append(pivot(o, (0, -5.4, 1.62)))
    m = Mesh()  # sleeves the pistons slide through
    for s in (-1, 1): m.lathe((s * 1.15, -5.35, 1.62), Y, [(0, .3), (.1, .33), (1.6, .33), (1.7, .28)], M['gold'], 14)
    out.append(m.build('SV_S0123_Ram_Sleeves'))
    return out


def engine(M):
    out = []; m = Mesh(); y = 5.45
    # radiator surround
    fr = [(-1.95, 2.35), (1.95, 2.35), (2.15, 2.6), (2.15, 4.9), (1.85, 5.25), (-1.85, 5.25), (-2.15, 4.9), (-2.15, 2.6)]
    m.tube([(a, y + .42, b) for a, b in curve(fr, 4, True)], (.42, .24), M['navy'], 10, axis=Y, k=.7, closed=True)
    m.tube([(a, y + .84, b) for a, b in curve(fr, 4, True)], .06, M['gold'], 6, closed=True)
    m.box((0, y + .1, 3.8), (2.1, .3, 1.4), M['dark'], .1)
    for a, b in fr: m.bolt((a, y + .84, b), Y, .12, M['gold'])
    for s in (-1, 1): m.lathe((s * 1.02, y + .44, 3.8), Y, [(0, .98), (.2, 1.0), (.26, .92)], M['steel'], 26, cap=False)
    for z in (2.72, 4.88): m.tube([(-1.8, y + .55, z), (1.8, y + .55, z)], .09, M['steel'], 8)
    # bumper with plate, and the sticker nobody should have printed
    m.tube([(-2.9, y + .15, 1.75), (-2.5, y + .5, 1.75), (2.5, y + .5, 1.75), (2.9, y + .15, 1.75)], (.34, .16), M['navy'], 10, axis=Z, k=.7)
    m.box((0, y + .7, 1.75), (.84, .05, .34), M['plate'], .02)
    ys = surf_y(0, 6.05, 1).y; m.box((0, ys + .04, 6.05), (1.42, .1, .54), M['sticker'], .03, (.07, 0, 0))
    out.append(m.build('SV_S0123_Engine'))
    for st, mat in (('S012', 'hot'), ('S3', 'dark')):
        q = Mesh(); q.box((0, y + .42, 3.8), (2.0, .06, 1.34), M[mat], .02)
        for s in (-1, 1):
            for z in np.linspace(2.75, 4.85, 8): q.tube([(s * .1, y + .5, z), (s * 1.95, y + .5, z)], .055, M['pink' if st == 'S012' else 'dark'], 6)
        out.append(q.build('SV_%s_Core' % st))
    for s, tag in ((1, 'L'), (-1, 'R')):
        q = Mesh(); q.ball((0, .1, 0), (.24, .2, .24), M['gold'], 12, 6)
        for i in range(5):
            t = tau * i / 5; d = V((cos(t), 0, sin(t))); e = V((-sin(t), 0, cos(t)))
            q.loft([(d * r + Y * (.05), (e * cos(a) + Y * sin(a)) * w, (Y * cos(a) - e * sin(a)) * .035) for r, w, a in ((.15, .1, .8), (.4, .2, .7), (.68, .24, .55), (.84, .16, .45))], M['cream'], 8, k=.8)
        o = q.build('SV_S0123_Fan_' + tag); o.location = (s * 1.02, y + .62, 3.8); o['bone'] = 'fan_' + tag; out.append(o)
    for s, tag in ((1, 'L'), (-1, 'R')):  # stacks
        q = Mesh(); x = s * 2.85
        pts = curve([(s * 1.9, y + .2, 2.5), (s * 2.6, y + .35, 2.6), (x, y + .35, 3.2), (x, y + .3, 5), (x, y + .2, 7), (x, y + .22, 8.4), (x + s * .1, y + .5, 9.0)], 5)
        q.tube(pts, .25, M['steel'], 14); e = V(pts[-1]); d = (e - V(pts[-2])).normalized()
        q.lathe(e - d * .1, d, [(0, .28), (.25, .34), (.5, .5), (.56, .5), (.5, .42), (.2, .25), (.2, .001)], M['gold'], 18, cap=False)
        for z in (3.9, 6.2): q.lathe((x, y + .32 - (z - 3.9) * .05, z), Z, [(-.14, .32), (.14, .32)], M['navy'], 14)
        o = q.build('SV_S0123_Stack_' + tag); o['bone'] = 'stack_' + tag; out.append(pivot(o, (x, y + .3, 3.0)))
    return out


def surfboard(m, c, L, W, M1, M2, R, fin=True, navy=None):
    rows = []
    for t in np.linspace(-1, 1, 13):
        w = W * max(0.0, 1 - abs(t) ** 2.6) ** .62 * (1 - .1 * t); h = .1 * max(.12, 1 - t ** 4); z = .32 * abs(t) ** 3
        rows.append((V(c) + R @ V((0, t * L, z)), R @ V((max(w, .012), 0, 0)), R @ V((0, 0, h))))
    m.loft(rows, M1, 14, k=.8)
    m.tube([r[0] + r[2] * .93 for r in rows[1:-1]], [(W * .26, .03)] * 11, M2, 5, axis=R @ X)
    if fin:
        for x in (-.4, 0, .4):
            b = V(c) + R @ V((x * W, L * .72 + abs(x) * -.3, .02)); m.loft([(b, R @ V((0, .3, 0)), R @ V((.045, 0, 0))), (b + R @ V((0, .18, .34)), R @ V((0, .18, 0)), R @ V((.03, 0, 0))), (b + R @ V((0, .4, .6)), R @ V((0, .05, 0)), R @ V((.015, 0, 0)))], navy, 8)


def roof(M):
    out = []; m = Mesh(); zt = lambda x, y: surf_z(x, y).z
    for s in (-1, 1):  # rack
        for x in (1.05, 2.25):
            q = [(s * x, yy, zt(s * x, yy) + .3) for yy in (-2.6, -1, 1, 3, 4.4)]; m.tube(curve(q, 3), .075, M['navy'], 8)
        for yy in (-2.2, .6, 3.6):
            m.tube([(s * .95, yy, zt(s * .95, yy) + .32), (s * 2.35, yy, zt(s * 2.3, yy) + .34)], .07, M['navy'], 8)
            for x in (1.05, 2.25): m.tube([(s * x, yy, zt(s * x, yy) - .1), (s * x, yy, zt(s * x, yy) + .32)], .08, M['gold'], 8)
    # loud hailers
    for s in (-1, 1):
        b = V((s * 1.95, -3.3, zt(s * 1.9, -3.3)))
        m.tube([b, b + Z * .5], .1, M['navy'], 8)
        d = V((s * .12, -1, .1)).normalized(); c = b + Z * .72
        m.lathe(c + d * -.75, d, [(0, .001), (.02, .26), (.35, .28), (.5, .2), (.8, .26), (1.15, .42), (1.42, .68), (1.5, .72), (1.46, .62), (1.1, .34), (.85, .12), (.85, .001)], M['orange'], 20, cap=False)
        m.lathe(c + d * .64, d, [(0, .56), (.08, .73), (.14, .73), (.12, .6)], M['cream'], 20, cap=False)
    out.append(m.build('SV_S0123_Roof'))
    for tag, st, x, y, L, a, b, yaw, bone in (('A', 'S01', 1.65, .75, 2.75, 'board1', 'red', .03, 'board_A'), ('B', 'S012', -1.65, .55, 2.95, 'board2', 'cream', -.04, 'board_B'), ('C', 'S0', 1.62, .9, 2.45, 'board3', 'cream', -.05, 'board_C')):
        q = Mesh(); z = zt(x, y) + (.5 if tag != 'C' else .82); R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(.06 * (1 if x > 0 else -1), 3, 'Y')
        surfboard(q, (x, y, z), L, .68, M[a], M[b], R, navy=M['navy'])
        for yy in (-1.3, 1.3) if tag == 'B' else ((-1.2, 1.4) if tag == 'C' else ()):
            zz = z + (.16); q.tube([(x - .85, y + yy, zz - (.5 if tag == 'B' else .8)), (x - .6, y + yy, zz - .02), (x, y + yy, zz + .02), (x + .6, y + yy, zz - .02), (x + .85, y + yy, zz - (.5 if tag == 'B' else .8))], (.09, .035), M['red'], 6, axis=Y)
        o = q.build('SV_%s_Board_%s' % (st, tag)); o['bone'] = bone; out.append(pivot(o, (x, y, z)))
    return out


def shaka(M):
    """Rooftop hand on a spring. Shaka while cruising, fist when it is about to ram."""
    out = []; b = V((0, 2.5, surf_z(0, 2.5).z)); m = Mesh()
    m.lathe(b - Z * .1, Z, [(0, .85), (.22, .82), (.34, .6), (.4, .4)], M['navy'], 24)
    for i in range(8): t = tau * i / 8; m.bolt(b + V((cos(t) * .7, sin(t) * .7, .16)), Z, .07, M['gold'])
    out.append(m.build('SV_S0123_Shaka_Base'))
    m = Mesh(); h = b + Z * 1.15
    m.tube([b + V((cos(t) * .36, sin(t) * .36, .25 + t * .9 / (4 * tau))) for t in np.arange(0, 4 * tau, tau / 10)], .08, M['steel'], 6)
    m.lathe(h, Z, [(-.05, .5), (.05, .62), (.55, .66), (.65, .56)], M['navy'], 24); m.lathe(h, Z, [(.42, .69), (.56, .69)], M['gold'], 24)
    c = h + Z * 1.35
    pr = [('+', rbox(c, (.86, .42, .78), .36), 0)]
    for i in range(3):
        x = -.56 + i * .5
        pr.append(('+', chain([c + V((x, -.05, .55)), c + V((x, -.42, .72)), c + V((x, -.62, .38)), c + V((x, -.5, .02))], [.29, .3, .28, .24], .06), .05))
    o = solid('h', pr, 1900, M['foam'], .035)
    o = join('SV_S0123_Shaka', [o, m.build('c')]); o['bone'] = 'shaka'; out.append(pivot(o, b + Z * .25))
    # thumb and little finger. Thumb on +X
    p0 = c + V((.62, -.08, -.25)); t = solid('SV_S0123_Shaka_Thumb', [('+', chain([p0, p0 + V((.55, 0, .3)), p0 + V((.98, .02, .82)), p0 + V((1.16, .04, 1.3))], [.36, .34, .3, .24], .05), 0)], 460, M['foam'], .04)
    t['bone'] = 'thumb'; out.append(pivot(t, p0))
    p1 = c + V((-.78, -.08, .45)); t = solid('SV_S01_Shaka_Pinky', [('+', chain([p1, p1 + V((-.4, 0, .45)), p1 + V((-.68, .02, 1.0)), p1 + V((-.76, .04, 1.42))], [.32, .3, .26, .21], .05), 0)], 460, M['foam'], .04)
    t['bone'] = 'pinky'; out.append(pivot(t, p1))
    t = solid('SV_S23_Shaka_Pinky_Splint', [('+', chain([p1, p1 + V((-.45, 0, .3)), p1 + V((-1.0, .02, .25)), p1 + V((-1.38, .04, -.1))], [.32, .3, .27, .21], .05), 0)], 460, M['foam'], .04)
    q = Mesh()
    for dz in (-.3, .3): q.box(p1 + V((-.72, -.0, .3 + dz)), (.55, .1, .05), M['wood'], .03, (0, -.05, 0))
    for dx in (-.42, -.95): q.tube([p1 + V((dx, .36 * cos(a), .3 + .42 * sin(a))) for a in np.linspace(0, tau, 13)[:-1]], (.05, .13), M['cream'], 6, closed=True)
    t = join('SV_S23_Shaka_Pinky_Splint', [t, q.build('s')]); t['bone'] = 'pinky'; out.append(pivot(t, p1))
    return out


def cabin(M):
    m = Mesh()
    for y in (-1, 1): m.box((0, y * 1.86, 2.75), (2.2, .32, .42), M['pink'], .12); m.box((0, y * 2.1, 3.7), (2.2, .1, .6), M['pink'], .08)
    m.box((0, 0, 2.21), (2.4, 2.1, .06), M['navy'], .03)
    m.tube([(0, 0, 7.0), (0, 0, 6.4)], .03, M['steel'], 6)
    m.lathe((0, 0, 5.85), Z, [(sin(t) * .56, max(cos(t) * .56, .001)) for t in np.linspace(-pi / 2, pi / 2, 9)], M['steel'], 16, cap=False, flat=True)
    a = m.build('SV_S0123_Cabin'); m = Mesh()
    for y in (-1, 1):
        for x in (-1, 1): m.tube([(x * 2.2, y * 2.12, 2.6), (x * 2.2, y * 2.12, 6.75), (0, y * 2.12, 6.85)], .07, M['hot'], 8)
    return [a, m.build('SV_S012_Cabin_Glow')]


def damage(M):
    out = []
    def plaster(m, c, n, up, L, W, R=0):
        n = V(n).normalized(); u = V(up); u = (u - n * n.dot(u)).normalized(); v = n.cross(u); Q = Matrix((u, v, n)).transposed() @ Matrix.Rotation(R, 3, 'Z')
        m.box(V(c), (L, W, .05), M['plaster'], .04, Q); m.box(V(c) + n * .035, (L * .33, W * .82, .05), M['cream'], .03, Q)
    def plank(m, c, n, d, L, W=.17):
        n = V(n).normalized(); u = V(d); u = (u - n * n.dot(u)).normalized(); v = n.cross(u); Q = Matrix((u, v, n)).transposed()
        m.box(V(c), (L, W, .06), M['wood'], .03, Q)
        for e in (-1, 1): m.bolt(V(c) + u * e * (L - .14) + n * .05, n, .06, M['steel'])
    m = Mesh()  # step 1: first aid
    c = surf_x(-3.2, 5.15, 1, .03); plaster(m, c, (1, 0, .08), Y, .62, .2, .7); plaster(m, c + X * .03, (1, 0, .08), Y, .62, .2, -.8)
    c = surf_y(-1.75, 4.62, -1, .03); plaster(m, c, (0, -1, .1), X, .5, .18, .35)
    c = surf_z(-.5, -3.6, .03); plaster(m, c, Z, X, .8, .25, .6); plaster(m, c + Z * .04, Z, X, .8, .25, -.9)
    out.append(m.build('SV_S123_Plasters'))
    m = Mesh()  # step 2: planks where the guards were
    for i, (y, z, a) in enumerate([(-4.2, 4.15, .25), (-3.1, 4.0, -.3), (-3.7, 3.9, .1)]): plank(m, surf_x(y, z, 1, .07 + i * .05), X, (0, 1, a), .85)
    for i, (y, z, a) in enumerate([(4.2, 4.1, .3), (3.1, 4.05, -.2), (3.6, 4.4, .05)]): plank(m, surf_x(y, z, -1, .07 + i * .05), -X, (0, 1, a), .9)
    c = surf_z(1.3, .3);
    for i in range(3): plank(m, c + V((0, (i - 1) * .5, .06 - .24)), Z, (1, .12 * (i - 1), 0), .95, .2)
    # torn holes stuffed with a beach towel
    for (y, z, s) in ((3.0, 5.3, 1), (-4.6, 5.6, -1)):
        c = surf_x(y, z, s, .0); m.lathe(c, (s, 0, .1), [(-.02, .001), (.03, .42), (.09, .5), (.02, .55)], M['dark'], 9, cap=False)
        for i in range(5): t = tau * i / 5; m.ball(c + V((s * .12, cos(t) * .18, sin(t) * .18)), (.13, .24, .2), M['teal' if i % 2 else 'cream'], 8, 5)
    out.append(m.build('SV_S23_Repairs'))
    m = Mesh()  # step 3: soap everywhere
    rnd = random.Random(4)
    def froth(c, R, n, up=.4):
        for i in range(n):
            d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)) * up)); d = d.normalized() * R * rnd.random() ** .5; r = R * rnd.uniform(.2, .46)
            m.ball(V(c) + d, r, M['soap'], 9, 6)
    froth((0, 6.1, 3.9), 1.35, 20, 1); froth((.9, 6.6, 5.0), .8, 9, 1.2)
    out.append(m.build('SV_S3_Foam')); m = Mesh()
    froth((2.3, 0, 2.9), .9, 11); froth((-2.3, .4, 2.8), .9, 10); froth((1.9, -5.5, 3.5), .5, 6)
    for s, e in ((1, .5), (-1, -.7)):  # sprung springs
        b = V((s * 1.0, 5.9, 5.0)); q = [b + V((cos(t) * .16 + s * (t / 30) ** 2 * .5, sin(t) * .16 + t * .012, t * .052)) for t in np.arange(0, 7 * tau, tau / 8)]; m.tube(q, .04, M['steel'], 5)
    out.append(m.build('SV_S3_Burst'))
    return out


def make():
    reset(); M = paints()
    M['amber'] = glow('SV Lamp', 'ffc24a', 2.2); M['hot'] = glow('SV Hot pink', 'ff2f86', 2.6)
    obs = []
    for f in (build_body, doors, face, armour, wheels, ram, engine, roof, shaka, cabin, damage):
        t = time.time(); r = f(M); obs += r; print('PART', f.__name__, sum(tri_count(o) for o in r), '%.1fs' % (time.time() - t), flush=True)
    return M, obs


def state(k):
    for o in bpy.data.objects:
        if o.name.startswith('SV_S'):
            v = str(k) in o.name.split('_')[1]; o.hide_render = not v; o.hide_set(not v)


if __name__ == '__main__':
    M, obs = make()
    for k in range(4): print('STATE', k, sum(tri_count(o) for o in obs if str(k) in o.name.split('_')[1]))
    os.makedirs(ROOT + '/work', exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/work/van-raw.blend')
    print('TIME', time.time() - T0)
