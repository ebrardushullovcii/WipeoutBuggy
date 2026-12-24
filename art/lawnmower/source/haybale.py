"""What comes out of the chute: a small surfer, tied up as a hay bale. Head at one end, feet at the other.

python haybale.py clip                       surfer-baled.blend: the clip Surfer_Baled on the shared skeleton, for all six looks
python haybale.py                            hay-bale.blend: the bale without the surfer, three levels
python haybale.py check                      hay against all six looks, and a GLB out and in again
python haybale.py look [percent] [samples]   a picture in work"""
import math, os, sys
from math import pi, sin, tau
HERE = os.path.dirname(os.path.abspath(__file__)); FOLDER = os.path.dirname(HERE); ART = os.path.dirname(FOLDER); ASK = sys.argv[1:] or ['build']; RADIUS, HALF = .46, .40
LOOKS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')

if ASK[0] == 'clip':
    p = os.path.join(ART, 'evolutions', 'gift-wrap', 'source', 'surfers.py'); sys.argv = ['x']; G = {'__file__': p, '__name__': 'clips'}
    exec(open(p, encoding='utf8').read(), G); G['HOME'] = FOLDER; pose = G['pose']

    def baled(arm, f):
        """On his back, head to -Y. Arms are in the hay. Feet kick, the head looks for whoever did this. Root in the middle of the bale."""
        a = tau * (f - 1) / 12; w = tau * (f - 1) / 24; s = sin(a)
        pose(arm, (90, 180, 0), (0, .13, -.69), (0, 0, 0), (-2, 0, 0), (10 + 7 * sin(2 * w), 9 * sin(w), 20 * sin(w)), ua=((-.10, .03, -1), (.10, .03, -1)), fa=((.10, -.10, -1), (-.10, -.10, -1)),
             th=((-.05, -.03, -1), (.05, -.03, -1)), ca=((-.16, .10 - .34 * s, -.95), (.16, .10 + .34 * s, -.95)), foot=((14 * s, 0, -16), (-14 * s, 0, 16)))
    G['save']('surfer-baled', {'Surfer_Baled': (24, baled)}); raise SystemExit

sys.path.insert(0, os.path.join(ART, 'car-boards', 'source'))
from common import kit, tool
from kit import *
HAY, PALE, GOLD, GREEN, RED = 'dcb44a', 'f6e39a', 'a87a24', '86bb3e', 'e8584a'


def bale(b):
    """A round bale on its side, axis along Y, middle at the origin."""
    r = brush.Random(3); n, l = ((24, 11), (14, 8), (9, 3))[b.level], b.level; ph = [r.uniform(0, tau) for _ in range(4)]
    def R(y, a):                                        # the two strings pull it in
        e = abs(y) / HALF; dent = .035 * sum(math.exp(-((y - s * .19) / .045) ** 2) for s in (-1, 1)); return RADIUS * (1 - .16 * max(0, e - .55) ** 2 / .2) - dent + .012 * sin(3 * a + ph[0]) + .008 * sin(5 * a + 9 * y + ph[1]) + .007 * sin(97 * y + 2 * a)
    P = lambda y, a, o=0: V(((R(y, a) + o) * cos(a), y, (R(y, a) + o) * sin(a)))
    ys = [-HALF, -.375, -.345, -.32, -.29, -.265, -.235, -.21, -.19, -.17, -.145, -.115, -.09, -.06, -.035, 0, .03, .065, .09, .12, .145, .17, .19, .21, .235, .27, .295, .325, .35, .38, HALF] if not l else [HALF * (2 * i / (n[1] - 1) - 1) for i in range(n[1])]; pts, F, C = [], [], []
    for y in ys: pts += [P(y, tau * i / n[0]) for i in range(n[0])]
    for j in range(len(ys) - 1):
        run, c = 0, HAY
        for i in range(n[0]):                           # colour runs round the bale in streaks, like the hay was wound
            if not run: run = r.randint(2, 6); c = mix(HAY, r.choice((PALE, PALE, GOLD)), r.uniform(.1, .85))
            run -= 1; q = (i + 1) % n[0]; F.append([j * n[0] + i, (j + 1) * n[0] + i, (j + 1) * n[0] + q, j * n[0] + q]); C.append(c)
    b.add(pts, F, C, True, None, .03)
    for s in (-1, 1):                                   # the ends, wound like a cinnamon roll, open round the neck and the knees
        rings = (1, .82, .62, .42, .30, .0) if not l else (1, .55, .0); k = len(b.v); pts, F, C = [], [], []
        for t, q in enumerate(rings): pts += [V((R(s * HALF, a) * q * cos(a), s * (HALF + (0, .035, .050, .045, .0, -.10)[t] if not l else s * s * (HALF + (0, .05, -.02)[t])), R(s * HALF, a) * q * sin(a))) for a in [tau * i / n[0] for i in range(n[0])]]
        for t in range(len(rings) - 1):
            for i in range(n[0]): q = (i + 1) % n[0]; f = [t * n[0] + i, t * n[0] + q, (t + 1) * n[0] + q, (t + 1) * n[0] + i]; F.append(f if s < 0 else f[::-1]); C.append(mix((PALE, GOLD)[(t + (i > n[0] * .5)) % 2], HAY, r.uniform(.2, .7)))
        b.add(pts, F, C, True, None, .03)
    def straw(p, d, up, length, w, col, bend=0.):
        d = V(d).normalized(); up = V(up).normalized(); s = d.cross(up).normalized(); q = [p, p + d * length * .55 + up * bend * .4 * length, p + d * length + up * bend * length]
        b.add([q[0] + s * w, q[0] - s * w, q[0] + up * w, q[1] + s * w, q[1] - s * w, q[1] + up * w, q[2]], [[1, 0, 3, 4], [0, 2, 5, 3], [2, 1, 4, 5], [4, 3, 6], [3, 5, 6], [5, 4, 6]], col, False, None, .03)
    cols = (PALE, PALE, HAY, GOLD, GREEN)
    if l < 2:
        b.d = 1
        for i in range((130, 34)[l]):                    # lying straws round the bale
            a = r.uniform(0, tau); y = r.uniform(-.36, .36); o = V((cos(a), 0, sin(a))); t = V((-sin(a), 0, cos(a))) * r.choice((-1, 1)); straw(P(y, a, -.006), t + V((0, r.uniform(-.35, .35), 0)) - o * .12, o, r.uniform(.16, .36), .0135, r.choice(cols), -.20)
        for i in range((110, 26)[l]):                    # and those that stick out at the ends
            a = r.uniform(0, tau); s = r.choice((-1, 1)); q = r.uniform(.45, .97); o = V((cos(a), 0, sin(a))); straw(o * RADIUS * q * .95 + V((0, s * (HALF + .01), 0)), V((o.x * r.uniform(.1, .9), s, o.z * r.uniform(.1, .9))), o, r.uniform(.08, .20), .0125, r.choice(cols), r.uniform(-.1, .3))
    b.d = 0; m = (30, 16, 9)[l]                         # string, twice round, with a bow on top
    for s in (-1, 1): b.tube([P(s * .19, tau * i / m, .012) for i in range(m + 1)], .017, (6, 4, 3)[l], RED)
    if l < 2:
        k = P(.19, pi / 2, .02); b.ball(k, (.040, .040, .034), RED, (10, 7)[l], (6, 4)[l])
        for sx in (-1, 1):
            b.tube([k + V((sx * .11 * sin(t) * 1.1, -.03 + .055 * cos(t), .02 + .075 * sin(t / 2) ** 2 + .02 * sin(t))) for t in np.linspace(.15, pi * 1.0, (9, 5)[l])] + [k], .013, (6, 4)[l], RED); b.tube([k, k + V((sx * .07, .06, .0)), k + V((sx * .13, .12, -.045))], .012, (6, 4)[l], RED)
        d = P(-.05, 1.05, .0); M = Matrix.Translation(d + V((.03, 0, .05))) @ rot('Y', 32); b.tube([d, d + V((.03, 0, .05))], .010, 5, '4f9430'); j = (9, 7)[l]              # one daisy came along
        for i in range(j): b.ball((0, 0, 0), 1, 'fffaf0', (6, 5)[l], (4, 3)[l], M @ rot('Z', 360 * i / j) @ Matrix.Translation((.052, 0, 0)) @ Matrix.Diagonal((.038, .018, .008, 1)))
        b.ball((0, 0, .004), (.026, .026, .015), 'ffc93a', 8, 5, M)


def skin(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); P = [e.matrix_world @ v.co for v in m.vertices]; F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return P, F


def surfer(look, level=0, frame=1):
    """One of the six looks, playing the clip. Boards stay behind."""
    with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (a, b): b.objects = ['surfer-crowd', 'surfer-%s_LOD%d' % (look, level)]
    with bpy.data.libraries.load(FOLDER + '/surfer-baled.blend') as (a, c): c.actions = ['Surfer_Baled']
    s = bpy.context.scene; rig, o = b.objects; [s.collection.objects.link(q) for q in (rig, o)]; rig.animation_data_clear(); rig.animation_data_create().action = c.actions[0]; rig.animation_data.action_slot = c.actions[0].slots[0]
    g = o.vertex_groups['board'].index; keep = bmesh.new(); keep.from_mesh(o.data); d = keep.verts.layers.deform.verify(); bmesh.ops.delete(keep, geom=[v for v in keep.verts if v[d].get(g, 0) > .5], context='VERTS'); o.data = o.data.copy(); keep.to_mesh(o.data); keep.free(); s.frame_set(frame); return rig, o


if ASK[0] == 'build':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0; mats = materials(); out = []
    for k in range(3): b = Batch(3); b.level = k; bale(b); b.soften(rays=24, reach=.3); o = b.object('HayBale' + ('_LOD%d' % k if k else ''), mats); o['radius_m'] = RADIUS; o['front'] = '-Y'; o.hide_render = k > 0; o.hide_set(k > 0); out.append(tris(o))
    for f in list(bpy.data.fonts): bpy.data.fonts.remove(f)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=FOLDER + '/hay-bale.blend', compress=True); print('RESULT hay bale', out, [round(q, 2) for q in bpy.data.objects['HayBale'].dimensions])
if ASK[0] == 'check':
    bpy.ops.wm.open_mainfile(filepath=FOLDER + '/hay-bale.blend'); P, F = skin(bpy.data.objects['HayBale']); bad = 0
    for l in LOOKS:
        rig, o = surfer(l); far = 0; low = 9; arms = [g.index for g in o.vertex_groups if g.name.startswith(('hand', 'forearm', 'upperarm', 'clavicle', 'chest', 'spine', 'pelvis'))]; mine = [v.index for v in o.data.vertices if v.groups and max(v.groups, key=lambda g: g.weight).group in arms]
        for f in range(1, 25, 2): bpy.context.scene.frame_set(f); S, _ = skin(o); far = max(far, max(sqrt(S[i].x ** 2 + S[i].z ** 2) for i in mine if abs(S[i].y) < HALF)); head = min(p.y for p in S); feet = max(p.y for p in S)
        a = [np.array(skin(o)[0]) for f in (1, 25) if not bpy.context.scene.frame_set(f)]; loop = float(np.abs(a[0] - a[1]).max()); ok = far < RADIUS - .035 and loop < 1e-3; bad += not ok; print('RESULT', l, 'body reaches %.3f m from the axis, hay %.2f' % (far, RADIUS), 'head sticks out %.2f m, feet %.2f m' % (-head - HALF, feet - HALF), 'loop closes %.4f' % loop, 'OK' if ok else 'BAD'); [bpy.data.objects.remove(q) for q in (rig, o)]
    T = {o.name: tris(o) for o in bpy.data.objects}; [o.hide_set(False) for o in bpy.data.objects]; bpy.ops.export_scene.gltf(filepath=FOLDER + '/hay-bale.glb', use_selection=False); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=FOLDER + '/hay-bale.glb'); N = {o.name: tris(o) for o in bpy.data.objects if o.type == 'MESH'}; bad += N != T; print('RESULT GLB comes back', N == T, T, '| PASSED' if not bad else '| FAILED')
if ASK[0] == 'look':
    pct, spp = [int(q or d) for q, d in zip((ASK[1:] + ['', ''])[:2], (60, 12))]; S = tool('studio', 'map-dam', 'pieces', 'last-ride', 'source', 'studio.py'); bpy.ops.wm.open_mainfile(filepath=FOLDER + '/hay-bale.blend'); s = bpy.context.scene; H = bpy.data.objects['HayBale']; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if 'LOD' in o.name]
    for i, l in enumerate(LOOKS):
        x = (i % 3 - 1) * 2.0 + (.3 if i > 2 else 0); y = 1.9 * (i // 3); rig, o = surfer(l, 0, 1 + 4 * i); M = Matrix.Translation((x, y, RADIUS)) @ rot('Z', (-28, 10, 34, 152, 200, -12)[i]) @ rot('Y', (0, -28, 30, 10, -160, 60)[i]); p = skin(o); me = o.data.copy(); me.vertices.foreach_set('co', np.array([M @ q for q in p[0]], 'f').ravel()); q = bpy.data.objects.new(l, me); s.collection.objects.link(q); h = H.copy(); s.collection.objects.link(h); h.matrix_world = M; [bpy.data.objects.remove(z) for z in (rig, o)]
    H.hide_render = True; mid = V((.1, .9, .5)); S.light(mid, 3.4, spp, floor=0, colour=(.40, .60, .30)); S.aim(mid, -14, 32, 6.6); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 1000, pct; s.render.filepath = FOLDER + '/work/haybale.png'; bpy.ops.render.render(write_still=True)
