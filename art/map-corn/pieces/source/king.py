"""King Kelvin has a job: the scarecrow's assistant. He lost his kingdom at the dam, and now birds sit on him.

His shape comes from ../../bosses/surfer-king and is only read there: his arms are stretched out, and every part gets fewer triangles and the paint's plain colours. Origin on the ground between his shoes, front -Y, 9.6 m to his crown."""
from rig import *
from animals import crow
KING = '../bosses/surfer-king/surfer-king.blend'
# Part in his file: how many triangles stay, and which bone of the piece carries it
TAKE = {'S0123_Body': (1500, 'Body'), 'S0123_Trunks': (420, 'Body'), 'S0123_Hand.L': (420, 'Body'), 'S0123_Hand.R': (420, 'Body'), 'S0123_Ring_Hand.L': (90, 'Body'), 'S0123_Stocking.L': (260, 'Legs'), 'S0123_Stocking.R': (260, 'Legs'), 'S0123_Shoe.L': (180, 'Legs'), 'S0123_Shoe.R': (180, 'Legs'),
        'S0123_Head': (1700, 'Head'), 'S0123_Eye.L': (400, 'Head'), 'S0123_Eye.R': (400, 'Head'), 'S0123_Lid.L': (120, 'Head'), 'S0123_Lid.R': (120, 'Head'), 'S0123_Brow.L': (90, 'Head'), 'S0123_Brow.R': (90, 'Head'), 'S0123_Teeth': (200, 'Head'), 'S0123_Tongue': (60, 'Head'), 'S0123_Mole': (24, 'Head'), 'S2_Wig': (1200, 'Head'), 'S2_Crown': (1000, 'Head')}
SHRINK, FEET = .62, 5.05


def shape():
    """name -> points, faces, one colour for each face."""
    before = {k: set(getattr(bpy.data, k)) for k in ('objects', 'meshes', 'armatures', 'materials', 'images', 'actions')}
    with bpy.data.libraries.load(os.path.abspath(KING)) as (a, b): b.objects = [n for n in a.objects if n[3:] in TAKE] + ['x'][:0]
    parts = [o for o in b.objects if o]; s = bpy.context.scene; rig = next(m.object for o in parts for m in o.modifiers if m.type == 'ARMATURE')
    for o in [rig, *parts]:
        if o.name not in s.collection.objects: s.collection.objects.link(o)
    rig.animation_data_clear(); view = bpy.context.view_layer
    for q in rig.pose.bones: q.matrix_basis = Matrix()
    for side, k in (('.L', 1), ('.R', -1)):      # tied to the beam
        for n, d in (('upperarm', (k, .04, .02)), ('forearm', (k, .02, .04)), ('hand', (k, -.12, -.30))):
            view.update(); q = rig.pose.bones[n + side]; now = (q.tail - q.head).normalized(); R = now.rotation_difference(V(d).normalized()).to_matrix().to_4x4(); T = Matrix.Translation(q.head); q.matrix = T @ R @ T.inverted() @ q.matrix
    view.update(); out = {}; pics = {}
    for o in parts:
        want, bone = TAKE[o.name[3:]]; o.hide_viewport = False; o.hide_set(False); mat = o.data.materials[0]; im = next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB')
        if im.name not in pics: w, h = im.size; px = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(px); pics[im.name] = px.reshape(h, w, 4)[..., :3]
        px = pics[im.name]; h, w = px.shape[:2]; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); have = sum(len(p.vertices) - 2 for p in me.polygons)
        if have > want:
            t = bpy.data.objects.new('thin', me); s.collection.objects.link(t); d = t.modifiers.new('d', 'DECIMATE'); d.ratio = want / have; view.update(); me2 = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); me = me2
        uv = me.uv_layers.active.data; cols = []
        for p in me.polygons:
            q = np.array([uv[l].uv[:] for l in p.loop_indices]); m = q.mean(0); spots = [m] + [m * .5 + c * .5 for c in q]; cols.append(np.median([px[min(h - 1, int((v % 1) * h)), min(w - 1, int((u % 1) * w))] for u, v in spots], 0))
        out[o.name[3:]] = ([V((v.co.x * SHRINK, v.co.y * SHRINK, (v.co.z - FEET) * SHRINK)) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], np.array(cols), bone)
    for k, old in before.items():
        for x in set(getattr(bpy.data, k)) - old:
            try: getattr(bpy.data, k).remove(x)
            except Exception: pass
    allc = np.concatenate([c for _, _, c, _ in out.values()]); r = np.random.default_rng(3); mid = allc[r.choice(len(allc), 30, False)]      # thirty colours are enough for a king
    for _ in range(14): near = np.argmin(((allc[:, None] - mid[None]) ** 2).sum(2), 1); mid = np.array([allc[near == i].mean(0) if (near == i).any() else mid[i] for i in range(len(mid))])
    hexed = ['%02x%02x%02x' % tuple(int(round(255 * float(np.clip(x, 0, 1)))) for x in c) for c in mid]
    return {n: (v, f, [hexed[i] for i in np.argmin(((c[:, None] - mid[None]) ** 2).sum(2), 1)], bone) for n, (v, f, c, bone) in out.items()}


def bird(m, name, parent, at_, turned, size):
    """One of the crows of the farm, sitting. Its wings are folded, and it is one stiff part."""
    c = crow(); how = c.clips['Crow_Sit'][1]; b = m.part(name, at_, parent); T = at(*at_) @ rot('Z', turned) @ Matrix.Scale(size, 4)
    for n, (p, up, pivot) in c.parts.items():
        if n in ('Flash', 'Camera'): continue
        M = Matrix()
        while n: q, up, pivot = c.parts[n]; k = how(n, .3) or Matrix(); M = Matrix.Translation(pivot) @ k @ Matrix.Translation(-pivot) @ M; n = up
        k0 = len(b.v); b.v += [T @ (M @ v) for v in p.v]; b.f += [tuple(k0 + i for i in f) for f in p.f]; b.c += p.c; b.sm += p.sm


def assistant():
    m = Model('Kelvin_Job'); S = shape(); m.part('Legs'); m.part('Body', (0, .1, 1.5), 'Legs'); top = max(v.z for v in S['S2_Crown'][0]); m.part('Head', (0, .15, 4.6), 'Body')
    for n, (v, f, c, bone) in S.items(): m.parts[bone][0].add(v, f, c, n not in ('S2_Crown',), None, 0)
    hands = {k: S['S0123_Hand.' + k][0] for k in 'LR'}; b = m.parts['Body'][0]; g = m.parts['Legs'][0]; arm = (min(v.z for v in hands['L']) + max(v.z for v in hands['L'])) / 2 + .12; far = max(v.x for v in hands['L']); r = Random(5)
    b.beam((-far - .5, .75, arm), (far + .5, .75, arm + .1), .26, WOOD); g.beam((0, .95, -.5), (.08, .95, arm + .02), .3, WOOD); g.box((0, .1, .06), (3.4, 2.4, .22), PALE, rot('Z', 3), .05)      # his place of work
    for s in (-1, 1):       # tied on, and stuffed
        for x in (far * .62, far * .82): b.lathe([(.44, -.07), (.47, 0), (.44, .07)], 9, STRAW, at(s * x, .28, arm - .02) @ rot('Y', 90) @ Matrix.Diagonal((.9, 1.35, 1, 1)), True, (False, False))
        for i in range(9): a = tau * i / 9; q = V((s * far * .90, .15, arm)); b.tube([q + V((0, .22 * cos(a), .22 * sin(a))), q + V((s * r.uniform(.25, .5), .5 * cos(a), .5 * sin(a) - .1))], [.045, .008], 3, r.choice([STRAW, 'f4d878', 'd3a740']))
        for i in range(7): a = tau * i / 7; q = V((s * .85, .15, .62)); g.tube([q + V((.30 * cos(a), .30 * sin(a), 0)), q + V((.62 * cos(a), .62 * sin(a), r.uniform(-.35, .0)))], [.045, .008], 3, r.choice([STRAW, 'f4d878']))
    front = min(v.y for v in S['S0123_Body'][0]); z = 2.55; T = at(0, front - .16, z) @ rot('Y', -4); b.box((0, 0, 0), (2.5, .12, 1.05), CREAM, T, .04); b.write('ASSISTANT', .5, RED, T @ at(0, -.08, .17), 0, wide=2.2); b.write('PLEASE FEED', .3, INK, T @ at(0, -.08, -.27), 0, wide=1.8)
    for s in (-1, 1): b.tube([(s * 1.1, front - .14, z + .5), (s * .75, front * .55, 4.1)], [.04, .04], 4, WOOD)
    bird(m, 'Crow_A', 'Body', (far * .80, .2, arm + .36), -24, 1.0); bird(m, 'Crow_B', 'Body', (-far * .72, .2, arm + .38), 40, .85); bird(m, 'Crow_C', 'Head', (.05, .1, top - .95), 12, 1.1)
    def job(p, t):
        """Eight seconds: he looks at one bird, then at the other, and then he has to sneeze."""
        w = tau * t; a = ease((t - .06) * 9) * (1 - ease((t - .27) * 9)); c = ease((t - .36) * 9) * (1 - ease((t - .57) * 9)); wind = ease((t - .66) * 8) * (1 - ease((t - .79) * 28)); out = ease((t - .79) * 30) * (1 - ease((t - .84) * 9)); hop = lambda t0: max(0., sin(pi * min(1, max(0, (t - t0) / .11))))
        if p == 'Body': return turn(-5 * wind + 9 * out, 1.6 * sin(w * 2), 1.5 * sin(w))
        if p == 'Head': return turn(-15 * wind + 24 * out, 0, 30 * a - 30 * c)
        if p == 'Crow_A': return shift(0, 0, 1.2 * hop(.80)) @ turn(0, 0, 28 * sin(w * 2) + 200 * ease((t - .80) * 9))if t < .92 else turn(0, 0, 28 * sin(w * 2) + 200 * (1 - ease((t - .92) * 13)))
        if p == 'Crow_B': return shift(0, 0, 1.0 * hop(.81)) @ turn(8 * max(0, sin(w * 6)) * (t < .6), 0, 0)
        if p == 'Crow_C': return shift(0, -.3 * hop(.80), 1.6 * hop(.80)) @ turn(0, 0, 30 * sin(w * 3))
    m.clip('Kelvin_Work', 8., job); return m
