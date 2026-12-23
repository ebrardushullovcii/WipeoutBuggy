# Pictures on the real coast map, run by shots.py. The staging helpers are the monster truck's.
s_ = open(ART + '/monster-truck/source/coast.py', encoding='utf8').read(); exec(compile(s_[:s_.index("KID = ART")], 'coast', 'exec')); KID = ART + '/surfers/surfer.blend'; walk = actors(KID, [('', f) for f in (1, 5, 9, 13, 17)]); px = (1600, 1000)
at = lambda q, a: Matrix.Translation(on(q)) @ tilt(q.x, q.y) @ RZ(yaw(a))
if NAME == 'coast':
    a, b = p0 + n * 1.75, p0 - n * 1.75 - d * .4; mower(at(a, d), 'nana-nitro', 10, steer=8, blades=20); buggy(at(b, d)); L = p0 + d * 8.2 + n * 2.4; camera(on(L, 1.75), on(p0, 1.05), 40, 9, 8.2); crowd(p0 - d * 26, 46, 7, 16, tuple(p0), lambda c: True, lambda c: walk)
def mown(a, b, w=.72, k=60):
    """The stripe it leaves: two lanes, one combed forward and one back, draped on the ground from a to b."""
    e = (b - a).normalized(); r = V((e.y, -e.x, 0))
    for x0, x1, c in ((-w, 0, (.30, .50, .06)), (0, w, (.13, .33, .03))):
        v = []; f = []
        for i in range(k + 1):
            for j in range(7): v.append(on(a + (b - a) * i / k + r * (x0 + (x1 - x0) * j / 6 + (.05 * sin(i * 2.4) if j in (0, 6) else 0)), .035))
        f = [(q := i * 7 + j, q + 1, q + 8, q + 7) for i in range(k) for j in range(6)]; m = D.meshes.new('stripe'); m.from_pydata(v, [], f); mt = D.materials.new('mown'); mt.use_nodes = True; B = next(q for q in mt.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); B.inputs['Base Color'].default_value = (*c, 1); B.inputs['Roughness'].default_value = .85; m.materials.append(mt); put([m], Matrix())


def clippings(at_, go, count, spread):
    """Loose blades of grass in the air."""
    v, f = [], []
    for _ in range(count):
        t = ran.random(); p = at_ + go * t + V((U(-1, 1), U(-1, 1), U(-1, 1))) * spread * (.25 + t); q = V((U(-1, 1), U(-1, 1), U(-1, 1))).normalized(); s = q.orthogonal().normalized() * .009; q *= U(.03, .075); i = len(v); v += [p - q - s, p - q + s, p + q]; f.append((i, i + 1, i + 2))
    m = D.meshes.new('clippings'); m.from_pydata(v, [], f); mt = D.materials.new('clippings'); mt.use_nodes = True; B = next(q for q in mt.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); B.inputs['Base Color'].default_value = (.24, .52, .05, 1); m.materials.append(mt); put([m], Matrix())


RED = ART + '/more-weapons/surfer-actions.blend'
if NAME == 'chase':
    # the game camera: behind and above. The crowd walks along +d, so the mower drives along -d
    mower(at(p0, -d), 'nana-nitro', 10, steer=-6, blades=50, full=.4); crowd(p0 - d * 24, 60, 5.5, 16, None, lambda c: True, lambda c: walk); camera(on(p0 + d * 6.6, 3.7), p0 - d * 3.4 + Z * .9, 32)
if NAME == 'freshcut':
    # on the grass beside the road: deck down, small surfers in at the front, bales out at the side
    g = p0 - n * 18; M = at(g, d); mower(M, 'nana-nitro', 10, steer=0, drop=1, flap=70, blades=70, full=.75, spin=10); mown(g - d * 26, g + d * .5); out = V((M @ V((-1, 0, 0)) - M.translation)).normalized(); ch = M @ V((-1.0, -.12, .30))
    for look, x, z, back, r in (('coco', .95, .62, .15, (25, 10, 20)), ('luna', 2.15, 1.45, .55, (-40, 30, 75)), ('june', 3.5, 1.55, 1.15, (15, 65, 140)), ('finn', 4.9, None, 2.1, (0, 0, 60))):
        q = ch + out * x - d * back; q = on(q, .47) if z is None else on(q, z); baled(look, Matrix.Translation(q) @ RZ(yaw(d)) @ RZ(r[2]) @ RX(r[0]) @ RY(r[1]), 5 + int(x * 4))
    clippings(ch, out * 3.2 + Z * .8 - d * .8, 700, .55); clippings(M @ V((0, 1.05, 1.6)), -d * 1.6 + Z * .5, 160, .4); scared = actors(RED, [('Surfer_Loud', f) for f in (9, 15)] + [('Surfer_HotFeet', f) for f in (4, 9, 14)]); cam = on(g + d * 7.4 + n * 6.6, 3.9)
    crowd(g + d * 2.7, 13, 1.3, 7, tuple(g), lambda c: (c - cam).length > 4.5, lambda c: scared, 1.0); crowd(g + d * 2 - n * 9, 26, 5, 14, tuple(g), lambda c: True, lambda c: walk); camera(cam, on(g + n * .7 - d * .7, .60), 34, 9)
cull()
render(px=px)
