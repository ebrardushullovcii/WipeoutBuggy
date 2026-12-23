"""Tower breaker in the desert: the towers have stood in the sun all day, so he wears oven mitts and an apron. His breakfast is frying on his hair.
Takes ../../surfers/animated/tower-breaker.blend with its skeleton, clips and four distances, takes his bare fists away and adds the gear. blender -b -P breaker.py"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coast
from kit import *
from mathutils.bvhtree import BVHTree
SURF = os.path.join(coast.ART, 'surfers'); T0 = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.join(SURF, 'animated', 'tower-breaker.blend')); S = bpy.context.scene; arm = bpy.data.objects['tower-breaker']
OLD = [bpy.data.objects['tower-breaker_LOD%d' % i] for i in range(4)]; LIMIT = [tri_count(o) for o in OLD]; B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in arm.data.bones}
UV = {k: v[:4] for k, v in json.load(open(os.path.join(SURF, 'source/maps/tower-breaker-uv.json'))).items()}; NEW = json.load(open(os.path.join(MAPS, 'tower-breaker-desert-uv.json')))
def place(rect, u, v):      # from a piece of art to the whole picture. Some pieces lie on their side
    x, y, w, h, side = rect; u, v = min(1, max(0, u)), min(1, max(0, v)); a, b = ((1 - v) * w, (1 - u) * h) if side else (u * w, (1 - v) * h); return ((x + a) / 2048, 1 - (y + b) / 2048)
PART = {'Sunlit locks': 'hair', 'Aloha': 'shorts', 'Breaker club': 'shirt'}
SWAP = {'Breaker club': 'jersey', 'Aloha': 'short', 'Racing stripes': 'band'}
class Gear(Mesh):
    """The coast kit's shapes with plain names for paint, laid out on the one picture."""
    def build(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update(); uv = me.uv_layers.new(name='UV').data; i = 0
        for f, mi, a in zip(s.f, s.mi, s.art):
            for c in a: uv[i].uv = place(NEW[s.mats[mi]], *c) if s.mats[mi] in NEW else c; i += 1
        me.polygons.foreach_set('use_smooth', [True] * len(s.f)); ob = bpy.data.objects.new(name, me); S.collection.objects.link(ob)
        for i, w in enumerate(s.w):
            w = dict(sorted(w.items(), key=lambda q: -q[1])[:4]); t = sum(w.values())
            for b, a in w.items(): (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i], a / t, 'REPLACE')
        assert not me.validate(verbose=True), name; return ob


def body(o, drop):
    """The coast mesh without the faces drop() names, on the desert picture."""
    m = o.data; names = [g.name for g in o.vertex_groups]; W_ = [{names[g.group]: g.weight for g in v.groups if g.weight > 0} for v in m.vertices]; g = Gear(); ids = {}; L = m.uv_layers.active.data
    for p in m.polygons:
        n = m.materials[p.material_index].name
        if drop(p, n, [W_[v] for v in p.vertices], m): continue
        for v in p.vertices:
            if v not in ids: ids[v] = g.vert(m.vertices[v].co, W_[v])
        r = NEW[SWAP[n]] if n in SWAP else None; q = [L[l].uv for l in p.loop_indices]
        if n in SWAP: a = [place(r, u, v) for u, v in q]
        else: x, y, w, h = UV[n]; a = [(x + w * u, y + h * v) for u, v in q]
        g.part = PART.get(n) or ('head' if all('head' in W_[v] for v in p.vertices) else 'arms' if any(b.startswith(('upper', 'fore', 'hand')) for v in p.vertices for b in W_[v]) else 'legs' if any(b.startswith(('thigh', 'calf', 'foot')) for v in p.vertices for b in W_[v]) else 'trunk'); g.face([ids[v] for v in p.vertices], 'own', a, a)
    return g, W_
def fist(p, n, w, m): return n in ('Salt tan', 'Sunburn') and all(sum(a for b, a in q.items() if b.startswith('hand')) > .5 for q in w)


# ---------------------------------------------------------------- where cloth lies on him
SOLID = OLD[0].data; names0 = [g.name for g in OLD[0].vertex_groups]; mats0 = [m.name for m in SOLID.materials]
def tree(keep): P = [p for p in SOLID.polygons if keep(p)]; return BVHTree.FromPolygons([v.co for v in SOLID.vertices], [tuple(p.vertices) for p in P]), P
CLOTH, CP = tree(lambda p: mats0[p.material_index] in ('Breaker club', 'Aloha')); HAIR, _ = tree(lambda p: mats0[p.material_index] in ('Sunlit locks', 'Roots')); TRUNK, _ = tree(lambda p: mats0[p.material_index] not in ('Salt tan', 'High tide') and all(names0[max(SOLID.vertices[v].groups, key=lambda g: g.weight).group] in ('pelvis', 'spine', 'chest') for v in p.vertices))
def carried(p):
    """Bones of the shirt or shorts right under a point, so the gear moves with them."""
    co, no, i, d = CLOTH.find_nearest(p); q = CP[i]; out = {}; t = 0
    for v in q.vertices:
        k = 1 / ((SOLID.vertices[v].co - co).length + .004); t += k
        for g in SOLID.vertices[v].groups: out[names0[g.group]] = out.get(names0[g.group], 0) + k * g.weight
    return {b: a / t for b, a in out.items() if a / t > .02}
def around(th, z, out, far=1.6):
    """Point on his clothes at an angle (0 is the front, positive to his left) and a height, from outside."""
    c = V((0, -.075 * ease((z - 1.2) / .6), z)); d = V((sin(th), -cos(th), 0)); h = TRUNK.ray_cast(c + d * far, -d)[0]; return (h if h else c + d * .45) + d * out


def sway(p):
    """Below the belt the apron follows both legs, more the lower it is, so knees never come through and it never splits."""
    k = ease((1.02 - p.z) / .26) * .92; s = .5 + .5 * math.copysign(ease(abs(p.x) / .34), p.x); return {b: a for b, a in (('pelvis', 1 - k), ('thigh.L', k * s), ('thigh.R', k * (1 - s))) if a > .02}


def apron(g, lod):
    g.part = 'apron'; full = lod == 0; nu = 14 if full else (3 if lod == 2 else 2)
    bib = [(1.86, .36), (1.74, .42), (1.62, .47), (1.48, .53), (1.34, .58), (1.21, .62), (1.10, .66)] if full else [(1.84, .38), (1.48, .53), (1.08, .66)] if lod == 2 else [(1.84, .40), (1.08, .66)]
    skirt = [(1.11, .66), (1.06, .84), (1.0, .90), (.92, .96), (.83, 1.0), (.74, 1.02)] if full else [(1.08, .84), (.74, 1.0)]
    def sheet(rows, mat, off, below=None):
        R = []
        for i, (z, w) in enumerate(rows):
            q = []
            for j in range(nu + 1):
                th = w * (2 * j / nu - 1)
                if below is None: p = around(th, z, off)
                else: k = ease((1.10 - z) / .10); f = max(0, 1.0 - z) / .30; p = V((sin(th) * (.485 + .035 * f), -.012 - cos(th) * (.432 + .055 * f), z)); p = around(th, z, off).lerp(p, k)      # hangs from the belt instead of clinging to his legs
                q.append(p)
            R.append(q)
        for _ in range(2 if full else 0):     # iron it a little
            R = [[p if j in (0, nu) else p + V((0, min(0, ((q[j - 1] + q[j + 1]) / 2 - p).y), 0)) * .6 for j, p in enumerate(q)] for q in R]
        n = len(rows); ids = [[g.vert(p, sway(p) if below else carried(p)) for p in q] for q in R]; z0, z1 = rows[-1][0], rows[0][0]; wmax = max(w for _, w in rows)
        for i in range(n - 1):
            for j in range(nu):
                f = (ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1]); a = [(.5 + rows[e][1] / wmax * (k / nu - .5), (rows[e][0] - z0) / (z1 - z0)) for e, k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; g.face(f, mat, a, a)
        return R
    A = sheet(bib, 'bib', .030); K = sheet(skirt, 'skirt', .036, True)
    if not full: return
    edge = [q[0] for q in A[:-1]] + [q[0] for q in K[1:]] + K[-1][1:-1] + [q[-1] for q in K[:0:-1]] + [q[-1] for q in A[-2::-1]]; L = curve(edge, 3); n = len(L); ring = []      # wavy frill along the whole edge, a finger thick so it has two sides
    for i, p in enumerate(L):
        p = V(p); t = (V(L[min(i + 1, n - 1)]) - V(L[max(i - 1, 0)])).normalized(); no = V((p.x, p.y, 0)).normalized(); o = t.cross(no).normalized(); o = o if o.dot(p - V((0, p.y, 1.25))) > 0 else -o; s = (-1) ** i; w = sway(p) if p.z < 1.08 else carried(p); ring.append([g.vert(p - o * .012 + no * .006, w), g.vert(p + o * .062 + no * (.012 + .016 * s), w), g.vert(p + o * .058 + no * (.012 + .016 * s) - no * .014, w), g.vert(p - o * .012 - no * .012, w)])
    c = V((0, 0, 1.25))
    for a, b in zip(ring, ring[1:]):
        for k in range(4):
            f = [a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]]; mid = sum((g.v[v] for v in a + b), V()) / 8; no = (g.v[f[2]] - g.v[f[0]]).cross(g.v[f[3]] - g.v[f[1]]); f = f if no.dot(sum((g.v[v] for v in f), V()) / 4 - mid) > 0 else f[::-1]; g.face(f, 'frill', [(0, 0)] * 4, [(.5, .5)] * 4)
    g.part = 'ties'
    for s in (1, -1):
        P = [around(s * t, z, .022) for t, z in ((.34, 1.84), (.40, 1.93), (.55, 2.0))]; g.tube(P + [V((s * .33, -.10, 2.075))], [(.03, .012)] * 4, 'tie', 6, axis=X, w=[carried(p) for p in P] + [{'chest': .5, 'neck': .5}], cap=0)
    ts = [.66 + (tau - 1.32) * i / 14 for i in range(15)]; P = [around(t, 1.10 + .10 * (1 - abs(i - 7) / 7), .016) for i, t in enumerate(ts)]; g.tube(P, [(.036, .014)] * 15, 'tie', 6, axis=Z, w=[carried(p) for p in P], cap=0)
    c = around(pi, 1.20, .032); w = carried(c); g.ball(c, (.06, .036, .055), 'tie', 10, 6, w=[w] * 7)      # a big bow at the back, for whoever drives behind him
    for s in (1, -1): g.tube([c, c + V((s * .12, .018, .06)), c + V((s * .25, .008, .085)), c + V((s * .31, -.015, .03)), c + V((s * .24, .0, -.03)), c + V((s * .10, .01, -.02)), c], [(.022, .02), (.05, .02), (.062, .022), (.062, .022), (.055, .02), (.035, .02), (.02, .02)], 'tie', 7, axis=Y, sub=2, w=[w] * 7, cap=0); Q = [around(pi - s * t, z, .022) for t, z in ((.02, 1.19), (.13, 1.11), (.21, 1.045), (.27, .97), (.30, .93))]; g.tube(Q, [(.03, .012), (.05, .012), (.058, .012), (.062, .012), (.05, .01)], 'tie', 6, axis=X, w=[carried(p) for p in Q])


def mitts(g, lod):
    g.part = 'mitts'
    for s, t in ((1, '.L'), (-1, '.R')):
        h, e = B['hand' + t]; w0 = 'hand' + t; d = (V((0, -.218, -.121)) + V((s * .006, 0, 0))).normalized(); side = V((s, 0, 0)); side = (side - d * d.dot(side)).normalized(); up = d.cross(side) * (1 if d.cross(side).z > 0 else -1); q = lambda a, x, y=0: h + d * a + side * x + up * y; g.bone = w0
        rows = [(.055, .235, .225), (.12, .285, .270), (.20, .322, .298), (.30, .338, .305), (.40, .330, .292), (.49, .290, .252), (.555, .220, .190), (.592, .125, .105), (.602, 0, 0)]
        if lod: rows = [rows[i] for i in ((0, 3, 5, 7) if lod == 2 else (0, 4, 7))]
        g.loft([(q(a, 0), side * x, -up * y) for a, x, y in rows], 'mitt', (24, 0, 6, 4)[lod], k=.86, cap=0 if not lod else 2, vs=[1 - (a - .055) / .547 for a, x, y in rows])
        th = [(.09, -.20, .02, .09), (.16, -.31, .05, .125), (.26, -.41, .075, .135), (.37, -.445, .08, .125), (.45, -.435, .08, .085), (.482, -.425, .08, .02)]; th = th if not lod else [th[1], th[3], th[5]] if lod == 2 else []
        if th: g.tube([q(a, x, y) for a, x, y, r in th], [r for *_, r in th], 'mitt', 14 if not lod else 4, axis=up, cap=2, art=lambda p, a, f: (.05 + .22 * a, .2 + .5 * (V(p) - h).dot(d)))
        if lod: lod == 2 and g.loft([(q(a, 0), side * r, up * r) for a, r in ((-.02, .29), (.10, .325))], 'cuff', 6, cap=1); continue
        g.loft([(q(a, 0), side * r, up * r) for a, r in ((.03, .20), (-.055, .262), (-.075, .305), (-.055, .332), (.07, .335), (.092, .315), (.085, .24))], 'cuff', 24, cap=0)
        g.tube([q(.02 + .055 * cos(a), .335 + .075 + .075 * sin(a), 0) for a in [tau * i / 12 for i in range(12)]], .017, 'cuff', 6, closed=True, axis=up)       # the loop to hang it up
        P = []      # piping along the seam, over the fingertips
        for a, x in ((.10, .283), (.20, .330), (.30, .346), (.40, .338), (.49, .300), (.555, .232), (.598, .12), (.608, 0), (.598, -.12), (.555, -.232), (.49, -.300)): P.append(q(a, x))
        g.tube(P, .017, 'piping', 6, axis=up, cap=3)


def egg(g, lod, hair):
    """A fried egg that has slid down the front of his hair a bit."""
    g.part = 'egg'; g.bone = 'head'; c0 = V((.075, -.47, 2.66)); no = V((.10, -.62, .78) if not lod else (.06, -.22, .97)).normalized(); u = (X - no * no.x).normalized(); v = no.cross(u); n = 28 if not lod else 7 if lod == 2 else 4
    def on(a, b): o = c0 + u * a + v * b; h = hair.ray_cast(o + no * .6, -no)[0]; return (h - o).dot(no) if h else -.12
    edge = lambda t: .245 * (1 + .13 * sin(3 * t + .6) + .08 * sin(5 * t + 2)); fr = (0, .34, .62, .84, .96, 1.0, .95) if not lod else (0, 1.0); high = lambda i, f: max(on(edge(t) * q * cos(t), edge(t) * q * sin(t)) for t in ([tau * (i + k) / n for k in (-.5, -.25, 0, .25, .5)] if not lod else [tau * i / n]) for q in ((f, max(f - .06, 0), min(f + .04, 1)) if not lod else (f,))); H = [[high(i, f) for i in range(n)] for f in fr]      # the highest hair nearby, so no curl comes through
    if not lod:
        low = [q[:] for q in H]; free = (.05, .05, .04, .03, .014, .006, .006)      # soft over the curls in the middle, but the edge hangs onto the hair
        for _ in range(3): H = [[min(low[r][i] + free[r], max(H[r][i] - .004, (H[r][i - 1] + H[r][(i + 1) % n] + H[max(r - 1, 0)][i] + H[min(r + 1, 6)][i]) / 4)) for i in range(n)] for r in range(7)]
    top = max(H[0]); up = (0, .032, .030, .028, .024, .008, -.05) if not lod else (0, .03); P = [[c0 + (u * cos(tau * i / n) + v * sin(tau * i / n)) * edge(tau * i / n) * f + no * (H[r][i] + up[r]) for i in range(n)] for r, f in enumerate(fr)]; ids = [[g.vert(p) for p in q] for q in P[1:]]; c = g.vert(c0 + no * (top + .034 if not lod else max(max(H[1]) - .02, top + .02)))
    fc = lambda f: g.face(f if (g.v[f[1]] - g.v[f[0]]).cross(g.v[f[2]] - g.v[f[0]]).dot(no) > 0 else f[::-1], 'white', [(0, 0)] * len(f), [(.5, .5)] * len(f))
    if lod == 3: fc(ids[0]); return
    for i in range(n):
        j = (i + 1) % n; fc([c, ids[0][i], ids[0][j]])
        for a, b in zip(ids, ids[1:]): fc([a[i], b[i], b[j], a[j]])
    y = c0 + u * .02 - v * .015 + no * (top + .028); g.loft([(y + no * h, u * r, v * r) for h, r in (((-.01, .112), (.022, .112), (.052, .094), (.074, .058), (.082, 0)) if not lod else ((.0, .11), (.07, .05)))], 'yolk', 18 if not lod else 5, cap=0 if not lod else 2)


# ---------------------------------------------------------------- put together
def own(o): m = o.data; return BVHTree.FromPolygons([v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons if m.materials[p.material_index].name in ('Sunlit locks', 'Roots') and all(m.vertices[v].co.z > 2.3 for v in p.vertices)])
def lighter(o, name, tris):
    """kit.simpler, but the lettering keeps more of its corners."""
    q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = name; S.collection.objects.link(q); q.modifiers.clear(); bpy.context.view_layer.objects.active = q; [k.select_set(k is q) for k in S.objects]; u = q.data.uv_layers.active.data; k = q.vertex_groups.new(name='calm'); inside = lambda a, r: r[0] / 2048 < a.x < (r[0] + r[2]) / 2048 and 1 - (r[1] + r[3]) / 2048 < a.y < 1 - r[1] / 2048
    text = {l.vertex_index for l in q.data.loops if inside(u[l.index].uv, NEW['bib']) or (inside(u[l.index].uv, NEW['jersey']) and q.data.vertices[l.vertex_index].co.y > .12)}; k.add([i for i in range(len(q.data.vertices)) if i not in text], 1, 'REPLACE'); k.add(list(text), .25, 'REPLACE')
    for _ in range(5):
        n = tri_count(q)
        if n <= tris: break
        d = q.modifiers.new('D', 'DECIMATE'); d.ratio = tris / n * .995; d.use_collapse_triangulate = True; d.vertex_group = 'calm'; d.vertex_group_factor = 1; bpy.ops.object.modifier_apply(modifier='D')
    q.vertex_groups.remove(q.vertex_groups['calm']); q.data.validate(); bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); print('LOD', name, tri_count(q), flush=True); return q
def finish(o, m): o.data.materials.clear(); o.data.materials.append(m); o.parent = arm; o.modifiers.new('Rig', 'ARMATURE').object = arm; return o
im = [bpy.data.images.load(os.path.join(MAPS, 'tower-breaker-desert-%s.png' % k)) for k in ('color', 'orm')]; im[1].colorspace_settings.name = 'Non-Color'; mat = atlas('tower-breaker', *im); L = []
under = lambda p, n, w, m: fist(p, n, w, m)
g, _ = body(OLD[0], under); apron(g, 0); mitts(g, 0); egg(g, 0, HAIR); coast.hidden(g); o = g.build('tower-breaker_LOD0 new'); o['part'] = json.dumps(g.tag); o.data.set_sharp_from_angle(angle=radians(58)); L.append(finish(o, mat)); print('LOD0', g.tris(), g.count, 'LIMIT', LIMIT, flush=True); assert g.tris() <= LIMIT[0]
L.append(finish(lighter(o, 'tower-breaker_LOD1 new', LIMIT[1]), mat))
for d in (2, 3):
    def inside(p, n, w, m):     # caps nobody sees: they end inside the next part
        c, up = p.center, abs(p.normal.z) > .9
        if d == 3 and len(p.vertices) == 4 and n in ('Salt tan', 'High tide', 'Neoprene') and min((c - B[b + s][0]).length for b in ('forearm', 'hand') for s in ('.L', '.R')) < .02: return True
        return fist(p, n, w, m) or (up and len(p.vertices) > 4 and n in ('Breaker club', 'Aloha', 'Racing stripes'))
    g, _ = body(OLD[d], inside); apron(g, d); assert g.tris(); mitts(g, d); egg(g, d, own(OLD[d])); coast.hidden(g); o = g.build('tower-breaker_LOD%d new' % d); L.append(finish(o, mat)); print('LOD%d' % d, g.tris(), g.count, flush=True); assert g.tris() <= LIMIT[d]
[bpy.data.objects.remove(o) for o in OLD]
for i, o in enumerate(L): o.name = o.data.name = 'tower-breaker_LOD%d' % i; o.hide_render = i > 0; o.hide_set(i > 0)
bpy.data.orphans_purge(do_recursive=True)
for i in im: i.pack(); i.filepath_raw = '//source/maps/' + i.name; [q.__setattr__('filepath', i.filepath_raw) for q in i.packed_files]
S.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'tower-breaker-desert.blend'), compress=True, relative_remap=False); print('DONE breaker', round(time.time() - T0, 1), 's')
