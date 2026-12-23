"""Wobbly Tower, the evolved crab crew: python wobbly_tower.py -> wobbly-tower.blend and three .glb files

Eight of the finished crabs of more-weapons and their king, stacked into one piece with one skeleton. New are only the sign, the flag and the clips.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
KIT = os.path.join(HOME, '..', 'tools', 'gulls-crabs', 'kit.py')
exec(open(KIT, encoding='utf8').read())
SMALL = .10
N = 9                                                                   # eight crabs and the king
SIZE = [1.85, 1.50, 1.75, 1.35, 1.65, 1.45, 1.60, 1.25, 2.00]           # from the bottom to the top. A crab of the crew is 0.6 m wide at 1
TURN = [6, -28, 16, -14, 32, 8, -30, 20, 0]                             # nobody looks the same way
SIDE = [(0, 0), (.10, 0), (-.09, .02), (.12, -.02), (-.08, .02), (.10, 0), (-.10, -.01), (.08, 0), (-.02, 0)]
TILT = [0, 7, -6, 9, -7, 6, -9, 8, -4]                                  # and nobody stands straight
STEP = .31                                                              # from one crab's feet to the next one's, at size 1
HANDSTAND = 5                                                           # the sixth one got it wrong
HEIGHT = [STEP * sum(SIZE[:i]) for i in range(N)]
HUB = {'eyes': (0, -.07, .24), 'claw.L': (.17, -.06, .17), 'claw.R': (-.17, -.06, .17), 'legs.A': (0, 0, .13), 'legs.B': (0, 0, .13)}
GROUP = {'body': 'body', 'cap': 'body', 'eye.L': 'eyes', 'eye.R': 'eyes', 'claw.L': 'claw.L', 'jaw.L': 'claw.L', 'claw.R': 'claw.R', 'jaw.R': 'claw.R', 'legs.A': 'legs.A', 'legs.B': 'legs.B', 'cape': 'cape', 'root': 'body'}
name = lambda i, part: 'c%d.%s' % (i + 1, part)
SLOT = [T((*SIDE[i], HEIGHT[i]), (0, TILT[i], 0)) @ T(r=(0, 0, TURN[i])) for i in range(N)]    # where each crab stands at rest
INNER = [(T((0, 0, .305 * SIZE[i])) @ T(r=(0, 180, 0)) @ T((0, 0, -.185 * SIZE[i])) if i == HANDSTAND else I4) @ Matrix.Scale(SIZE[i], 4) for i in range(N)]


def rig_up(root):
    bones = {'root': ((0, 0, 0), (0, 0, .3), None)}
    for i in range(N):
        G = SLOT[i] @ INNER[i]; q = lambda p: G @ V(p); up = V((0, 0, .1)) * SIZE[i]
        bones[name(i, 'body')] = (q((0, 0, .15)), q((0, 0, .15)) + up, 'root')
        for k, p in HUB.items(): bones[name(i, k)] = (q(p), q(p) + up, name(i, 'body'))
    G = SLOT[-1] @ INNER[-1]; bones['c9.cape'] = (G @ V((0, .10, .24)), G @ V((0, .24, .12)), 'c9.body')
    bones['sweat'] = (V((0, -.3, .6)), V((0, -.3, .7)), 'c1.body')
    return armature('WobblyTower_Rig', bones, root)


def thin(o, share):
    """Nine crabs at once have to be lighter than nine single ones. Eyes, number and grin stay as they are."""
    global SMALL
    keep, SMALL = SMALL, .015; q = lighter(o, 1, share); SMALL = keep; D.objects.remove(o); return q


def stand(o, i):
    """Puts a copy of the crab in its place, and its feet on whoever is below."""
    me = o.data; names = [g.name for g in o.vertex_groups]; k0 = 1.9 if i == N - 1 else 1.
    for v in me.vertices:
        p = v.co / k0
        w = names[max(v.groups, key=lambda g: g.weight).group]
        if i not in (0, HANDSTAND) and w.startswith('legs') and abs(p.x) > .20:
            t = max(0, min(1, (.200 - p.z) / .20)); s = 1 if p.x > 0 else -1
            p = V((s * (abs(p.x) - (.125 if i < N - 1 else .15) * t), p.y * (1 - .30 * t), p.z - (.050 if i < N - 1 else -.02) * t))
        v.co = SLOT[i] @ INNER[i] @ p
    if i == HANDSTAND: me.flip_normals() if INNER[i].determinant() < 0 else None
    for g in list(o.vertex_groups): g.name = 'old.' + g.name
    want = {}
    for v in me.vertices:
        want[v.index] = {}
        for g in v.groups: n = name(i, GROUP[names[g.group]]); want[v.index][n] = want[v.index].get(n, 0) + g.weight
    o.vertex_groups.clear(); made = {}
    for j, d in want.items():
        for n, w in d.items():
            made.setdefault(n, o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([j], w, 'REPLACE')
    return o


def extras(rig):
    b = B()
    # the sign he holds has a point
    i = 2; b.bone = name(i, 'claw.R')
    with b.on(SLOT[i] @ INNER[i]):
        b.tube([(-.24, -.345, .205), (-.40, -.340, .222), (-.54, -.330, .235)], .017, 'wood', 7, ends=True)
        r, w, k = .055, .225, 5; P = []
        for cx, cy, a0 in ((w - r, w - r, 0), (r - w, w - r, 90), (r - w, r - w, 180), (w - r, r - w, 270)): P += [(cx + r * cos(radians(a0 + 90 * j / k)), cy + r * sin(radians(a0 + 90 * j / k))) for j in range(k + 1)]
        b.prism(P, .030, 'gold', 'navy', .005, FRONT((-.700, -.330, .250)) @ T(r=(0, 0, -5)), art=('sign', -w, -w, w, w))
        for x in (-.875, -.525): b.ball((x, -.350, .250), (.013, .008, .013), 'steel', 7, 4)
    # the flag of the king, for the shortest victory in history
    b.bone = 'c9.claw.R'
    with b.on(SLOT[-1] @ INNER[-1]):
        x0, y0 = -.290, -.345; b.tube([(x0, y0, .10), (x0 + .012, y0, .40), (x0 + .02, y0, .74)], .010, 'wood', 7); b.ball((x0 + .02, y0, .755), .022, 'gold', 9, 6)
        G = [[V((x0 + .02 - .36 * t, y0 + .030 * sin(5.2 * t) * t ** .5, .725 - .225 * v - .035 * t + .016 * sin(6 * t))) for v in (0, 1 / 3, 2 / 3, 1)] for t in [j / 8 for j in range(9)]]
        for s in (1, -1):
            v0, f0 = len(b.v), len(b.f); I = [[b.vt(p + V((0, s * .004, 0))) for p in r_] for r_ in G]
            for a in range(8):
                for c in range(3): b.fc([I[a][c], I[a][c + 1], I[a + 1][c + 1], I[a + 1][c]], 'flag', [(a / 8, 1 - c / 3 * .66), (a / 8, 1 - (c + 1) / 3 * .66), ((a + 1) / 8, 1 - (c + 1) / 3 * .66), ((a + 1) / 8, 1 - c / 3 * .66)])
            b.close(v0, f0, Y * s)
    # sweat, all of it from the one at the bottom
    b.bone = 'sweat'; b.mat = 'glow'
    for x, y, z, r in ((.30, -.24, .66, 40), (.44, -.14, .54, 62), (-.30, -.24, .68, -40), (-.45, -.12, .55, -62), (.10, -.32, .74, 12)):
        with b.at((x, y, z), (0, r, 0)): b.lathe([(0, -.045), (.026, -.032), (.034, -.008), (.022, .026), (0, .070)], 'aqua', 8)
    return b.make('extras', None, rig=rig, sharp=50)


# ---- how it moves. A frame per crab, then its own parts on top

def stack(base=I4, bend=lambda i: (0, 0), stretch=lambda i: 1., twist=lambda i: 0.):
    """The frames of all nine, one standing on the other. bend: degrees sideways (towards +X) and to the front, for every joint"""
    out, C = [], base
    for i in range(N):
        out.append(C @ T((*SIDE[i], 0), (0, TILT[i], 0)) @ T(r=(0, 0, TURN[i] + twist(i)))); a, c = bend(i)
        C = C @ T((0, 0, STEP * SIZE[i] * stretch(i))) @ E3(c, a, 0).to_4x4()
    return out


def crabs(frames, parts, sweat=0.):
    """frames: 9 placements. parts(i) -> turns for eyes, claws and legs, in the crab's own space"""
    d = {'root': I4}
    for i in range(N):
        M = frames[i] @ SLOT[i].inverted(); G = SLOT[i] @ INNER[i]; J = G.inverted(); q = dict(eyes=(0, 0, 0), L=(0, 0, 0), R=(0, 0, 0), A=(0, 0), B=(0, 0), cape=0); q.update(parts(i))
        d[name(i, 'body')] = M; put = lambda k, R3, off=(0, 0, 0): M @ G @ about(HUB[k], R3, off) @ J
        d[name(i, 'eyes')] = put('eyes', E3(*q['eyes'])); d[name(i, 'claw.L')] = put('claw.L', E3(*q['L'])); d[name(i, 'claw.R')] = put('claw.R', E3(*q['R']))
        for k in 'AB': d[name(i, 'legs.' + k)] = put('legs.' + k, E3(0, q[k][0], 0), Z * q[k][1])
        if i == N - 1: d['c9.cape'] = M @ G @ about((0, .10, .26), E3(q['cape'], 0, 0)) @ J
    k = max(.01, sin(pi * (sweat % 1))) if sweat else .01
    d['sweat'] = d['c1.body'] @ T((0, 0, .5)) @ Matrix.Diagonal((.75 + .55 * (sweat % 1),) * 2 + (.8 + .5 * (sweat % 1), 1)) @ T((0, 0, -.5)) @ (I4 if k > .02 else about((0, 0, .5), k=.01))
    return d


WAVE = lambda a, k=1.: (lambda i: (k * (8.6 * sin(a - .74 * i) + 2.2 * sin(2 * a - 1.1 * i)), k * (5.6 * sin(a - .9 * i + 1.9) + 2.4 * sin(2 * a - .8 * i + 1))))


def arms(i, a, wild=1.):
    """Everybody balances with his claws. The one with the sign keeps it up, and so does the king with his flag"""
    p = 1.7 * i; s, c = sin(3 * a + p), sin(3 * a + p + 1.3)
    if i == 2: return dict(R=(4 * s, 6 * c, 5 * s), L=(-44 + 20 * wild * c, 0, 14), eyes=(-6, 0, 12 * sin(a)))
    if i == N - 1: return dict(R=(-16 + 5 * s, 4 + 5 * c, -8), L=(-46 + 16 * c, 0, 14), eyes=(4, 9 * sin(a), 0), cape=-14 + 12 * sin(2 * a))
    if i == HANDSTAND: return dict(L=(16 * s, 0, 14 + 12 * c), R=(16 * c, 0, -14 - 12 * s), eyes=(8 * s, 12 * c, 0), A=(5 * s, 0), B=(5 * c, 0))
    return dict(L=(-34 + 24 * wild * s, 0, 14 + 6 * c), R=(-34 + 24 * wild * c, 0, -14 - 6 * s), eyes=(6 * s, 9 * sin(a + p), 0))


def run_legs(a): return dict(A=(15 * sin(a), .030 * max(0, cos(a))), B=(-15 * sin(a), .030 * max(0, -cos(a))))


def wobble(f):
    """All loops start here. The one at the bottom does the running, towards +X as crabs do"""
    a = tau * (f - 1) / 48; r = tau * (f - 1) / 8; base = T((.10 * sin(a + 2.6), 0, .02 * abs(sin(r))), (0, 4 * sin(a + 2.4), 0))
    return crabs(stack(base, WAVE(a), twist=lambda i: 7 * sin(a + i)), lambda i: {**arms(i, a), **(run_legs(r) if i == 0 else {})}, 3 * (f - 1) / 48)


def wobble_frames(f):
    a = tau * (f - 1) / 48
    return stack(T((.10 * sin(a + 2.6), 0, 0), (0, 4 * sin(a + 2.4), 0)), WAVE(a), twist=lambda i: 7 * sin(a + i))


def build_up(f):
    """Out of the sand, all around, and then up, one after the other. The king last, of course"""
    t = f - 1; end = wobble_frames(1); goal = stack(end[0] @ SLOT[0].inverted() @ I4, lambda i: tuple(x * smoothstep(20, 40, t) for x in WAVE(0)(i)), twist=lambda i: 7 * sin(i)); out = []
    for i in range(N):
        g = goal[i] if t < 40 else end[i]
        if i == 0: ground = T((0, 0, -.95 + .95 * smoothstep(0, 5, t)), (0, 0, TURN[0])); u = 1 if t > 5 else 0; out.append(g if u else ground); continue
        a = tau * i / 8 + .3; r = 1.25 + .22 * (i % 2); d = 1.5 * (i % 3); s0 = 5 + 3.1 * i; s1 = s0 + 7.5
        ground = T((r * cos(a), r * sin(a), (-.55 * SIZE[i] - .1) * (1 - smoothstep(d, d + 5, t)) + .05 * abs(sin(t * .9 + i)) * smoothstep(d + 4, d + 6, t)), (0, 0, TURN[i] + 10 * sin(t * .8 + i)))
        if i == HANDSTAND: ground = ground @ (INNER[i] @ Matrix.Scale(1 / SIZE[i], 4)).inverted()      # he still stands on his feet here
        u = max(0, min(1, (t - s0) / (s1 - s0))); out.append(mix(ground, g, u, .55 + .12 * i))
    return crabs(out, lambda i: {**arms(i, 0, 1), **(run_legs(tau * t / 8) if i and t < 5 + 3.1 * i else {}), **(dict(L=(-60, 0, 16), R=(-60, 0, -16)) if 0 < t - 5 - 3.1 * i < 7 and i != 2 else {})})


def snap(f):
    """Everybody throws up everybody else, and the king snips something out of the sky on frame 9"""
    t = f - 1; q = ease([(0, 1), (4, .86), (8, 1.30), (11, 1.12), (16, .95), (20, 1)], t); k = 1 - .75 * smoothstep(0, 4, t) * (1 - smoothstep(14, 20, t)); a = 0
    base = T((.10 * sin(2.6) * k, 0, 0), (0, 4 * sin(2.4) * k, 0)); cl = ease([(0, 0), (4, 26), (7, 34), (8, -26), (12, -20), (20, 0)], t); h = smoothstep(0, 4, t) * (1 - smoothstep(14, 20, t))

    def parts(i):
        d = arms(i, a); up = lambda v, x: tuple(p + (r - p) * h for p, r in zip(v, x))
        if i == N - 1: return {**d, 'L': (d['L'][0] - 30 * h, 0, 14 + cl), 'cape': 20 * h + d['cape'], 'eyes': (-14 * h + 4, 0, 0)}
        if i in (2, HANDSTAND): return d
        return {**d, 'L': up(d['L'], (-84, 0, 10)), 'R': up(d['R'], (-84, 0, -10))}
    return crabs(stack(base, WAVE(a, k), lambda i: q, lambda i: 7 * sin(i)), parts)


HIT = 21


def fall(f):
    """Leans back, thinks about it, and goes over towards +X. Hits the ground on frame 21, and everybody digs himself in"""
    t = f - 1; e = 0.; a = 0.
    u = max(0, min(1, (t - 8) / (HIT - 9))); lean = -9 * smoothstep(0, 6, t) * (1 - smoothstep(7, 11, t)); down = 90 * u ** 2.1
    keep = 1 - smoothstep(0, 7, t); whip = 3.4 * sin(pi * u) ** 1.2 - 1.3 * smoothstep(0, 6, t) * (1 - smoothstep(7, 11, t))
    base = T((.10 * sin(2.6) * keep + .10 * u, 0, .52 * smoothstep(.45, 1, u)), (0, 4 * sin(2.4) * keep + lean + down, 0))
    lie = stack(base, lambda i: tuple(x * keep + w for x, w in zip(WAVE(a)(i), (whip, 0))), twist=lambda i: 7 * sin(i) * keep)
    rnd = random.Random(12); out = []
    for i in range(N):
        y, x, h, late, turn = rnd.uniform(-.55, .55), rnd.uniform(-.15, .45), rnd.uniform(.35, .75) + .05 * i, rnd.uniform(0, 3), rnd.uniform(-80, 80)
        if t < HIT - 1: out.append(lie[i]); continue
        # thrown up again by the blow, lands on his feet, dizzy, and leaves through the sand
        s = lie[i].translation; v = max(0, min(1, (t - HIT + 1) / (11 + late))); dz = smoothstep(33, 36, t) * (1 - smoothstep(44, 47, t)); dig = smoothstep(46 + late, 54 + late, t)
        end = T((s.x + x, y, -(.62 * SIZE[i] + .12) * dig), (6 * sin(t * .75 + i) * dz, 7 * cos(t * .75 + i) * dz, turn + 24 * sin(t * 1.9) * smoothstep(45, 47, t)))
        if i == HANDSTAND: end = end @ (INNER[i] @ Matrix.Scale(1 / SIZE[i], 4)).inverted()
        out.append(mix(lie[i], end, v, h))

    def parts(i):
        d = arms(i, a); p = smoothstep(4, 9, t) * (1 - smoothstep(30, 36, t)); w = sin(t * 1.7 + i) * p; z = smoothstep(34, 37, t)
        if i == 2: return {**d, 'L': tuple(x + (y - x) * p for x, y in zip(d['L'], (-80 + 24 * w, 0, 14))), 'eyes': (0, 24 * sin(t * .75) * z, 0)}
        return {**d, 'L': tuple(x + (y - x) * p for x, y in zip(d['L'], (-80 + 26 * w, 0, 20))), 'R': tuple(x + (y - x) * p for x, y in zip(d['R'], (-80 - 26 * w, 0, -20))), 'eyes': (14 * p, 24 * sin(t * .75 + i) * z, 0), **({'R': d['R']} if i == N - 1 else {}), 'A': (16 * w, 0), 'B': (-16 * w, 0)}
    return crabs(out, parts)


def build():
    collection('Wobbly Tower'); root = empty('WobblyTower'); rig = rig_up(root); got = borrow('more-weapons/crab-crew.blend', 'Crab_Mesh', 'King_Mesh')
    for o in got.values(): COL.objects.link(o); o.parent = None; o.matrix_basis = I4.copy(); [o.modifiers.remove(m) for m in list(o.modifiers)]
    crab, king = thin(got['Crab_Mesh'], .60), thin(got['King_Mesh'], .75); parts = []
    for i in range(N):
        o = (king if i == N - 1 else crab).copy(); o.data = o.data.copy(); COL.objects.link(o); parts.append(stand(o, i))
    D.objects.remove(crab); D.objects.remove(king); ex = extras(rig); ex.modifiers.clear()
    full = join('WobblyTower_Mesh', parts + [ex], rig); clean(full); full.hide_render = False
    for n, k, fn in (('Tower_Fall', 61, fall), ('Tower_Snap', 21, snap), ('Tower_Build', 41, build_up), ('Tower_Wobble', 49, wobble)): absclip(rig, n, k, fn)
    return full


if __name__ == '__main__':
    begin(); full = build(); low = {1: [lighter(full, 1, .36)], 2: [lighter(full, 2, .12)]}
    for o in D.objects:
        if o.type == 'MESH': print('OUT', o.name, tris(o), [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials], len(o.find_armature().data.bones))
    save('wobbly-tower', {'': [full], '-lod1': low[1], '-lod2': low[2]})
