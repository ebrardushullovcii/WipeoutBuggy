"""The tow truck's modelling kit, with this folder's paths and three more ways to paint. Runs on the processor, so it also works in the cloud."""
import bpy, os, sys, mathutils, mathutils.geometry, mathutils.interpolate
_HERE = os.path.dirname(os.path.abspath(__file__)); _ART = os.path.dirname(os.path.dirname(_HERE))
for _p in (os.path.join(p, 'bpy', '5.3', 'python', 'lib', 'python3.13', 'site-packages') for p in list(sys.path)):
    if os.path.isdir(_p): sys.path.append(_p)                                    # openvdb hides in here when Blender runs as a Python module
_text = open(os.path.join(_ART, 'tow-truck', 'source', 'kit.py'), encoding='utf8').read(); _a = "mod.ratio = tris / n\n    bake_mods(ob)"; assert _text.count(_a) == 1
exec(compile(_text.replace(_a, _a + "; even(ob)"), 'tow-truck/source/kit.py', 'exec'))
FONT = os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf')



def even(ob, least=.006):
    """Makes the triangles of a thinned mesh plump: turns edges on the smooth parts and closes the needles. Long thin ones have no room for paint."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for _ in range(4):
        e = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(9) < .35]; bmesh.ops.beautify_fill(bm, faces=list({f for q in e for f in q.link_faces}), edges=e, method='ANGLE')
        thin = [f for f in bm.faces if 2 * f.calc_area() < least * max(q.calc_length() for q in f.edges)]; used = set(); go = []
        for q in sorted({min(f.edges, key=lambda q: q.calc_length()) for f in thin}, key=lambda q: q.calc_length()):
            if q.calc_length() > least * 2.5 or used.intersection(q.verts): continue
            used.update(v for w in q.verts for g in w.link_faces for v in g.verts); go.append(q)
        if go: bmesh.ops.collapse(bm, edges=go)
    bm.to_mesh(ob.data); bm.free()


def gpu(s, samples):
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    if os.environ.get('GPU'):
        p = bpy.context.preferences.addons['cycles'].preferences; k = 'METAL' if sys.platform == 'darwin' else 'OPTIX'; p.compute_device_type = k; p.get_devices(); s.cycles.device = 'GPU'
        for d in p.devices: d.use = d.type == k


def _sep(s): q = s.n('ShaderNodeSeparateXYZ'); s.L(s.pos, q.inputs[0]); return q.outputs


def bands(s, rows, wave=(0, 1, 0)):
    """Horizontal stripes. rows of (top edge, colour) from the highest down: everything below an edge takes its colour. wave is (height, turns per metre along Y, start)."""
    x, y, z = _sep(s); h = s.math('MULTIPLY_ADD', s.math('SINE', s.math('MULTIPLY_ADD', y, wave[1], wave[2])), -wave[0], z)
    for top, col in rows: s.color = s.mix(s.math('MULTIPLY_ADD', h, -1 / .003, top / .003, True), s.color, rgb(col))
    return s


def spot(s, c, r0, r1, col, strength=1, scale=(1, 1, 1), inside=True):
    """Colour inside (or outside) a ball around c, fading from r0 to r1."""
    d = s.n('ShaderNodeVectorMath'); d.operation = 'SUBTRACT'; s.L(s.pos, d.inputs[0]); d.inputs[1].default_value = c
    m = s.n('ShaderNodeVectorMath'); m.operation = 'MULTIPLY'; s.L(d.outputs[0], m.inputs[0]); m.inputs[1].default_value = scale
    k = s.n('ShaderNodeVectorMath'); k.operation = 'LENGTH'; s.L(m.outputs[0], k.inputs[0]); r = s.n('ShaderNodeMapRange'); r.inputs[1].default_value = r0; r.inputs[2].default_value = r1; r.inputs[3].default_value = strength if inside else 0; r.inputs[4].default_value = 0 if inside else strength
    s.L(k.outputs['Value'], r.inputs[0]); s.color = s.mix(r.outputs[0], s.color, rgb(col)); return s


def chips(s, col, amount=.5, scale=5.5):
    """Places where the gel coat has flaked off: small, with ragged edges, in groups."""
    a = s.n('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = scale; a.inputs['Detail'].default_value = 6; a.inputs['Roughness'].default_value = .62; s.L(s.pos, a.inputs['Vector'])
    b = s.n('ShaderNodeTexNoise'); b.inputs['Scale'].default_value = 1.3; b.inputs['Detail'].default_value = 1; s.L(s.pos, b.inputs['Vector'])
    v = s.math('MULTIPLY_ADD', b.outputs[0], .22, a.outputs[0]); edge = .80 - .05 * amount
    s.color = s.mix(s.math('MULTIPLY_ADD', v, 1 / .012, -(edge - .014) / .012, True), s.color, (1, 1, .97, 1)); s.color = s.mix(s.math('MULTIPLY_ADD', v, 1 / .006, -edge / .006, True), s.color, rgb(col)); return s


def borrow_slivers(act, px):
    """Faces thinner than a pixel or two have no paint of their own. They borrow it from the nearest wider face, exactly where they lie on it, so an edge between two colours stays an edge."""
    from mathutils.bvhtree import BVHTree
    n = 0
    for o in act:
        bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv.verify(); bm.faces.ensure_lookup_table(); wide = []
        for f in bm.faces:
            p = [l[uv].uv * px for l in f.loops]; a = abs(sum(p[i - 1].x * p[i].y - p[i].x * p[i - 1].y for i in range(len(p)))) / 2; e = max((p[i] - p[i - 1]).length for i in range(len(p))); wide.append(a / e if e > 1e-6 else 0)
        co = [v.co.copy() for v in bm.verts]; trees = {}
        for mi in {f.material_index for f in bm.faces}:
            for least in (3, .75):
                good = [f for f in bm.faces if f.material_index == mi and wide[f.index] > least and len(f.verts) == 3]
                if good: trees[mi] = (BVHTree.FromPolygons(co, [[v.index for v in f.verts] for f in good]), good); break
        todo = []
        for f in bm.faces:
            if wide[f.index] >= .75 or f.material_index not in trees: continue
            t, good = trees[f.material_index]; hits = [h for h in t.find_nearest_range(f.calc_center_median(), .03) if f.normal.length < .5 or h[1].dot(f.normal) > .2]; h = min(hits, key=lambda h: h[3]) if hits else t.find_nearest(f.calc_center_median())
            g = good[h[2]]; q = [l.vert.co for l in g.loops]; w = [l[uv].uv for l in g.loops]; mid = (w[0] + w[1] + w[2]) / 3; k = max(.0, 1 - 1.2 / wide[g.index] * .8); new = []
            for l in f.loops:
                b = [max(0, x) for x in mathutils.interpolate.poly_3d_calc(q, mathutils.geometry.closest_point_on_tri(l.vert.co, *q))]; s = sum(b) or 1; u = sum((w[i] * (b[i] / s) for i in range(3)), w[0] * 0); new.append(mid + (u - mid) * k)
            todo.append((f, new)); n += 1
        for f, new in todo:
            for i, (l, u) in enumerate(zip(f.loops, new)): l[uv].uv = (u.x + cos(tau * i / 3) * .3 / px, u.y + sin(tau * i / 3) * .3 / px)
        bm.to_mesh(o.data); bm.free()
    print('RESULT slivers that borrow paint', n, flush=True)


Paint.bands, Paint.spot, Paint.chips = bands, spot, chips
