"""Gift Wrap, the evolved harpoon chain. The dog runs round a whole group, and what is left is a parcel with a bow.

bundle()     Gift paper, chain, a very large bow and a tag round six surfers, one of each look.
wrap_dog()   The finished dog with a bow of his own and a clip for running round the group.
kennel_bow() Ribbon, bow and sign for the kennel on the car. Goes onto the finished kennel and moves with it.
"""
import os

if 'HOME' not in globals():
    HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARENT = 'weapons3'
exec(open(os.path.join(HOME, '..', 'juggling-act', 'source', 'kit.py'), encoding='utf8').read())

SEAT, R_ = .70, 1.02            # how far from the middle a surfer stands, and the radius of the paper
LOW, HIGH = .46, 1.20           # the paper covers them from the knees to the shoulders
KNOT = V((0, 0, 2.30))
TAGS = (('tag', 8), ('tag.B', 146))        # one on each side, so the driver can always read one


def ring_point(t, r, z=0.):
    """t in degrees from the front (-Y), towards +X."""
    return V((r * sin(radians(t)), -r * cos(radians(t)), z))


def link(b, M, k=1.):
    """One link of the anchor chain, long axis along X of M."""
    with b.on(M @ Matrix.Scale(k, 4)):
        b.tube([(.040 * copysign(1, cos(t)) * (abs(cos(t)) > .01) + .085 * cos(t), .062 * sin(t), 0) for t in (tau * i / 12 for i in range(12))], .024, 'steel', 6, up=Z, closed=True)


def chain_round(b, z0, z1, r, turns, start, k=1.75, bump=0.):
    """A coil of chain round the parcel. Every other link stands upright, like on the finished chain."""
    n = round(turns * tau * r / (.166 * k))
    for i in range(n):
        u = (i + .5) / n; t = start + 360 * turns * u; q = r + bump * cos(radians(6 * t))
        p = ring_point(t, q, z0 + (z1 - z0) * u); e = (ring_point(t + 1, q, 0) - ring_point(t - 1, q, 0)).normalized(); out = ring_point(t, 1)
        link(b, frame(e, *((Z, out) if i % 2 else (out, -Z)), p) if (e.cross(Z if i % 2 else out)).dot(out if i % 2 else -Z) > 0 else frame(e, *((Z, -out) if i % 2 else (out, Z)), p), k)


def bundle():
    root = empty('GiftBundle')
    bones = {'root': ((0, 0, 0), (0, 0, .4), None), 'paper': ((0, 0, .46), (0, 0, 1.2), 'root'), 'chain_1': ((0, 0, .62), (0, 0, .8), 'root'), 'chain_2': ((0, 0, .98), (0, 0, 1.16), 'root'),
             'straps': ((0, 0, 1.2), (0, 0, 1.5), 'paper'), 'knot': (KNOT, KNOT + Z * .3, 'root'), 'loop.L': (KNOT + X * .1, KNOT + X * .9, 'knot'), 'loop.R': (KNOT - X * .1, KNOT - X * .9, 'knot'),
             'tail.L': (KNOT + V((.06, -.06, -.05)), KNOT + V((.5, -.5, -.6)), 'knot'), 'tail.R': (KNOT + V((-.06, -.06, -.05)), KNOT + V((-.5, -.5, -.6)), 'knot'), }
    for n_, t in TAGS: bones[n_] = (ring_point(t, 1.30, 1.00), ring_point(t, 1.34, .5), 'chain_2')
    for k in range(6):
        bones['seat_%d' % (k + 1)] = (ring_point(60 * k, SEAT), ring_point(60 * k, SEAT, .3), 'root')
    rig = armature('GiftBundle_Rig', bones, root); b = B()

    # paper: follows the six bodies, creased between them, cut with pinking shears
    b.bone = 'paper'; n = 72; rd = random.Random(4); crease = [rd.uniform(-1, 1) for _ in range(n)]
    lay = []
    for z, grow in ((LOW - .02, .085), (LOW + .10, .03), (.66, -.012), (.84, .01), (1.00, -.012), (HIGH - .09, .03), (HIGH + .03, .10)):
        row = []
        for i in range(n):
            t = 360 * i / n; edge = z < LOW or z > HIGH; q = R_ + grow + .035 * cos(radians(6 * t)) + .013 * crease[i] * (1 + 2 * abs(z - .83)); row.append(ring_point(t, q, z + (.035 if i % 2 else -.035) * edge))
        lay.append(row)
    v0, f0 = len(b.v), len(b.f)
    out = [[b.vt(p) for p in row] for row in lay]; inn = [[b.vt(p * 1 - V((p.x, p.y, 0)).normalized() * .025) for p in row] for row in lay]
    for j in range(len(lay) - 1):
        for i in range(n):
            k = (i + 1) % n; u0, u1 = (i % 36) / 36, (i % 36 + 1) / 36; w0, w1 = [(lay[a][0].z - LOW + .06) / (HIGH - LOW + .12) for a in (j, j + 1)]; w0, w1 = max(0, w0), min(1, w1)
            b.fc([out[j][i], out[j][k], out[j + 1][k], out[j + 1][i]], 'a_wrap', [(u0, w0 * .75), (u1, w0 * .75), (u1, w1 * .75), (u0, w1 * .75)])
            b.fc([inn[j + 1][i], inn[j + 1][k], inn[j][k], inn[j][i]], 'a_paperin', [(.5, .5)] * 4)
    for i in range(n):
        k = (i + 1) % n; b.fc([out[-1][i], out[-1][k], inn[-1][k], inn[-1][i]], 'a_paperin', [(.5, .9)] * 4); b.fc([inn[0][i], inn[0][k], out[0][k], out[0][i]], 'a_paperin', [(.5, .1)] * 4)
    b.close(v0, f0)
    # chain: twice round, pulled tight
    b.bone = 'chain_1'; chain_round(b, .60, .70, R_ + .135, 1, 170, bump=.03)
    b.bone = 'chain_2'; chain_round(b, .92, 1.02, R_ + .135, 1, 190, bump=.03)
    # the end towards the car: a padlock would be cheating, so it is a big ring
    b.bone = 'chain_2'; b.ring((0, 0, 0), .16, .042, 'chrome', 18, 7, M=SIDE((0, R_ + .24, .90)))

    # ribbon from the hem, up between the heads, to the knot
    for k in range(6):
        t = 30 + 60 * k; path = catmull([ring_point(t, R_ - .005, LOW + .02), ring_point(t, R_ + .012, .80), ring_point(t, R_ + .05, 1.20), ring_point(t, .99, 1.58), ring_point(t, .80, 1.98), ring_point(t, .42, 2.16), ring_point(t, .06, 2.20)], 3)
        side = V((cos(radians(t)), sin(radians(t)), 0)); m = len(b.v); ribbon(b, path, [.105 if p.z < 1.7 else .105 - .045 * smoothstep(1.7, 2.2, p.z) for p in path], side, 'a_ribbon', 'a_ribbonin', .03)
        for i in range(m, len(b.v)):
            b.w[i] = {'paper': 1 - smoothstep(1.2, 2.1, b.v[i].z), 'knot': smoothstep(1.2, 2.1, b.v[i].z)}
    # the bow. Two crossed ones, so it is full from every side
    names = ('loop.L', 'loop.R', 'knot', 'tail.L', 'tail.R')
    bow(b, .98, .74, 'a_ribbon', 'a_ribbonin', 'a_red', .26, .06, Matrix.Translation(KNOT), names, n=12)     # short tails, they stay above the heads
    bow(b, .66, .60, 'a_ribbon', 'a_ribbonin', 'a_red', 0, .06, Matrix.Translation(KNOT + V((0, .03, .10))) @ Matrix.Rotation(radians(90), 4, 'Z'), ('knot',) * 5, n=9)

    # the tags, on strings from the upper chain
    for n_, t in TAGS:
        b.bone = n_
        with b.on(Matrix.Translation(ring_point(t, 1.27, 1.00)) @ Matrix.Rotation(radians(t), 4, 'Z') @ Matrix.Rotation(radians(-9), 4, 'X')):
            w, h = .46, .285; c = .13
            for x in (-.05, .05): b.tube([(x, .0, .07), (x * 1.3, -.05, -.02), (0, -.055, -.115)], .012, 'rope', 5, sm=2)
            shape = [(-w + c, -h), (w, -h), (w, h), (-w + c, h), (-w, h - c), (-w, -h + c)]
            b.prism(shape, .035, 'a_tag', 'a_red', .008, FRONT((0, -.05, -.115 - h + .06)), art=('a_tag', -w, -h, w, h))
            b.ring((0, 0, 0), .036, .014, 'gold', 12, 5, M=FRONT((0, -.070, -.112)))
    b.make('GiftBundle_Mesh', None, rig=rig, sharp=50)
    empty('Chain_Spot', root, (0, R_ + .40, .90), size=.2)

    seat = lambda k, d, z=0., turn=0., tip=0.: Matrix.Translation(ring_point(60 * k, d, z)) @ Matrix.Rotation(radians(turn), 4, 'Z') @ Matrix.Rotation(radians(60 * k), 4, 'Z') @ Matrix.Rotation(radians(tip), 4, 'X') @ Matrix.Rotation(radians(-60 * k), 4, 'Z') @ Matrix.Translation(-ring_point(60 * k, SEAT))
    def swing(t, out, side, k=1.):
        p, T = ring_point(t, 1.27, 1.00), Matrix.Rotation(radians(t), 3, 'Z'); return about(p, T @ E3(out, side, 0).to_3x3() @ T.inverted(), (0, 0, 0), k)
    flat = lambda k, w, h, z=.83: Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((w, w, h, 1)) @ Matrix.Translation((0, 0, -k))

    def drag(f):
        """Two hops per loop towards +Y, leaning back. The heads bump together, the bow flaps, the tag swings."""
        t = tau * (f - 1) / 24; hop = abs(sin(t)); q = 1 + .05 * cos(2 * t); side = sin(t)
        M = about((0, 0, 0), E3(7 + 4 * cos(2 * t), 4 * side, 5 * side), Z * .10 * hop); D = {'root': M}
        D['paper'] = M @ flat(.83, 1 / sqrt(q), q); D['straps'] = D['paper']
        D['chain_1'] = M @ about((0, 0, .65), E3(2 * sin(2 * t), 3 * cos(t), 0)); D['chain_2'] = M @ about((0, 0, .97), E3(-2 * sin(2 * t), -3 * cos(t), 0))
        D['knot'] = M @ about(V((0, 0, 1.2)), E3(3 * sin(2 * t + .8), 4 * sin(t + .8), 0), Z * .03 * sin(2 * t))
        for s, n_ in ((1, 'loop.L'), (-1, 'loop.R')): D[n_] = D['knot'] @ about(KNOT, E3(0, s * (9 * sin(2 * t + 1.2) - 3), 0))
        for s, n_ in ((1, 'tail.L'), (-1, 'tail.R')): D[n_] = D['knot'] @ about(KNOT, E3(-10 + 12 * sin(2 * t + 2 + s * .5), 0, 0))
        for k, (n_, a) in enumerate(TAGS): D[n_] = D['chain_2'] @ swing(a, -13 - 13 * sin(2 * t + 1.6 + k), 12 * sin(t + .6 + k))
        for k in range(6): D['seat_%d' % (k + 1)] = M @ seat(k, SEAT + .012 * sin(2 * t + k), .02 * abs(sin(t + k)), 0, 2.5 * sin(2 * t + k * 1.7))
        return D

    def tie(f):
        """The dog has been round. Chain and paper close in, everybody bumps together, and the bow pops open. Ends on frame 1 of Bundle_Drag."""
        t = f - 1; E = drag(1); D = dict(E); close = ease([(0, 0), (8, 1.12), (11, .95), (14, 1), (28, 1)], t); far = 1 - close
        D['paper'] = E['paper'] @ flat(.83, 1 + .95 * max(0, far) + .10 * min(0, far), max(.02, ease([(0, .02), (3, .02), (9, 1.14), (13, .96), (16, 1), (28, 1)], t))); D['straps'] = D['paper']
        for n_, z, lag in (('chain_1', .65, 0), ('chain_2', .97, 1)):
            c = ease([(0, 0), (8 + lag, 1.1), (12, .97), (15, 1), (28, 1)], t); D[n_] = E[n_] @ Matrix.Translation((0, 0, -z * (1 - min(1, t / 6)) * .9)) @ about((0, 0, z), E3(0, 0, -200 * (1 - min(1, c))), (0, 0, 0), 1 + .95 * (1 - c))
        for k in range(6): D['seat_%d' % (k + 1)] = E['root'] @ seat(k, SEAT + (1.35 - SEAT) * max(-.06, far), .30 * sin(pi * smoothstep(6, 13, t)), 0, -8 * sin(pi * smoothstep(5, 14, t)))
        pop = ease([(0, .001), (10, .001), (15, 1.28), (19, .90), (23, 1.04), (28, 1)], t); K = E['knot'] @ about(KNOT, E3(0, 0, 150 * (1 - smoothstep(10, 17, t))), Z * -.5 * (1 - smoothstep(9, 14, t)), pop)
        D['knot'] = K
        for n_ in ('loop.L', 'loop.R', 'tail.L', 'tail.R'): D[n_] = K @ E['knot'].inverted() @ E[n_]
        for n_, a in TAGS: D[n_] = D['chain_2'] @ E['chain_2'].inverted() @ E[n_] @ swing(a, 40 * sin(t * .8) * max(0, 1 - t / 24), 0, ease([(0, .001), (11, .001), (16, 1.15), (20, 1), (28, 1)], t))
        return D

    def unwrap(f):
        """One pull at the ribbon: the bow falls open, the chain drops, the paper flies up, and everybody is out. Frame 1 is frame 1 of Bundle_Drag."""
        t = f - 1; E = drag(1); D = dict(E); go = smoothstep(4, 16, t); swell = ease([(0, 1), (3, .90), (6, 1.22), (12, 1.9), (24, 2.2)], t); gone = max(.001, 1 - smoothstep(11, 22, t))
        D['paper'] = E['paper'] @ Matrix.Translation(Z * 1.7 * smoothstep(4, 20, t)) @ flat(.83, swell * gone, (1 + .3 * go) * gone); D['straps'] = D['paper']
        for n_, z in (('chain_1', .65), ('chain_2', .97)): D[n_] = E[n_] @ Matrix.Translation((0, 0, -(z - .06) * smoothstep(4, 10, t) ** 2)) @ about((0, 0, z), E3(0, 0, 30 * go), (0, 0, 0), 1 + .55 * smoothstep(3, 9, t)) @ about((0, 0, z), None, (0, 0, 0), max(.001, 1 - smoothstep(18, 24, t)))
        K = E['knot'] @ about(KNOT, E3(0, 70 * go, 200 * go), Z * (1.5 * sin(pi * .6 * smoothstep(2, 22, t))), ease([(0, 1), (3, 1.18), (6, 1), (14, 1), (23, .001), (24, .001)], t)); D['knot'] = K
        for s, n_ in ((1, 'loop.L'), (-1, 'loop.R')): D[n_] = K @ E['knot'].inverted() @ E[n_] @ about(KNOT, E3(0, s * 62 * smoothstep(2, 9, t), 0))
        for n_ in ('tail.L', 'tail.R'): D[n_] = K @ E['knot'].inverted() @ E[n_]
        for n_, a in TAGS: D[n_] = D['chain_2'] @ E['chain_2'].inverted() @ E[n_]
        for k in range(6): D['seat_%d' % (k + 1)] = E['root'] @ seat(k, SEAT + 2.4 * smoothstep(4, 24, t), 1.5 * sin(pi * smoothstep(4, 24, t)), 0, 40 * smoothstep(4, 22, t))
        return D
    absclip(rig, 'Bundle_Tie', 29, tie); absclip(rig, 'Bundle_Open', 25, unwrap); absclip(rig, 'Bundle_Drag', 25, drag)
    return root


def finished_dog():
    """The pose helper of the finished dog, so the new clips move the same way."""
    code = open(os.path.join(MORE, 'harpoon.py'), encoding='utf8').read()
    space = dict(globals()); exec(code[code.index('def dogpose'):code.index('def hound')], space)
    return space['dogpose']


def wrap_dog():
    root = empty('WrapDog'); got = finished('more-weapons/harpoon-chain.blend', ('Dog_Mesh', 'Dog_Rig')); rig, mesh = got['Dog_Rig'], got['Dog_Mesh']
    rig.name, mesh.name = 'WrapDog_Rig', 'WrapDog_Mesh'; rig.parent = root; rig.matrix_parent_inverse = I4.copy(); rig.location = (0, 0, 0)
    dogpose = finished_dog(); b = B()
    at = Matrix.Translation((0, -.96, .235)) @ Matrix.Rotation(radians(-24), 4, 'X')
    bow(b, .40, .40, 'a_ribbon', 'a_ribbonin', 'a_red', .72, .035, at, ('front',) * 5, n=6)
    b.bone = 'front'; b.ring((0, 0, 0), (.225, .245), .034, 'a_red', 20, 6, M=FRONT((0, -.95, -.055)))
    b.make('WrapDog_Bow', None, rig=rig, sharp=50)

    def lap(f):
        """Full gallop: he folds up, he stretches, ears and tail behind him. In place, two strides per loop."""
        a = tau * (f - 1) / 12; s, c = sin(a), cos(a); fold = .5 + .5 * c
        return dogpose(about((0, -.6, -.1), E3(5 * s, 0, 0), Z * (.05 + .13 * max(0, -c))), (-16 * fold + 4, 0, 0), (15 * fold - 4, 0, 0), (-8 * fold + 5 + 4 * s, 0, 0), 10 + 5 * s, (-26 - 24 * s, 26 + 14 * c), 44 - 100 * (1 - fold), -40 + 104 * (1 - fold), (18 + 16 * c, 0, 14 * sin(2 * a)))

    def tug(f):
        """The end of the chain in his teeth, all four feet braced against the ground. He would never let go."""
        a = tau * (f - 1) / 24
        return dogpose(about((0, 0, -.45), E3(-6, 0, 0), V((0, .03 * sin(2 * a), .035 * abs(sin(2 * a))))), (5 * sin(2 * a), 0, 6 * sin(2 * a)), (-4 * sin(2 * a + .6), 0, -7 * sin(2 * a + .6)), (-9 + 4 * sin(4 * a), 10 * sin(4 * a), 9 * sin(4 * a + .5)), 7, (-14 + 14 * sin(4 * a), 10), -44 + 10 * sin(4 * a), -34 + 10 * sin(4 * a + pi), (24, 0, 34 * sin(6 * a)))
    absclip(rig, 'Dog_Tug', 25, tug); absclip(rig, 'Dog_Lap', 13, lap)
    return root


def kennel_bow():
    root = empty('Kennel_Bow'); b = B()
    # Ribbon over the roof and along the ridge. The numbers are the outside of the finished kennel
    side = [(-.262, 0, .015), (-.262, 0, .245), (-.352, 0, .262), (-.330, 0, .312), (0, 0, .596), (.330, 0, .312), (.352, 0, .262), (.262, 0, .245), (.262, 0, .015)]
    ribbon(b, [V(p) + Y * .10 for p in side], [.050] * 9, Y, 'a_ribbon', 'a_ribbonin', .016)
    ribbon(b, [V(p) for p in ((0, -.318, .50), (0, -.316, .578), (0, -.15, .586), (0, .15, .586), (0, .316, .578), (0, .318, .50))], [.050] * 6, X, 'a_ribbon', 'a_ribbonin', .016)
    bow(b, .290, .270, 'a_ribbon', 'a_ribbonin', 'a_red', .62, .022, Matrix.Translation((0, -.345, .555)) @ Matrix.Rotation(radians(-6), 4, 'X'), n=6)
    for s in (-1, 1): b.tube([(s * .16, .02, .46), (s * .16, .02, .74)], .014, 'steel', 7, ends=True)
    for a in (0, pi):       # readable from both sides, because the kennel turns
        b.prism([(-.255, -.077), (.255, -.077), (.255, .077), (-.255, .077)], .016, 'a_sign', 'a_reddk', .006, Matrix.Translation((0, 0, .765)) @ Matrix.Rotation(a, 4, 'Z') @ FRONT((0, -.006, 0)), art=('a_sign', -.255, -.077, .255, .077))
    b.make('Kennel_Bow_Mesh', root, sharp=50)
    return root


ONCE = ('Bundle_Tie', 'Bundle_Open')
LODS = {'GiftBundle_Mesh': (.36, .13), 'Kennel_Bow_Mesh': (.45, .18), 'WrapDog_Bow': (.45, .16)}


def build():
    collection('01 Parcel'); r = [bundle()]
    collection('02 Dog'); r += [wrap_dog()]
    collection('03 Bow for the kennel'); r += [kennel_bow()]
    return r
