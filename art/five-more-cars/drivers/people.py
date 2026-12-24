"""Builds the five drivers on the skeleton, the poses and the measures of the ten others, so they sit in every car and on the motorcycle.

  python people.py <name>        writes art/drivers/<name>/<name>.blend: one skinned mesh, one material, clips Garage, Seated, Drive, Saddle and Ride

Numbers are millimetres, -Y is forward. The human rig and its poses come from art/drivers/kevin-the-intern. cast.py says who looks like what.
"""
import bpy, os, sys
from math import *
from mathutils import Vector as V, Matrix as M
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ART = os.path.dirname(os.path.dirname(HERE)); WORK = os.path.join(os.path.dirname(HERE), 'work'); os.makedirs(WORK, exist_ok=True)
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); I = M.Identity(3); H = 929
R = lambda axis, deg: M.Rotation(radians(deg), 3, axis)
cols = lambda *a: M(a).transposed()
pw = lambda x, e: copysign(abs(x) ** e, x)
mix = lambda a, b, t=.5: {a: 1 - t, b: t}
norm = lambda x: V(x).normalized()


class Person:
    """Collects the shapes, their paint and their bones."""

    def __init__(s, slug, atlas):
        s.slug, s.atlas = slug, atlas; s.verts, s.faces, s.uvs, s.weights, s.tags = [], [], [], [], []; s.group, s.bn, s.offset, s.bind, s.moves = '', 'head', V((0, 0, 0)), {}, {}

    def vert(s, p, w=None): s.verts.append((V(p) + s.offset) * .001); s.weights.append(w or s.bn); s.tags.append(s.group); return len(s.verts) - 1

    def face(s, ids, c, uv=None, flip=False):
        if len(set(ids)) < 3: return
        uv = uv or [(.5, .5)] * len(ids); ids = list(ids)
        if flip: ids, uv = ids[::-1], uv[::-1]
        x, y, a, b = s.atlas[c]; s.faces.append(ids); s.uvs.extend([(x + i * a, y + j * b) for i, j in uv])

    def rings(s, rows, c, n=12, k=1, ws=None, vs=None, cap=True, flip=False, extra=None):
        rr = []
        for i, (p, a, b) in enumerate(rows):
            row = []
            for j in range(n):
                t = tau * (j / n - .5); v = V(p) + a * pw(sin(t), k) - b * pw(cos(t), k)
                if extra: v = extra(v, t, i)
                row.append(s.vert(v, ws[i] if ws else None))
                if a.length < .01: break
            rr.append(row)
        for i in range(len(rr) - 1):
            for j in range(n):
                d = {}
                for l, h in [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]: d[rr[l][h % len(rr[l])]] = (h / n, vs[l] if vs else l / (len(rr) - 1))
                s.face(list(d), c[i] if isinstance(c, list) else c, list(d.values()), flip)
        if cap:
            for i in (0, -1):
                if len(rr[i]) > 1: s.face(rr[i], c[i] if isinstance(c, list) else c, flip=(i == 0) ^ flip)

    def body(s, rows, c, n=12, **k): s.rings([((x, y, z), X * a, Y * b) for z, a, b, y, x in [tuple(r) + (0,) * (5 - len(r)) for r in rows]], c, n, **k)

    def ball(s, p, r, c, n=10, l=6, Q=I, k=1):
        a, b, h = [r] * 3 if isinstance(r, (int, float)) else r; s.rings([(V(p) + Q @ Z * h * pw(sin(t), k), Q @ X * a * cos(t) ** k, Q @ Y * b * cos(t) ** k) for t in [pi * (i / l - .5) for i in range(l + 1)]], c, n, k=k)

    def tube(s, ps, rs, c, n=8, ref=X, ws=None, k=1, cap=True):
        ps = list(map(V, ps)); rows = []; rs = rs if type(rs) in (list, tuple) else [rs] * len(ps); L = len(ps)
        for i, (p, r) in enumerate(zip(ps, rs)): r = r if type(r) in (list, tuple) else (r, r); d = norm(ps[min(i + 1, L - 1)] - ps[max(0, i - 1)]); b = norm(d.cross(ref)); ref = b.cross(d); rows.append((p, ref * r[0], b * r[1]))
        s.rings(rows, c, n, k, ws, cap=cap)

    def loop(s, ps, r, c, n=6, axis=Y):
        ps = list(map(V, ps)); rows = []; ra, rb = r if isinstance(r, tuple) else (r, r)
        for i, p in enumerate(ps): d = norm(ps[(i + 1) % len(ps)] - ps[i - 1]); b = norm(d.cross(axis)); rows.append((p, b.cross(d) * ra, b * rb))
        s.rings(rows + [rows[0]], c, n, cap=False)

    def disc(s, p, a, b, depth, c, n=18, pic=False):
        u = norm(a.cross(b)); ix = s.vert(V(p) + u * depth)
        for i in range(n): d = [(cos(q), sin(q)) for q in (tau * i / n, tau * (i + 1) / n)]; s.face([ix] + [s.vert(V(p) + a * x + b * y) for x, y in d], c, [(.5, .5)] + [(.5 + .5 * x, .5 + .5 * y) for x, y in d])

    def pivot(s, key, p, axis, parent='head', move=None):
        """A joint of its own. move(t, drive) gives (turn, shift, size), or None for no movement."""
        s.bn = key; s.bind[key] = (V(p) + s.offset, V(p) + s.offset + axis, parent); s.moves[key] = move

    # ------------------------------------------------------------ everybody's body
    def human(s, c):
        """c names the paints: skin, blush, suit, cuff, pants, sock, stripe, shoe, sole, lace, belt, buckle, glove, gblush."""
        g = lambda k: c.get(k, k); hip, waist, chest, neck, head = [Z * q for q in (436, 511, 599, 726, 750)]; s.offset = Z * 0
        s.bind.update({'root': (Z * 0, Z * 165, None), 'pelvis': (hip, waist, 'root'), 'spine': (waist, chest, 'pelvis'), 'chest': (chest, neck, 'spine'), 'neck': (neck, head, 'chest'), 'head': (head, Z * H, 'neck')}); s.group, s.bn = 'Racing suit', 'pelvis'
        s.body([(367, 74, 62), (383, 131, 90), (408, 155, 110), (438, 166, 121), (465, 164, 120), (506, 148, 110)], g('pants'), 16, k=.88); ws = ['pelvis', mix('pelvis', 'spine'), 'spine', mix('spine', 'chest', .22), mix('spine', 'chest', .78), *['chest'] * 4]
        s.body([(452, 164, 119), (484, 178, 146, -5), (520, 185, 161, -10), (563, 189, 166, -11), (606, 185, 156, -14), (652, 173, 141, -12), (682, 161, 115, -5), (708, 118, 86), (733, 68, 59)], g('suit'), 26, ws=ws)
        s.body([(439, 167, 127, -4), (451, 175, 142, -6), (483, 184, 155, -7), (490, 180, 154, -7)], [g('belt')] * 3, 20, ws=['pelvis', 'pelvis', mix('pelvis', 'spine'), mix('pelvis', 'spine')]); s.ball((0, -161, 467), (35, 13, 23), g('buckle'), 10, 5, k=.42); s.bn = 'chest'
        s.body([(679, 74, 70), (720, 64, 57), (755, 64, 57), (825, 71, 67)], g('skin'), 14, ws=['chest', mix('chest', 'neck'), mix('head', 'neck', .63), 'head'])
        for d, side in ((-1, '.R'), (1, '.L')):
            th, ca, ft, cl, ua, fa, ha = [a + side for a in ('thigh', 'calf', 'foot', 'clavicle', 'upperarm', 'forearm', 'hand')]; P, K, A, S, E, W = V((d * 87, 0, 436)), V((d * 100, -10, 265)), V((d * 112, 0, 92)), V((d * 174, 0, 673)), V((d * 258, 0, 525)), V((d * 265, -152, 495))
            s.bind.update({th: (P, K, 'pelvis'), ca: (K, A, th), ft: (A, A - Y * 135, ca), cl: (Z * 675, S, 'chest'), ua: (S, E, cl), fa: (E, W, ua), ha: (W, W - Y * 84, fa)}); s.group, s.bn = 'Legs', th
            s.body([(236, 56, 55, -9, 102 * d), (262, 62, 61, -10, 100 * d), (285, 67, 64, -10, 98 * d), (325, 76, 75, -6, 94 * d), (366, 79, 81, 0, 90 * d), (399, 81, 82, 0, 88 * d), (436, 70, 71, 0, 87 * d), (458, 55, 50, 0, 85 * d)], g('pants'), 18, ws=[ca, mix(ca, th), th, th, th, th, mix(th, 'pelvis', .42), 'pelvis']); s.bn = ca
            s.body([(150, 49, 47, 0, d * 110), (153, 60, 58, 0, d * 110), (163, 61, 59, 0, d * 109), (186, 59, 57, 0, d * 107), (215, 58, 55, 0, d * 105), (245, 57, 53, -8, 102 * d), (270, 53, 50, -10, d * 100)], [g('pants'), g('cuff')] + [g('pants')] * 4, 18); a, b = g('sock'), g('stripe')
            s.body([(62, 40, 40, 2, d * 112), (96, 42, 41, 1, d * 112), (109, 43, 42, 0, d * 112), (120, 43, 42, 0, d * 112), (133, 43, 42, 0, d * 111), (144, 43, 42, 0, d * 111), (166, 42, 41, 0, d * 110)], [a, b, a, b, a, a], 14, ws=[ft, mix(ft, ca)] + [ca] * 5); s.group, s.bn = 'Shoes', ft; s.offset = X * (d * 112)
            s.body([(0, 60, 111, -48), (6, 69, 121, -48), (20, 71, 123, -48), (27, 70, 122, -48), (33, 65, 117, -48), (55, 64, 114, -46), (72, 59, 101, -38), (86, 53, 76, -18), (97, 50, 55, 0), (103, 46, 48, 3)], [g('sole')] * 2 + [g('lace'), g('sole')] + [g('shoe')] * 5, 20, k=.74, ws=[ft] * 8 + [mix(ft, ca, .3)] * 2)
            for k_, y in enumerate((-86, -68, -50)): s.tube([(-23, y, 86 + k_ * 5), (0, y - 3, 92 + k_ * 5), (23, y, 86 + k_ * 5)], [4.5, 5, 4.5], g('lace'), 6, Y)
            s.offset = Z * 0; s.group, s.bn = 'Sleeves', ua
            s.tube([S.lerp(E, t) for t in (-.26, -.16, 0, .18, .32, .45, .66, .83, .9, 1.01, 1.12)], [34, 54, 66, 70, 71, 70, 68, 63, 61, 58, 42], g('suit'), 18, Y, [mix(cl, ua, .5)] + [ua] * 8 + [mix(ua, fa, .2), mix(ua, fa, .62)]); s.bn = fa
            s.tube([E.lerp(W, t) for t in (-.17, 0, .19, .30, .42, .52, .55, .60, .74, .78, .80, .98)], [36, 53, 58, 56, 51, 47, 45, 48, 47, 44, 40, 38], [g('suit')] * 5 + [g('cuff')] * 4 + [g('glove')] * 2, 18, X, [mix(ua, fa, .25), mix(ua, fa)] + [fa] * 10); s.group, s.bn = 'Hands', ha; s.offset = W - 57 * Y; q, e = g('glove'), g('gblush')
            s.ball((24 * d, 21, 0), (30, 39, 53), q, 14, 8, k=.88); s.ball((12 * d, 41, 0), (32, 29, 39), q, 10, 6)
            for j in range(4):
                z = 34 - j * 23; path = [(d * 34, 4, z), (d * 31, -14, z), (d * 19, -28, z), (0, -33, z), (-17 * d, -27, z), (-27 * d, -14, z), (-27 * d, -7, z)]; iw = None
                if not j:
                    ix = ['index' + str(i) + side for i in range(6)]
                    for i, b_ in enumerate(ix): s.bind[b_] = (s.offset + V(path[i]), s.offset + V(path[i + 1]), ix[i - 1] if i else ha)
                    iw = [mix(ha, ix[0], .7)] + [mix(a_, b_) for a_, b_ in zip(ix, ix[1:])] + [ix[-1]]
                s.tube(path, [14, 14, 13, 13, 12, 11, 6], [q, q, q, q, e, e], 7, Z, iw)
            tn, tt = 'thumb_01' + side, 'thumb_02' + side; s.bind[tn] = (s.offset + V((d * 11, 34, 13)), s.offset + V((-d * 21, 25, 31)), ha); s.bind[tt] = (s.bind[tn][1], s.offset + V((-d * 32, 0, 11)), tn)
            s.tube([(d * 17, 34, 11), (d * 4, 34, 21), (-d * 8, 29, 29), (-d * 21, 25, 31), (-d * 27, 17, 25), (-d * 31, 8, 16), (-d * 32, 3, 10), (-d * 32, 2, 7)], [19, 20, 19, 18, 17, 17, 14, 7], [q] * 5 + [e] * 2, 9, Z, [ha, mix(ha, tn, .7), tn, mix(tn, tt), tt, tt, tt, tt]); s.offset = Z * 0
        s.group = 'Yoke'
        for d, side in ((-1, '.R'), (1, '.L')):
            ua, cl, fa, ha = [k + side for k in ('upperarm', 'clavicle', 'forearm', 'hand')]; s.group = 'Yoke'; s.tube([(0, 0, 681), (d * 65, -2, 681), (d * 115, -4, 678), (d * 145, 0, 675), (d * 174, 0, 673)], [34, 44, 48, 46, 38], g('suit'), 9, Z, [mix('neck', cl, .47), cl, cl, cl, mix(cl, ua)])
            W, E, S = s.bind[ha][0], s.bind[fa][0], s.bind[ua][0]; s.group = 'Wrist'; s.tube([W.lerp(E, .40), W.lerp(E, .28), W.lerp(E, .15), W.lerp(E, .03), W - Y * 12, W - Y * 22], [26, 32, 32, 28, 26, 20], [g('cuff')] + [g('glove')] * 4, 10, X, [fa, fa, mix(fa, ha, .23), mix(fa, ha, .63), ha, ha]); s.group = 'Elbow'; s.tube([E.lerp(S, .28), E.lerp(S, .14), E, E.lerp(W, .13), E.lerp(W, .30)], [28, 34, 35, 33, 26], g('suit'), 10, X, [ua, ua, mix(ua, fa), fa, fa])
        s.group = 'Lining'; s.bn = 'pelvis'; s.ball((0, -2, 405), (102, 29, 29), g('pants'), 12, 5); s.bn = 'chest'; s.tube([(0, -20, 665), (0, -18, 675), (0, -14, 699), (0, -10, 713), (0, -8, 728)], [35, 44, 46, 44, 40], g('skin'), 12, X, ['chest', 'chest', mix('chest', 'neck'), mix('neck', 'clavicle.R', .55), 'neck'])

    def skull(s, profile, nose=(38, 39, 33), ncol='skin', nshine='blush', ears=True):
        s.offset = H * Z - 4 * Y; s.bn, s.group = 'head', 'Portrait'

        def cheeks(v, t, i):
            if abs(t) < 1.53: x, z = abs(v.x), v.z; v.y += -18 * exp(-((x - 129) / 39) ** 2 - ((z + 48) / 32) ** 2) + 4 * exp(-((x - 91) / 12) ** 2 - ((z + 78) / 18) ** 2)
            return v
        s.body(profile, 'face', 44, vs=[(r[0] + 177) / 362 for r in profile], extra=cheeks)
        if nose: s.ball((0, -192, -31), nose, ncol, 16, 8); s.ball((-5, -192 - nose[1] * .95, -31 + nose[2] * .2), (11, 4, 5), nshine, 8, 4)
        if ears:
            for d in (-1, 1): s.ball((d * 192, -8, -37), (31, 28, 52), 'skin', 14, 8); s.ball((d * 201, -30, -36), (14, 10, 30), 'blush', 9, 5)

    def eye(s, side, C, turn, size=1, lash='brow', lid=None, close=0, look=(-7, 3), iris='iris'):
        """One eye with a moving iris. lid is the paint of a heavy lid, close how far it hangs down, 0 to 1."""
        d = {'.R': -1, '.L': 1}.get(side, 0); C = V(C); Q = R('Z', turn); k = size; at = lambda x, y, z: C + Q @ V((x * .91 * (d or 1), y, z * .93)) * k; s.pivot('eye' + side, C, Z * 46, move=lambda t, dr: (M.Diagonal(V((1, 1, 1 - .47 * exp(-((t - 4.1) / .17) ** 2)))), Z * 0))
        s.ball(at(-3, -8, 0), (49 * k, 39 * k, 52 * k), lash, 16, 8, Q); s.ball(at(-4, -17, -1), (45.5 * k, 41 * k, 48.5 * k), 'white', 20, 12, Q)
        if lid: a = close; s.ball(at(-4, -15, 27 - 28 * a), (49 * k, 46 * k, (30 + 12 * a) * k), lid, 18, 8, Q)
        s.pivot('iris' + side, C, Z * 26, 'eye' + side, move=lambda t, dr: (R('Z', -9 * sin(t + .5) if dr else 5), Z * 0)); prev = []
        for rr in (0, .43, .75, 1):
            row = []
            for j in range(18):
                a = j * tau / 18; u, v = rr * cos(a), rr * sin(a); x, z = u * 25 + look[0] * d, v * 26 + look[1]; row.append((s.vert(C + Q @ V((x - 3.64 * d, -60 + 41 * (1 - sqrt(max(.01, 1 - (x / 45.5) ** 2 - (z / 48.5) ** 2))), z - .93)) * k), (.5 + .5 * u, .5 + .5 * v)))
                if rr == 0: break
            if prev:
                for j in range(18): ix = dict([prev[(j - 1) % len(prev)], row[j - 1], row[j], prev[j % len(prev)]]); s.face(list(ix), iris, list(ix.values()))
            prev = row
        s.bn = 'head'; return at

    def brow(s, side, at, pts, rs, c):
        d = -1 if side == '.R' else 1; s.pivot('brow' + side, at(0, 0, 80), Z * 29, move=lambda t, dr: (R('Y', 3 * sin(2 * t + d)), Z * (5 * sin(2 * t + d) - 7 * exp(-((t - 4.1) / .17) ** 2)))); s.tube([at(*p) for p in pts], rs, c, 10, Y); s.bn = 'head'

    # ------------------------------------------------------------ skeleton, skin and clips
    def finish(s, title, tint, stand):
        """tint: the two pictures. stand: the garage pose, (head turn, right elbow, right wrist, right hand, left the same)."""
        bind = s.bind; hip, waist, chest, neck, head = [bind[k][0] for k in ('pelvis', 'spine', 'chest', 'neck', 'head')]; name = title.replace(' ', '_')
        for b in ('pelvis', 'spine', 'chest', 'thigh.R', 'thigh.L', 'calf.R', 'calf.L', 'foot.R', 'foot.L', 'forearm.R', 'forearm.L', 'upperarm.R', 'upperarm.L'): a = bind[b][0]; bind['fit_' + b] = (a, a + Z * 41, b)
        for b in ('pelvis', 'spine', 'chest'): a = bind[b][0]; bind['fit_front_' + b] = (a, a - Y * 41, b)
        sc = bpy.context.scene; me = bpy.data.meshes.new(title); me.from_pydata(s.verts, [], s.faces); me.update(); o = bpy.data.objects.new(title, me); sc.collection.objects.link(o); uv = me.uv_layers.new(name='Paint'); uv.data.foreach_set('uv', [v for p in s.uvs for v in p]); me.polygons.foreach_set('use_smooth', [True] * len(s.faces))
        mat = bpy.data.materials.new(title); mat.use_nodes = True; tree = mat.node_tree; bs = tree.nodes['Principled BSDF']; me.materials.append(mat)
        for i, f in enumerate(tint):
            n = tree.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f); n.image.pack(); n.image.name = os.path.basename(f)[:-4]; n.image.filepath_raw = '//' + n.image.name + '.png'; n.location = (-700, 270 - 380 * i)
            if not i: tree.links.new(n.outputs[0], bs.inputs[0])
            else:
                n.image.colorspace_settings.name = 'Non-Color'; sp = tree.nodes.new('ShaderNodeSeparateColor'); tree.links.new(n.outputs[0], sp.inputs[0]); [tree.links.new(sp.outputs[j + 1], bs.inputs[q]) for j, q in enumerate(('Roughness', 'Metallic'))]
        arm = bpy.data.armatures.new(title + ' rig'); rig = bpy.data.objects.new(name + '_Rig', arm); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
        for key, (a, b, parent) in bind.items():
            eb = arm.edit_bones.new(key); eb.head = a * .001; eb.tail = b * .001
            if parent: eb.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT'); o.parent = rig; mod = o.modifiers.new('Skin', 'ARMATURE'); mod.object = rig; groups = {k: o.vertex_groups.new(name=k) for k in bind}
        for j, w in enumerate(s.weights):
            for key, val in (w if type(w) == dict else {w: 1}).items():
                if s.tags[j] != 'Lining' and 'fit_' + key in bind: key = 'fit_' + key
                if key in ('fit_spine', 'fit_chest', 'fit_pelvis') and s.tags[j] == 'Racing suit':
                    x, y, z = s.verts[j] * 1000; frac = max(0, min(1, -y / 151)) * max(0, 1 - (abs(x) / 102) ** 3)
                    if frac > 0: groups['fit_front_' + key[4:]].add([j], val * frac, 'REPLACE')
                    val *= 1 - frac
                if val > 0: groups[key].add([j], val, 'REPLACE')
        arm.display_type = 'STICK'
        mat3 = lambda rot, tr: M.Translation(tr * .001) @ rot.to_4x4()
        def frame(d, v): a = norm(d); b = norm(a.cross(v)); return cols(a, b.cross(a), b)
        move = lambda m_, p: (m_ @ (p * .001)) * 1000
        direction = lambda a, b, u, v: frame(b, v) @ frame(a, u).transposed()

        def make(drive, t=0):
            out = {}
            def pose(k, pos, q=I, scale=None):
                a = bind[k][0]; out[k] = mat3(q, pos) @ mat3(I, -a)
                if 'fit_' + k in bind: out['fit_' + k] = mat3(q @ (M.Diagonal(V(scale)) if scale else I), pos) @ mat3(I, -a)
            def aim(k, st, en, ref=Y, ref2=Y, scale=None): pose(k, st, direction(bind[k][1] - bind[k][0], en - st, ref, ref2), scale)
            pose('root', Z * 0); bike = drive == 2; bob = sin(3 * t) + .26 * sin(6 * t + .42); bend = R('Y', 3 * sin(t)) @ R('X', 16 + 2 * bob); P = V((0, 142, 969)); torso = lambda p: P + bend @ (p - hip)
            if bike:
                for k in ('pelvis', 'spine', 'chest', 'neck'): pose(k, torso(bind[k][0]), bend)
                C = torso(Z * 931) + Z * 10 * bob; rot = R('Z', 7 * sin(t + .4)) @ R('Y', 5 * sin(t - .4)) @ R('X', 3 + 2 * sin(3 * t - .52)); pose('head', C + rot @ (head - Z * H), rot)
            elif drive:
                bounce = bob; P0 = V((-299, 70, 857)); P1 = V((-299, 88, 963)); P2 = V((-299, 114, 1100)); P3 = V((-299 + 5 * sin(t), 82, 1286 + 4 * bounce)); C = V((-299 + 6 * sin(t), -5 + 2 * cos(t * 3), 1521 + 7 * bounce)); nod = stand.get('nod', 0)
                rot = R('Z', 9 * sin(t) + 3 * sin(2 * t)) @ R('Y', -3 * sin(t + .4)) @ R('X', -3 + 1.5 * sin(t * 3 - .4) + nod * (1 - cos(t)) / 2); pose('pelvis', P0, I, (.33, .17, .89)); pose('spine', P1, I, (.35, .18, 1.49)); pose('chest', P2, R('Y', sin(t)) @ R('X', -9), (.49, .20, 1.46)); pose('neck', P3); rot = rot * .91; pose('head', C + rot @ (head - Z * H), rot)
            else:
                pose('pelvis', hip); pose('spine', waist, R('Z', -2)); pose('chest', chest, R('Z', -6) @ R('Y', -5)); pose('neck', move(out['chest'], neck), R('Y', -4)); C = V((8, -30, 941)); a = stand.get('head', (-5, 3, -9)); rot = R('Z', a[0]) @ R('X', a[1]) @ R('Y', a[2]); pose('head', C + rot @ (head - Z * H), rot)
            for k, fn in s.moves.items():
                parent = bind[k][2]; a = bind[k][0]; q, d_ = (fn(t if drive else 0, drive) if fn else (I, Z * 0)); out[k] = out[parent] @ mat3(q, a + d_) @ mat3(I, -a)
                if parent == 'chest' and drive == 1: pose(k, V((-299, 40, 1100)), I * .2)        # tucked in behind the belts
            for b, stretch in (('pelvis', 13), ('spine', 19), ('chest', 64)): out['fit_front_' + b] = mat3(I, -Y * stretch * (1 if drive == 1 else 0)) @ out['fit_' + b]
            for d, side in ((-1, '.R'), (1, '.L')):
                th, ca, ft, cl, ua, fa, ha = [a + side for a in ('thigh', 'calf', 'foot', 'clavicle', 'upperarm', 'forearm', 'hand')]; J, K, L, T, U, F, G = [bind[k][0] for k in (th, ca, ft, cl, ua, fa, ha)]
                if bike:
                    j, k, l = V((d * 115, 133, 971)), V((d * 242, -102, 889)), V((d * 260, 8, 697)); aim(th, j, k, Y, Z, (.94, .9, 1.61)); aim(ca, k, l, X, X, (1, 1, 1.22)); pose(ft, l, R('Z', d * 8)); u = torso(U); f = V((d * 297, -1, 1097 + 9 * bob + d * 7 * sin(t))); aim(cl, torso(T), u); hand = R('X', -9) @ R('Y', -90 * d); g = V((290 * d, -232, 1160)) + hand @ Y * 57; aim(ua, u, f, Y, Y, (1, 1, 1.08)); aim(fa, f, g, X, X, (1, 1, 1.14))
                elif drive:
                    j = P0 + X * d * 108 - Y * 25 - Z * 30; k = V((-299 + d * 105, -285, 851)); l = V((-299 + d * 91, -249, 623)); aim(th, j, k, Y, Z, (.414, .44, 1.85)); aim(ca, k, l, Y, Y, (.82, .78, 1.31)); pose(ft, l, R('X', -70), (.75, .71, .66)); a = V((-299, 38, 1290)); u = V((-299 + d * 146, 24, 1269 + 4 * bounce))
                    angle = .16 * sin(t) + .047 * sin(2 * t + .5); up = V((0, -.539, .842)); axis = X.cross(up); turn = M.Rotation(angle + d * .46, 3, axis); grip = V((-299, -92, 1133)) + turn @ X * d * 191; hand = turn @ cols(X, -axis, up) @ R('X', 13); g = grip + hand @ Y * 65; f = V((-299 + d * 207, 17, 1100 + d * 13 * sin(t))); aim(cl, a, u); aim(ua, u, f, Y, Y, (.61, .45, .99)); aim(fa, f, g, X, X, (.61, .64, .8))
                else:
                    j = J; k = K - X * d * 2 - Y * 8; l = L + X * d * 17 + Y * (d * 13); aim(th, j, k); aim(ca, k, l); pose(ft, l, R('Z', d * stand.get('toes', 12))); a = move(out['chest'], T); u = move(out['chest'], U); e, w, h = stand['L' if d > 0 else 'R']; f = u + V(e); g = f + V(w); hand = R('Z', h[0]) @ R('Y', h[1]) @ R('X', h[2]); aim(cl, a, u); aim(ua, u, f); aim(fa, f, g, X, X)
                pose(ha, g, hand)
                for k in ('thumb_01', 'thumb_02', *['index%d' % i for i in range(6)]): out[k + side] = out[ha]
            return out

        def apply(drive, t):
            out = make(drive, t)
            for b in rig.pose.bones:
                rest = b.bone.matrix_local; here = out[b.name] @ rest; b.matrix_basis = rest.inverted() @ b.parent.bone.matrix_local @ (out[b.parent.name] @ b.parent.bone.matrix_local).inverted() @ here if b.parent else rest.inverted() @ here

        def action(k, drive, length):
            a = bpy.data.actions.new(name + '_' + k); a.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = a; prev = {}
            for f in range(length + 1):
                apply(drive, tau * f / 48 if length > 2 else 0)
                for b in rig.pose.bones:
                    if f and b.rotation_quaternion.dot(prev[b.name]) < 0: b.rotation_quaternion.negate()
                    prev[b.name] = b.rotation_quaternion.copy()
                    for p in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(p, frame=f + 1, group=b.name)
            return a
        A = {k: action(k, *q) for k, q in dict(Garage=(False, 1), Seated=(True, 1), Drive=(True, 48), Saddle=(2, 1), Ride=(2, 48)).items()}; rig.animation_data.action = A['Garage']; sc.frame_set(1); return rig, o, A


def build(slug):
    import cast
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.render.fps = 24; sc.frame_end = 48; atlas, pics = cast.paint(slug, WORK); s = Person(slug, atlas); title, stand = getattr(cast, slug.replace('-', '_'))(s); rig, o, A = s.finish(title, pics, stand); sc.name = title
    print('RESULT', slug, 'triangles', sum(len(f) - 2 for f in s.faces), 'bones', len(rig.data.bones), 'materials', len(o.data.materials)); return rig, o, A


if __name__ == '__main__':
    sys.path.insert(1, os.path.join(ART, 'lawnmower', 'source'))
    from export import no_paths
    for slug in sys.argv[1:]: build(slug); d = os.path.join(ART, 'drivers', slug); os.makedirs(d, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; no_paths(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(d, slug + '.blend'), compress=True)
