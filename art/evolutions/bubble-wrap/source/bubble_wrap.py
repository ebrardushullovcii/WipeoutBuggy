# Bubble Wrap, the evolved bubble blower. One giant bubble goes around the car, and it is made of actual bubble wrap.
# Whoever attacks it goes flat against the skin and bounces off. When the little bubbles are used up, it bursts.
import os
HERE_ = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE_); ATLAS = 'BubbleWrap'; KIT = os.path.join(HERE_, '..', '..', 'nest-egg', 'source')
exec(open(KIT + '/kit.py', encoding='utf8').read())
A_ = V((2.60, 3.20, 2.45)); C_ = V((0, 0, 1.30))      # half axes and middle of the bubble. The origin is the car's origin
_mats = materials
def materials():
    # the film's colour and how much you see through it both come from its own map
    _mats(); m = MAT['glass']; t = m.node_tree; p = t.nodes['Principled BSDF']; [t.nodes.remove(n) for n in list(t.nodes) if n.type in ('TEX_IMAGE', 'SEPARATE_COLOR')]
    i = bpy.data.images.load(SRC + '/maps/BubbleWrap_Film.png', check_existing=True); i.pack(); a = t.nodes.new('ShaderNodeTexImage'); a.image = i; a.location = (-700, 300); t.links.new(a.outputs[0], p.inputs['Base Color']); t.links.new(a.outputs[1], p.inputs['Alpha'])
    p.inputs['Roughness'].default_value = .05; m.name = 'M_BubbleWrap_Film'
def skin(d, k=1.):    # the point of the bubble in direction d
    d = V(d).normalized(); return C_ + V((d.x * A_.x, d.y * A_.y, d.z * A_.z)) * k
def out(d): d = V(d).normalized(); return V((d.x / A_.x, d.y / A_.y, d.z / A_.z)).normalized()
SIDES = {'front': -Y, 'back': Y, 'left': X, 'right': -X}
def weigh(d):         # how much of a dent on each side this spot takes part in
    d = V(d).normalized(); w = {k: smoothstep(.60, .97, d.dot((s - Z * .12).normalized())) for k, s in SIDES.items()}; w['skin'] = 1 - sum(w.values()); return {k: x for k, x in w.items() if x > .001}
def fmap(u, v): return (u, 1 / 3 + v * 2 / 3)      # the film fills the upper two thirds of its map, one small bubble the corner below
def low(p): return V((p.x, p.y, max(.015, p.z)))
def film(b, n=48, m=22):
    # open below, so nothing is drawn under the car
    b.mat = 'glass'; e0 = degrees(asin(-(C_.z - .015) / A_.z)); G = []
    for j in range(m + 1):
        el = e0 + (90 - e0) * j / m
        if j == m: G.append([b.vt(skin(Z), {'skin': 1})] * (n + 1)); break
        G.append([b.vt(low(skin(P(360 * i / n - 180, el))), weigh(P(360 * i / n - 180, el))) for i in range(n)]); G[-1].append(G[-1][0])
    for j in range(m):
        va, vb = [(skin(P(0, e0 + (90 - e0) * k / m)).z) / (C_.z + A_.z) for k in (j, j + 1)]
        for i in range(n):
            q = [(G[j][i], (i / n, va)), (G[j][i + 1], ((i + 1) / n, va)), (G[j + 1][i + 1], ((i + 1) / n, vb)), (G[j + 1][i], (i / n, vb))]; q = q[:3] if j == m - 1 else q; b.fc([a for a, _ in q], 'WATER', [fmap(*c) for _, c in q])
    b.mat = 'paint'
def stroke(b, q, w, sw):
    # painted shine lying on the skin
    p = catmull([P(*x) for x in q], 5); n = len(p); v0, f0 = len(b.v), len(b.f)
    for i, c in enumerate(p):
        a, z = skin(c, 1.004), (skin(p[min(i + 1, n - 1)]) - skin(p[max(i - 1, 0)])).normalized(); s = z.cross(out(c)); t = i / (n - 1); k = w * 1.45 * sin(pi * min(1, max(0, .06 + .9 * t))) ** .6; [b.vt(low(a + s * k * e), weigh(c)) for e in (1, -1)]
    for i in range(n - 1): b.fc([v0 + 2 * i, v0 + 2 * i + 1, v0 + 2 * i + 3, v0 + 2 * i + 2], sw)
    b.close(v0, f0, out(P(*q[len(q) // 2])))
def bump(b, d, r, seg=10):
    # one small bubble of the wrap, with a glint of its own
    o = out(d); c = skin(d, .998); w = weigh(d); M = aim(c, o); b.mat = 'glass'; R3 = M.to_3x3(); G = []
    for k, (q, z) in enumerate(((1, 0), (.86, .34), (.50, .58))): G.append([b.vt(c + R3 @ V((q * r * cos(tau * i / seg), q * r * sin(tau * i / seg), z * r)), w) for i in range(seg)])
    top = b.vt(c + o * r * .66, w); uv = lambda i, k: (.125 + .120 * (1, .82, .46)[k] * cos(tau * i / seg), 1 / 6 + .160 * (1, .82, .46)[k] * sin(tau * i / seg))
    for k in range(2):
        for i in range(seg): j = (i + 1) % seg; b.fc([G[k][i], G[k][j], G[k + 1][j], G[k + 1][i]], 'WATER', [uv(i, k), uv(j, k), uv(j, k + 1), uv(i, k + 1)])
    for i in range(seg): j = (i + 1) % seg; b.fc([G[2][i], G[2][j], top], 'WATER', [uv(i, 2), uv(j, 2), (.125, 1 / 6)])
    b.mat = 'paint'; up = (Z - o * Z.dot(o)).normalized(); sd = up.cross(o); v0, f0 = len(b.v), len(b.f); L = [radians(x) for x in (100, 128, 156, 184)]
    for i, a in enumerate(L):     # the glint: a short arc on the upper left
        e = sd * cos(a) + up * sin(a); t = .045 + .075 * sin(pi * (i + .35) / 3.7); [b.vt(c + e * r * q + o * r * z, w) for q, z in ((.80 + t, .42 - t * .9), (.80 - t, .42 + t * .9))]
    for i in range(3): b.fc([v0 + 2 * i, v0 + 2 * i + 1, v0 + 2 * i + 3, v0 + 2 * i + 2], 'white')
    b.close(v0, f0, o)
def sheet(b, az, el, w, h, art, n=10, m=8, curl=(1, 1), bone=None, roll=0):
    # a sticker on the skin, one corner coming off
    d0 = P(az, el); o0 = out(d0); up = (Z - o0 * o0.z).normalized(); sd = up.cross(o0); up, sd = up * cos(radians(roll)) + sd * sin(radians(roll)), sd * cos(radians(roll)) - up * sin(radians(roll)); v0, f0 = len(b.v), len(b.f)
    for j in range(m + 1):
        for i in range(n + 1):
            x, y = (i / n - .5) * w, (j / m - .5) * h; p = skin(d0) + sd * x + up * y - C_; d = V((p.x / A_.x, p.y / A_.y, p.z / A_.z)); q = skin(d, 1.007); k = max(0, (abs(i / n - .5) + abs(j / m - .5) - .74) / .26) if (i / n - .5) * curl[0] > 0 and (j / m - .5) * curl[1] > 0 else 0
            b.vt(low(q + out(d) * .20 * k * k), {bone: 1} if bone else weigh(d))
    for j in range(m):
        for i in range(n): a = v0 + j * (n + 1) + i; b.fc([a, a + 1, a + n + 2, a + n + 1], art, [(i / n, j / m), ((i + 1) / n, j / m), ((i + 1) / n, (j + 1) / m), (i / n, (j + 1) / m)])
    b.close(v0, f0, o0)
def tape(b):
    # once round near the ground, not quite straight. Its loose end sticks out at the back
    fine = [P(197 + .25 * i, -17 + 3.4 * sin(radians(217 + .25 * i))) for i in range(1441)]; L = [0]
    for a, e in zip(fine, fine[1:]): L.append(L[-1] + (skin(e) - skin(a)).length)
    rep = round(L[-1] / 1.05); n = rep * 5; c = []; k = 0; v0, f0 = len(b.v), len(b.f)
    for i in range(n + 1):     # even steps, five to a word, so no letter is cut
        while k < 1440 and L[k] < L[-1] * i / n - 1e-6: k += 1
        c.append(fine[k])
    for i, d in enumerate(c):
        o = out(d); t = (skin(c[min(n, i + 1)]) - skin(c[max(0, i - 1)])).normalized(); s = o.cross(t).normalized(); s = s if s.z > 0 else -s; [b.vt(low(skin(d, 1.006) + s * e), weigh(d)) for e in (-.165, .165)]
    for i in range(n): x0, x1 = i % 5 / 5, i % 5 / 5 + .2; b.fc([v0 + 2 * i, v0 + 2 * i + 2, v0 + 2 * i + 3, v0 + 2 * i + 1], 'tape', [((x0 + 1) / 3, 0), ((x1 + 1) / 3, 0), ((x1 + 1) / 3, 1), ((x0 + 1) / 3, 1)])
    d = c[-1]; o = out(d); t = (skin(c[-1]) - skin(c[-2])).normalized(); s = o.cross(t).normalized(); s = s if s.z > 0 else -s; q = [skin(d, 1.008) + t * .15 * k + o * .030 * k * k for k in range(5)]; w = weigh(d)
    for side in (1, -1):
        v0, f0 = len(b.v), len(b.f); [b.vt(low(p + s * e - o * .004 * (side < 0)), w) for p in q for e in (-.165, .165)]
        for k in range(4): f = [v0 + 2 * k, v0 + 2 * k + 2, v0 + 2 * k + 3, v0 + 2 * k + 1]; b.fc(f if side > 0 else f[::-1], 'tapeback' if side < 0 else 'tape', None if side < 0 else [((1 + k * .15) / 3, 0), ((1 + (k + 1) * .15) / 3, 0), ((1 + (k + 1) * .15) / 3, 1), ((1 + k * .15) / 3, 1)])
        b.close(v0, f0, o * side)
EYE = V((0, 6.6, 3.45))          # the chase camera behind the buggy
def window(az, el):
    # the camera looks through here at the car and the road ahead, so there are no small bubbles in the way, neither on this side nor on the far one
    p = skin(P(az, el)); d = p - EYE; return abs(degrees(atan2(d.x, -d.y))) < 17.5 and degrees(atan2(d.z, hypot(d.x, d.y))) > -26
def spots():
    # rows of small bubbles, each row shifted by half a step, as on a real sheet. Clear above, where the driver looks out
    S = []
    for r, (el, n) in enumerate(((-6, 34), (3, 34), (12, 34), (21, 32), (30, 29))):
        for i in range(n): S.append((360 * (i + .5 * (r % 2)) / n, el, r, i))
    return S
def bubble_wrap():
    root = empty('BubbleWrap'); bn = {'root': ((0, 0, 0), None), 'skin': (C_, 'root'), 'label_front': (skin(P(-24, 44)), 'skin'), 'label_back': (skin(P(207, 8)), 'skin'), 'bits': (C_, 'root')}
    for k, s in SIDES.items(): bn[k] = (skin(s - Z * .12), 'skin')
    rig = armature('BubbleWrap_Rig', bone_table(bn), root); b = B(); film(b); b.make('Wrap_Film', rig=rig, sharp=180)
    b = B(); [stroke(b, *q) for q in ((((-70, 38), (-58, 50), (-38, 60), (-16, 66)), .080, 'white'), (((-74, 26), (-71, 31)), .085, 'white'), (((128, 38), (139, 52), (166, 63)), .075, 'white'), (((121, 27), (124, 32)), .065, 'white'),
        (((60, 40), (54, 52), (34, 64)), .036, 'pink'), (((68, 38), (63, 52), (44, 66)), .030, 'yellow'), (((236, 38), (224, 52), (208, 63)), .034, 'aqua'), (((244, 38), (234, 53), (216, 66)), .028, 'pink'))]
    tape(b); b.make('Wrap_Tape', rig=rig, sharp=180)
    b = B(); sheet(b, -24, 44, 1.10, 1.10, 'sticker', bone='label_front', roll=-8); sheet(b, 207, 8, 1.15, .92, 'nopop', bone='label_back', roll=6, curl=(-1, 1)); b.make('Wrap_Labels', rig=rig, sharp=180)
    busy = lambda az, el: any((skin(P(az, el)) - skin(P(*c))).length < q for c, q in (((207, 8), .86),))
    for g in range(3):
        b = B(); [bump(b, P(az, el), .205) for az, el, r, i in spots() if (i + r) % 3 == g and not busy(az, el) and not window(az, el)]; b.make('Wrap_Bumps_%d' % (g + 1), rig=rig, sharp=180)
    b = B(); b.bone = 'bits'; q = random.Random(4)
    for i in range(46):
        z = 1 - 1.35 * (i + .5) / 46; a = i * 2.4; d = V((sqrt(1 - z * z) * sin(a), sqrt(1 - z * z) * cos(a), z)); l = q.uniform(.45, .95); c = skin(d, .93); o = out(d); b.tube([c, c + o * l * .45, c + o * l * .85, c + o * l], [.095, .075, .045, 0], ('aqua', 'foam', 'pink', 'white')[i % 4], 6)
        for k in range(2): e = (d + V([q.gauss(0, .16) for _ in range(3)])).normalized(); b.ball(skin(e, q.uniform(1.05, 1.32)), q.uniform(.045, .13), ('white', 'aqua', 'foam')[(i + k) % 3], 6, 4)
    b.make('Wrap_Burst', rig=rig)
    empty('Wrap_Middle', root, tuple(C_), (0, 0, 0), .4, 'ARROWS'); G0 = V((0, 0, 0))
    def base(s=(1, 1, 1), lean=I4): return {'root': I4, 'skin': lean @ at(G0, scl(*s)), 'bits': at(C_, ev(0))}     # grows and squashes from the ground, so it always sits on it
    def wob(f): a = tau * (f - 1) / 48; q = .016 * sin(2 * a); return base((1 + q, 1 + .014 * sin(2 * a + 2), 1 - 1.3 * q), at(G0, Matrix.Shear('XY', 4, (.018 * sin(a), .014 * cos(a)))))
    def grow(f):
        # out of the tuba, over the car, and far too big for a moment
        t = f - 1; k = keys(t, [(0, .10), (6, .62), (12, 1.14), (16, .94), (20, 1.03), (24, 1)]); q = .16 * sin(t * .9) * max(0, 1 - t / 24); D = base((k * (1 + q), k * (1 + q), k * (1 - q)))
        if t < 10: D['skin'] = Matrix.Translation((0, -.2 * (1 - t / 10), 1.6 * (1 - smoothstep(0, 10, t)))) @ D['skin']
        return base() if t == 24 else D
    def hit(side):
        n = SIDES[side]; ax = 'xy'[abs(n.y) > .5]
        def fn(f):
            # sinks in as far as somebody is thick, holds him for a moment, and throws him back. The wave runs through the whole skin
            t = f - 1; p = keys(t, [(0, 0), (2, .62), (4, .54), (6, .58), (8, -.42), (11, .20), (14, -.08), (18, 0)]); r = .05 * sin(t * 1.15) * max(0, 1 - t / 18); s = [1 + r, 1 + r, 1 - r]; s[0 if ax == 'x' else 1] = 1 - r; D = base(s); D[side] = D['skin'] @ Matrix.Translation(-n * p); return base() if t in (0, 18) else D
        return fn
    def burst(f):
        # one last deep breath, bang, and the labels come down like leaves
        t = f - 1; k = keys(t, [(0, 1), (2, .95), (4, 1.13)]) if t < 5 else .002; D = base((k, k, k)); D['bits'] = at(C_, ev(0 if t < 4 else keys(t, [(4, .80), (7, 1.18), (15, .002)]) if t < 15 else 0)) if t >= 4 else D['bits']
        if t >= 5:
            for n, s, tw in (('label_front', -1, 1), ('label_back', 1, -1)):
                u = min(1, (t - 5) / 24); c = V(bn[n][0]); D[n] = at(c, rot('Z', 150 * u * tw) @ rot('X', -s * 78 * smoothstep(0, .5, u) + 22 * sin(u * 14)) @ ev(keys(t, [(26, 1), (30, .002)])), (.5 * sin(u * 10) * tw, s * 1.5 * u, .7 * sin(min(1, u * 3) * pi) - (c.z - .15) * u * u))
        return D
    clip(rig, 'Wrap_Float', 49, lambda f: move(rig, wob(f)), 2); clip(rig, 'Wrap_Grow', 25, lambda f: move(rig, grow(f)), 1); clip(rig, 'Wrap_Burst', 31, lambda f: move(rig, burst(f)), 1)
    for k in SIDES: clip(rig, 'Wrap_Hit_' + k.capitalize(), 19, lambda f, h=hit(k): move(rig, h(f)), 1)
    rest(rig); return root
LODS = {'Wrap_Film': (.45, .16), 'Wrap_Tape': (.6, .6), 'Wrap_Labels': (.35, .1), 'Wrap_Bumps_1': (.45, .2), 'Wrap_Bumps_2': (.45, .2), 'Wrap_Bumps_3': (.45, .2), 'Wrap_Burst': (.4, .15)}
def build(layout=True): collection('Bubble wrap'); bubble_wrap()
