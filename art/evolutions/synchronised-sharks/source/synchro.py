"""Synchronised Sharks, the evolved shark pack. They stop hunting alone and start rehearsing.

swimmer()   The finished shark with a flowery bathing cap, a nose clip and lashes, and two clips: the circle and the leap.
pool()      The round pool that opens round a group. The game puts it on the ground and plays Pool_Open.
bucket()    Flowers for the chum bucket on the tow hitch, and one fish who is in the team.
"""
import os

if 'HOME' not in globals():
    HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARENT = 'arsenal'
exec(open(os.path.join(HOME, '..', 'juggling-act', 'source', 'kit.py'), encoding='utf8').read())

LANE = 3.4                      # the sharks swim round on this circle
WATER = .34                     # height of the water above the ground
POOL, EDGE = 4.75, 5.35         # inside and outside of the coping


def polar(t, r, z=0.):
    """t in degrees from the front (-Y), towards +X."""
    return V((r * sin(radians(t)), -r * cos(radians(t)), z))


def blossom(b, p, out, r, petals, heart, n=5, up=Z, cup=.35, fine=(7, 4)):
    """A rubber flower. out: the way it looks."""
    with b.on(aim(p, out, up)):
        for i in range(n):
            t = tau * i / n
            with b.on(Matrix.Rotation(t, 4, 'Z') @ Matrix.Translation((r * .56, 0, r * .16)) @ Matrix.Rotation(-cup, 4, 'Y')): b.ball((0, 0, 0), (r * .46, r * .33, r * .12), petals, *fine)
        b.ball((0, 0, r * .20), (r * .27, r * .27, r * .20), heart, *fine)


def cap(b, at, w, l, h, n=24, m=7):
    """A rubber bathing cap: a tall dome over the scale art, thick white rim at the bottom."""
    with b.on(at):
        v0, f0 = len(b.v), len(b.f); G = []
        for j in range(m + 1):
            t = pi / 2 * j / (m + .0); k = cos(t) ** .72 if j < m else 0; G.append([b.vt((w * k * sin(tau * i / n), -l * k * cos(tau * i / n), h * sin(t) ** .92)) for i in range(n)] if j < m else [b.vt((0, 0, h))])
        for j in range(m):
            v = (.17 + .80 * j / m, .17 + .80 * (j + 1) / m)
            for i in range(n):
                k = (i + 1) % n; u = [((i + d) * 2 / n) % 1.0001 if (i + d) * 2 / n <= 1 else (i + d) * 2 / n - 1 for d in (0, 1)]
                if u[1] < u[0]: u[1] = 1
                if j < m - 1: b.fc([G[j][i], G[j][k], G[j + 1][k], G[j + 1][i]], 'a_cap', [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])])
                else: b.fc([G[j][i], G[j][k], G[j + 1][0]], 'a_cap', [(u[0], v[0]), (u[1], v[0]), (sum(u) / 2, v[1])])
        b.close(v0, f0, Z * .3)
        b.ring((0, 0, 0), (w, l), .040, 'a_cream', n, 7)


def nose_clip(b, y, x, z, k=1.):
    """Two rubber pads and a springy wire over the nose."""
    b.tube([(-x, y, z), (-x * 1.10, y - .03, z + .13 * k), (-x * .62, y - .04, z + .23 * k), (0, y - .05, z + .15 * k), (x * .62, y - .04, z + .23 * k), (x * 1.10, y - .03, z + .13 * k), (x, y, z)], .032 * k, 'a_sun', 8, sm=4)
    for s in (-1, 1): b.ball((s * x, y, z), (.055 * k, .115 * k, .095 * k), 'a_red', 10, 7)


def shark_pose(body, head=(0, 0, 0), jaw=0., mid=(0, 0, 0), ped=(0, 0, 0), tail=(0, 0, 0), l=(0, 0, 0), r=(0, 0, 0)):
    D = {'root': I4.copy(), 'body': body}
    H = D['head'] = body @ about((0, -.35, .02), E3(*head)); D['jaw'] = H @ about((0, -.38, -.06), E3(jaw, 0, 0))
    M = D['mid'] = body @ about((0, .15, 0), E3(*mid)); P = D['peduncle'] = M @ about((0, .65, 0), E3(*ped)); D['tail'] = P @ about((0, 1.12, 0), E3(*tail))
    D['fin.L'] = body @ about((.38, -.12, -.1), E3(*l)); D['fin.R'] = body @ about((-.38, -.12, -.1), E3(*r)); return D


def swimmer():
    root = empty('SynchroShark'); got = finished('weapons-and-items/weapons.blend', ('Shark', 'Shark_Mesh')); rig, mesh = got['Shark'], got['Shark_Mesh']
    rig.name, mesh.name = 'SynchroShark_Rig', 'SynchroShark_Mesh'; rig.parent = root; rig.matrix_parent_inverse = I4.copy(); rig.location = (0, 0, 0); b = B(); b.bone = 'head'
    dome = Matrix.Translation((0, -.665, .375)) @ Matrix.Rotation(radians(-13), 4, 'X'); cap(b, dome, .435, .345, .52)
    # flowers all over it, three big ones where the driver looks
    for t, up_, r, c, h in ((180, 34, .165, 'a_sun', 'a_red'), (118, 40, .150, 'a_cream', 'a_sun'), (242, 40, .150, 'a_cream', 'a_sun'), (62, 34, .135, 'a_sun', 'a_red'), (298, 34, .135, 'a_sun', 'a_red'), (0, 40, .150, 'a_cream', 'a_sun'), (90, 82, .165, 'a_pinklt', 'a_sun')):
        t_, e = radians(t), radians(up_); k = cos(e) ** .72; p = V((.435 * k * sin(t_), -.345 * k * cos(t_), .52 * sin(e) ** .92)); o = V((sin(t_) * cos(e), -cos(t_) * cos(e), sin(e) * .8)).normalized()
        with b.on(dome): blossom(b, p + o * .01, o, r, c, h, up=Z if up_ < 70 else Y)
    # strap: round the throat, just in front of the swim ring
    m = len(b.v); b.tube([(-.43, -.62, .37), (-.515, -.52, .16), (-.525, -.46, -.08), (-.40, -.44, -.34), (0, -.44, -.475), (.40, -.44, -.34), (.525, -.46, -.08), (.515, -.52, .16), (.43, -.62, .37)], (.034, .018), 'a_cream', 8, sm=3, up=Y)
    for i in range(m, len(b.v)): k = smoothstep(.05, -.30, b.v[i].z) * .35; b.w[i] = {'head': 1 - k, 'jaw': k}
    nose_clip(b, -1.235, .272, .100)
    for s in (-1, 1):       # lashes on the outside of each eye
        c, d = V((s * .335, -.80, .285)), V((s * .72, -.62, .50)).normalized(); side = d.cross(Z).normalized() * s * -1; top = side.cross(d).normalized(); top = top if top.z > 0 else -top
        for a in (34, 62, 90):
            e = (side * cos(radians(a)) + top * sin(radians(a))); p = c + e * .175 + d * .05; b.tube([p, p + e * .07 + d * .05, p + e * .11 + d * .11 + Z * .03], [.022, .017, .003], 'ink', 6, sm=2)
    b.make('SynchroShark_Cap', None, rig=rig, sharp=50)

    def circle(f):
        """Swimming round the group to his left. Once per loop everybody shows the outer fin and gives a wave. The body follows the circle."""
        t = tau * (f - 1) / 48; a = 3 * t; show = smoothstep(.15, .75, sin(t - .4)); w = sin(6 * t)
        up_ = about((0, 0, 0), E3(-5 * show + 2.5 * sin(2 * a), 16 * show + 5 * sin(a), 6 + 3 * sin(a)), Z * (.24 + .04 * sin(2 * a) + .16 * show))
        return shark_pose(up_, (-6 - 10 * show, 0, 9 - 5 * sin(a - .5)), 10 + 10 * show + 4 * sin(2 * a), (0, 0, -9 + 10 * sin(a - 1.1)), (0, 0, -11 + 15 * sin(a - 1.9)), (0, 0, -8 + 22 * sin(a - 2.6)), (0, 8 * sin(a), 0), (0, 74 * show + 8 * sin(a) + 13 * show * w, 0))
    path = [(1, 0, .24, 0), (5, .10, -.72, -10), (7, 0, -.80, 25), (11, -.75, 1.75, 62), (14, -1.18, 2.86, 6), (17, -1.36, 2.95, -26), (22, -1.55, 1.75, -68), (27, -1.75, -1.4, -84), (31, -1.8, -2.1, -80), (33, -1.8, -2.1, -60)]

    def leap(f):
        """Down, up, and over the group with all noses in: from above it is a flower. Snap on frame 16, then head first into the middle.
        Origin on the circle, -Y towards the centre."""
        y, z, p = (smooth(path, f, c) for c in (1, 2, 3)); open_ = ease([(1, 8), (7, 10), (11, 44), (14, 62), (16, 0), (33, 0)], f); air = smoothstep(6, 10, f) * (1 - smoothstep(20, 25, f)); w = sin(f * .8)
        M = Matrix.Translation((0, y, z)) @ Matrix.Rotation(radians(-p), 4, 'X'); arch = 13 * smoothstep(9, 14, f) * (1 - smoothstep(18, 24, f)); spread = 46 * air
        return shark_pose(M, (-open_ * .30, 0, 0), open_, (arch, 0, 5 * w * (1 - air)), (arch * 1.3, 0, 9 * w * (1 - air)), (arch * 1.6, 0, 14 * w * (1 - air)), (0, -spread, 0), (0, spread, 0))
    absclip(rig, 'Synchro_Leap', 33, leap); absclip(rig, 'Synchro_Circle', 49, circle)
    return root


def smooth(keys, f, c):
    """Catmull-Rom through the keys, so the jump has no corners."""
    n = len(keys)
    for i in range(n - 1):
        a, b_ = keys[i], keys[i + 1]
        if a[0] <= f <= b_[0]:
            h = b_[0] - a[0]; t = (f - a[0]) / h
            m0 = (b_[c] - keys[i - 1][c]) / (b_[0] - keys[i - 1][0]) if i else 0; m1 = (keys[i + 2][c] - a[c]) / (keys[i + 2][0] - a[0]) if i < n - 2 else 0
            return (2 * t ** 3 - 3 * t * t + 1) * a[c] + (t ** 3 - 2 * t * t + t) * h * m0 + (3 * t * t - 2 * t ** 3) * b_[c] + (t ** 3 - t * t) * h * m1
    return keys[-1][c]


SEGMENTS = 12


def pool():
    root = empty('SynchroPool'); bones = {'root': ((0, 0, 0), (0, 0, .4), None), 'water': ((0, 0, .05), (0, 0, .45), 'root'), 'ripple_1': ((0, 0, .1), (0, 0, .4), 'water'), 'ripple_2': ((0, 0, .12), (0, 0, .42), 'water')}
    for i in range(SEGMENTS): bones['rim_%02d' % (i + 1)] = (polar(30 * i, EDGE - .3), polar(30 * i, EDGE - .3, .5), 'root')
    bones['sign'] = (polar(60, EDGE - .30, .4), polar(60, EDGE - .30, 1.2), 'rim_03'); bones['ladder'] = (polar(300, POOL, .4), polar(300, POOL, 1.2), 'rim_11')
    rig = armature('SynchroPool_Rig', bones, root); b = B()
    # water: seen from above, the art is one picture of tiles, a flower and swimming lines
    b.bone = 'water'; b.mat = 'act'; n = 48; rows = [0, 1.1, 2.2, 3.2, 4.0, POOL + .05]; G = [[b.vt((0, 0, WATER))]]
    uv = lambda p: (.5 + p.x / (2 * POOL + .1) * .995, .5 + p.y / (2 * POOL + .1) * .995); wave = lambda r, i: .028 * sin(3 * tau * i / n + r * 2.1) + .018 * sin(7 * tau * i / n - r * 1.3)
    for r in rows[1:]: G.append([b.vt(polar(360 * i / n, r, WATER + wave(r, i))) for i in range(n)])
    f0 = len(b.f)
    for j in range(len(rows) - 1):
        for i in range(n):
            k = (i + 1) % n; q = [G[0][0], G[1][i], G[1][k]] if j == 0 else [G[j][i], G[j + 1][i], G[j + 1][k], G[j][k]]; b.fc(q, 'a_pool', [uv(b.v[a]) for a in q])
    b.close(0, f0, Z)
    # foam rings that run outwards
    for name, r in (('ripple_1', 1.55), ('ripple_2', 4.35)):
        b.bone = name; m = 60; pts = []
        for i in range(m): a = tau * i / m; q = r + .10 * sin(5 * a) + .06 * sin(9 * a + 1); pts.append((q * sin(a), -q * cos(a), WATER + .035 + .012 * sin(4 * a)))
        b.tube(pts, [(.085 + .035 * sin(7 * tau * i / m), .030) for i in range(m)], 'a_foam', 6, up=Z, closed=True)
    # coping: twelve pieces of kerb that come up one after the other. The wall goes 70 cm into the ground, so a slope never shows a gap
    prof = [(POOL, WATER - .16), (POOL - .06, WATER + .05), (POOL - .04, WATER + .14), (EDGE - .03, WATER + .14), (EDGE + .03, WATER + .06), (EDGE - .07, WATER - .02), (EDGE - .07, -.70)]
    for s in range(SEGMENTS):
        b.bone = 'rim_%02d' % (s + 1); v0, f0 = len(b.v), len(b.f); g = 4; R = []
        for i in range(g + 1): t = 30 * s - 15 + .35 + (30 - .7) * i / g; R.append([b.vt(polar(t, r, z)) for r, z in prof])
        for i in range(g):
            for j in range(len(prof) - 1):
                sw, v = (('a_coping', (0, 1)) if j == 2 else ('a_side', (.98, .02)) if j == 5 else ('a_cream', (.5, .6))); u0, u1 = i / g * .5 + (s % 2) * .5, (i + 1) / g * .5 + (s % 2) * .5
                b.fc([R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]], sw, [(u0, v[0]), (u0, v[1]), (u1, v[1]), (u1, v[0])])
        for i in (0, g): b.fc(R[i] if i == 0 else R[i][::-1], 'a_cream', [(.5, .5)] * len(prof))
        b.close(v0, f0)
    # pool rules
    b.bone = 'sign'; at = Matrix.Translation(polar(60, EDGE - .30, WATER + .14)) @ Matrix.Rotation(radians(14), 4, 'Z')
    with b.on(at):
        b.tube([(0, 0, -.05), (0, 0, 1.85)], .045, 'a_cream', 10, ends=True); b.lathe([(.16, 0), (.15, .05), (.06, .09)], 'a_reddk', 14)
        w, h = .56, .70; b.prism([(-w, -h), (w, -h), (w, h), (-w, h)], .06, 'a_rules', 'a_reddk', .014, FRONT((0, -.075, 1.45)), art=('a_rules', -w, -h, w, h))
        blossom(b, (0, -.07, 2.25), (0, -1, .15), .20, 'a_sun', 'a_red'); b.ball((0, 0, 1.92), (.07, .07, .07), 'a_red', 10, 6)
    # ladder
    b.bone = 'ladder'; t = 300; u = polar(t, 1); c = polar(t + 90, 1)
    for s in (-.30, .30):
        P = [polar(t, EDGE - .12, WATER + .12) + c * s, polar(t, EDGE - .12, 1.10) + c * s, polar(t, EDGE - .40, 1.42) + c * s, polar(t, POOL - .10, 1.24) + c * s, polar(t, POOL - .16, .70) + c * s, polar(t, POOL - .16, .10) + c * s]; b.tube(P, .045, 'chrome', 9, sm=4, ends=True)
    for z in (.82, .52): b.tube([polar(t, POOL - .16, z) + c * -.30, polar(t, POOL - .16, z) + c * .30], .038, 'a_aqua', 8, ends=True)
    b.make('SynchroPool_Mesh', None, rig=rig, sharp=45); empty('Lane', root, (0, -LANE, 0), size=.3)
    spot = lambda i: polar(30 * i, EDGE - .3)

    def state(f, rim, water, extra):
        D = {'root': I4.copy()}; D['water'] = about((0, 0, .05), None, Z * water[1], water[0]); a = tau * (f - 1) / 48
        for n_, ph in (('ripple_1', 0), ('ripple_2', 1.5)): k = 1 + (.06 if ph else .10) * sin(2 * a + ph); D[n_] = D['water'] @ Matrix.Rotation((a / 12 if 0 else .10 * sin(a + ph)), 4, 'Z') @ Matrix.Diagonal((k, k, 1, 1))
        for i in range(SEGMENTS): D['rim_%02d' % (i + 1)] = rim(i)
        for n_, i, q in (('sign', 2, polar(60, EDGE - .3, .4)), ('ladder', 10, polar(300, POOL, .4))): D[n_] = rim(i) @ about(q, E3(*extra[1:]), (0, 0, 0), extra[0])
        return D
    loop = lambda f: state(f, lambda i: Matrix.Translation(Z * .0), (1, .02 * sin(tau * (f - 1) / 24)), (1, 0, 2.5 * sin(tau * (f - 1) / 48), 0))

    def opened(f):
        """The kerb comes up out of the ground all the way round, the water wells up from the middle, the sign shoots up last."""
        t = f - 1; far = lambda i: min(i, SEGMENTS - i)
        rim = lambda i: Matrix.Translation(Z * ease([(0, -1.3), (far(i) * .9, -1.3), (far(i) * .9 + 5, .22), (far(i) * .9 + 8, -.05), (far(i) * .9 + 10, 0), (24, 0)], t))
        return state(f, rim, (ease([(0, .02), (3, .02), (13, 1.0), (24, 1)], t), ease([(0, -.5), (3, -.1), (10, .10), (16, 0), (24, 0)], t)), (ease([(0, .001), (7, .001), (13, 1.25), (17, .93), (21, 1), (24, 1)], t), 14 * sin(t * .9) * max(0, 1 - t / 22), 0, 0))

    def closed(f):
        t = f - 1; far = lambda i: SEGMENTS // 2 - min(i, SEGMENTS - i)
        rim = lambda i: Matrix.Translation(Z * ease([(0, 0), (4 + far(i) * .8, .0), (6 + far(i) * .8, .12), (12 + far(i) * .8, -1.3), (20, -1.3)], t))
        return state(1, rim, (ease([(0, 1), (3, 1.0), (15, .02), (20, .02)], t), ease([(0, 0), (4, .06), (15, -.45), (20, -.5)], t)), (ease([(0, 1), (2, 1.12), (8, .001), (20, .001)], t), 0, 0, 0))
    absclip(rig, 'Pool_Open', 25, opened); absclip(rig, 'Pool_Close', 21, closed); absclip(rig, 'Pool_Loop', 49, loop)
    return root


def bucket():
    root = empty('ChumBucket_Flowers'); b = B(); c = V((0, .16, .35))
    for i in range(9):
        t = tau * i / 9; o = V((sin(t), -cos(t), 0)); blossom(b, c + o * .275, o + Z * .45, .082, ('a_pink', 'a_cream', 'a_sun')[i % 3], ('a_sun', 'a_red', 'a_red')[i % 3], fine=(6, 3))
    b.ring((0, .16, .345), .268, .020, 'a_leaf', 20, 5)
    # the mint fish is in the team: he stands on his nose, so the cap sits on the tail end he shows
    with b.on(Matrix.Translation((0, .16, .40))):
        b.tube([(0, 0, -.12), (0, 0, .06), (0, -.005, .22), (0, -.02, .33)], [(.115, .10), (.135, .115), (.12, .10), (.06, .05)], 'a_aqua', 12, sm=2)
        cap(b, Matrix.Translation((0, 0, .245)) @ Matrix.Rotation(radians(8), 4, 'X'), .135, .12, .16, 16, 5)
        for s in (-1, 1): b.eye((s * .070, -.095, .165), .046, (s * .45, -1, .1), look=(0, 0), art='eye')
        nose_clip(b, -.125, .036, .075, .34); blossom(b, (.055, -.085, .33), (.35, -1, .7), .065, 'a_sun', 'a_red')
        for s in (-1, 1): b.prism([(0, 0), (.13 * s, .05), (.15 * s, -.02), (.09 * s, -.07)][::s], .025, 'a_aqua', 'a_aqua', .006, FRONT((s * .11, 0, .05)))
    b.make('ChumBucket_Flowers_Mesh', root, sharp=50)
    return root


ONCE = ('Synchro_Leap', 'Pool_Open', 'Pool_Close')
LODS = {'SynchroShark_Cap': (.40, .14), 'SynchroPool_Mesh': (.55, .26), 'ChumBucket_Flowers_Mesh': (.40, .15)}


def build():
    collection('01 Shark'); r = [swimmer()]
    collection('02 Pool'); r += [pool()]
    collection('03 Flowers for the bucket'); r += [bucket()]
    return r
