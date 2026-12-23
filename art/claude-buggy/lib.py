import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree

V = Vector
TAU = math.tau
MATS = {}
Q = .54            # roundness of turned parts and tubes; 1.0 is film quality
COL = None


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


def collection(name):
    global COL
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    COL = c
    return c


# ------------------------------------------------------------------ shaders
class NT:
    """Tiny node-tree helper."""

    def __init__(self, name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        self.m, self.t = m, m.node_tree
        self.n, self.l = self.t.nodes, self.t.links
        self.p = next(n for n in self.n if n.type == 'BSDF_PRINCIPLED')
        self._geo = None

    def add(self, kind, **kw):
        nd = self.n.new(kind)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def put(self, sock, val):
        if val is None:
            return
        if isinstance(val, bpy.types.NodeSocket):
            self.l.new(val, sock)
        elif isinstance(val, (tuple, list)) and len(val) == 3 and sock.type == 'RGBA':
            sock.default_value = (*val, 1)
        else:
            sock.default_value = val

    def math(self, op, a, b=None, c=None, clamp=False):
        nd = self.add('ShaderNodeMath', operation=op, use_clamp=clamp)
        for s, v in zip(nd.inputs, (a, b, c)):
            self.put(s, v)
        return nd.outputs[0]

    def mix(self, f, a, b, mode='MIX'):
        nd = self.add('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        self.put(nd.inputs[0], f)
        self.put(nd.inputs[6], a)
        self.put(nd.inputs[7], b)
        return nd.outputs[2]

    def mixf(self, f, a, b):
        nd = self.add('ShaderNodeMix', data_type='FLOAT')
        self.put(nd.inputs[0], f)
        self.put(nd.inputs[2], a)
        self.put(nd.inputs[3], b)
        return nd.outputs[0]

    def step(self, v, lo, hi):
        nd = self.add('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        self.put(nd.inputs[0], v)
        nd.inputs[1].default_value = lo
        nd.inputs[2].default_value = hi
        return nd.outputs[0]

    @property
    def geo(self):
        if not self._geo:
            self._geo = self.add('ShaderNodeNewGeometry')
        return self._geo

    def pos(self):
        return self.geo.outputs['Position']

    def obj(self):
        return self.add('ShaderNodeTexCoord').outputs['Object']

    def xyz(self, v=None):
        nd = self.add('ShaderNodeSeparateXYZ')
        self.l.new(v or self.pos(), nd.inputs[0])
        return nd.outputs

    def noise(self, scale, detail=4, rough=.55, vec=None, stretch=None, dist=0):
        nd = self.add('ShaderNodeTexNoise')
        nd.inputs['Scale'].default_value = scale
        nd.inputs['Detail'].default_value = detail
        nd.inputs['Roughness'].default_value = rough
        nd.inputs['Distortion'].default_value = dist
        vec = vec or self.obj()
        if stretch:
            mp = self.add('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = stretch
            self.l.new(vec, mp.inputs[0])
            vec = mp.outputs[0]
        self.l.new(vec, nd.inputs['Vector'])
        return nd.outputs[0]

    def bump(self, h, strength=.2, dist=.01):
        nd = self.add('ShaderNodeBump')
        nd.inputs['Strength'].default_value = strength
        nd.inputs['Distance'].default_value = dist
        self.l.new(h, nd.inputs['Height'])
        self.l.new(nd.outputs[0], self.p.inputs['Normal'])

    def edge(self, radius=.012):
        b = self.add('ShaderNodeBevel', samples=6)
        b.inputs[0].default_value = radius
        d = self.add('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        self.l.new(b.outputs[0], d.inputs[0])
        self.l.new(self.geo.outputs['Normal'], d.inputs[1])
        return self.math('SUBTRACT', 1.0, d.outputs['Value'])

    def dust(self, amount=1.0, top=1.0):
        """Sand that gathers low on the car and on upward faces."""
        z = self.xyz()[2]
        low = self.step(z, top, .15)
        up = self.step(self.xyz(self.geo.outputs['Normal'])[2], .3, 1.0)
        n = self.noise(5, 8, .65, vec=self.pos())
        n2 = self.noise(38, 6, .7, vec=self.pos())
        a = self.math('MULTIPLY', low, self.step(n, .33, .68))
        a = self.math('ADD', a, self.math('MULTIPLY', self.math('MULTIPLY', up, .22), self.step(n2, .4, .75)))
        return self.math('MULTIPLY', a, amount, clamp=True)

    def set(self, **kw):
        names = dict(color='Base Color', metal='Metallic', rough='Roughness', coat='Coat Weight',
                     coat_rough='Coat Roughness', emit='Emission Color', power='Emission Strength',
                     trans='Transmission Weight', ior='IOR', sheen='Sheen Weight', sss='Subsurface Weight', alpha='Alpha')
        for k, v in kw.items():
            self.put(self.p.inputs[names[k]], v)
        return self


SAND = (.50, .33, .17)


def paint(name, color, livery=None, dusty=.75, wear=1.0):
    t = NT(name)
    base = livery(t, color) if livery else color
    big = t.noise(1.7, 3, vec=t.pos())
    base = t.mix(t.math('MULTIPLY', t.step(big, .35, .75), .16), base, (.95, .75, .45), 'MULTIPLY')
    chips = t.noise(34, 6, .7, vec=t.pos())
    e = t.math('ADD', t.edge(), t.math('MULTIPLY', t.math('SUBTRACT', chips, .5), .20))
    chip = t.step(e, .07, .11)
    spots = t.step(t.noise(15, 9, .75, vec=t.pos()), .715, .735)
    scr = t.step(t.noise(9, 3, .5, vec=t.pos(), stretch=(.35, 9, 9)), .735, .76)
    chip = t.math('MULTIPLY', t.math('MAXIMUM', chip, t.math('MAXIMUM', spots, t.math('MULTIPLY', scr, .55))), wear, clamp=True)
    base = t.mix(chip, base, (.36, .34, .31))
    d = t.dust(dusty)
    base = t.mix(d, base, SAND)
    rough = t.mixf(chip, t.mixf(t.step(t.noise(7, 6, vec=t.pos()), .3, .8), .24, .42), .5)
    t.set(color=base, rough=t.mixf(d, rough, .92), metal=t.math('MULTIPLY', chip, .5),
          coat=t.math('MULTIPLY', t.math('SUBTRACT', 1, t.math('MAXIMUM', chip, d)), .8), coat_rough=.08)
    t.bump(t.math('SUBTRACT', t.math('MULTIPLY', t.noise(60, 3, vec=t.pos()), .06), chip), .22, .004)
    return t.m


def metal(name, color, rough=.35, brushed=False, dusty=.45, grime=.5):
    t = NT(name)
    n = t.noise(22, 7, .65, stretch=(1, 1, 14) if brushed else None)
    g = t.math('MULTIPLY', t.step(t.noise(6, 8, .7), .45, .72), grime)
    c = t.mix(g, color, tuple(x * .28 for x in color))
    d = t.dust(dusty)
    t.set(color=t.mix(d, c, SAND), metal=t.math('SUBTRACT', 1, d),
          rough=t.mixf(d, t.mixf(n, rough * .6, min(1, rough * 1.6)), .9))
    t.bump(n, .12, .003)
    return t.m


def plain(name, color, rough=.5, dusty=.4, bump=0, scale=60, **kw):
    t = NT(name)
    n = t.noise(scale, 5)
    c = t.mix(t.math('MULTIPLY', n, .5), color, tuple(x * .55 for x in color))
    d = t.dust(dusty)
    t.set(color=t.mix(d, c, SAND) if dusty else c, rough=t.mixf(d, rough, .95) if dusty else rough, **kw)
    if bump:
        t.bump(n, bump, .004)
    return t.m


# ----------------------------------------------------------------- geometry
def link(me, name, mat, smooth=True):
    o = bpy.data.objects.new(name, me)
    COL.objects.link(o)
    if mat:
        me.materials.append(MATS[mat])
    if smooth and isinstance(me, bpy.types.Mesh):
        me.shade_smooth()
    return o


def mirror(o):
    md = o.modifiers.new('Mirror', 'MIRROR')
    md.use_axis = (False, True, False)
    md.use_clip = True
    md.merge_threshold = .0005
    # mirror about the car's centre line, whatever the object's own transform is
    e = bpy.data.objects.get('CENTER')
    if not e:
        e = bpy.data.objects.new('CENTER', None)
        bpy.context.scene.collection.objects.link(e)
        e.hide_render = True
    md.mirror_object = e
    while o.modifiers[0] != md:
        o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


def bevel(o, w=.01, seg=3, angle=35):
    md = o.modifiers.new('Bevel', 'BEVEL')
    md.width, md.segments = w, seg
    md.limit_method, md.angle_limit = 'ANGLE', math.radians(angle)
    md.harden_normals = True
    return o


def subd(o, lv=2):
    md = o.modifiers.new('Subsurf', 'SUBSURF')
    md.levels = md.render_levels = lv
    return o


def solid(o, t=.02, off=-1):
    md = o.modifiers.new('Solidify', 'SOLIDIFY')
    md.thickness, md.offset = t, off
    return o


def mesh(name, verts, faces, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return link(me, name, mat, smooth)


def frame(a, b):
    """Rotation that takes +Z to the direction a->b."""
    return (V(b) - V(a)).to_track_quat('Z', 'Y').to_matrix().to_4x4()


def box(name, c, s, mat, rot=(0, 0, 0), bv=.012, seg=3, taper=None):
    hx, hy, hz = (x / 2 for x in s)
    tx, ty = taper or (1, 1)
    vs = [(x * hx * (tx if z > 0 else 1), y * hy * (ty if z > 0 else 1), z * hz)
          for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    o = mesh(name, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    o.location, o.rotation_euler = c, rot
    if bv:
        bevel(o, bv, seg)
    return o


def lathe(name, prof, mat, seg=48, a=(0, 0, 0), b=(0, 0, 1), sharp=35, close=False):
    """Revolve (radius, height) points around the axis a->b, starting at a."""
    vs, fs = [], []
    seg = seg if seg <= 8 else max(12, round(seg * Q / 2) * 2)
    n = len(prof)
    for i in range(seg):
        t = TAU * i / seg
        vs += [(r * math.cos(t), r * math.sin(t), h) for r, h in prof]
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n if close else n - 1):
            k2 = (k + 1) % n
            fs.append((i * n + k, j * n + k, j * n + k2, i * n + k2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = link(me, name, mat)
    me.set_sharp_from_angle(angle=math.radians(sharp))
    o.matrix_world = Matrix.Translation(V(a)) @ frame(a, b)
    return o


def cyl(name, a, b, r, mat, r2=None, seg=32, bv=.006):
    L = (V(b) - V(a)).length
    r2 = r if r2 is None else r2
    w = min(bv, r * .45, r2 * .45, L * .3)
    return lathe(name, [(0, 0), (r - w, 0), (r - w * .3, w * .3), (r, w), (r2, L - w), (r2 - w * .3, L - w * .3), (r2 - w, L), (0, L)], mat, seg, a, b, 50)


def tube(name, pts, r, mat, cyclic=False, smooth=True, res=8, fillet=None):
    """Round tube. smooth=True: curve through the points. fillet: straight runs with rounded corners."""
    pts = [V(p) for p in pts]
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth, cu.bevel_resolution = r, (1 if r < .012 else 2 if r < .026 else 3)
    cu.use_fill_caps = True
    if fillet:
        out = [pts[0]]
        for p0, p1, p2 in zip(pts, pts[1:], pts[2:]):
            d1, d2 = (p0 - p1), (p2 - p1)
            f = min(fillet, d1.length * .48, d2.length * .48)
            s, e = p1 + d1.normalized() * f, p1 + d2.normalized() * f
            out += [(s * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + e * t * t) for t in [i / 8 for i in range(9)]]
        pts = out + [pts[-1]]
        smooth = False
    if smooth:
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
        cu.resolution_u = max(3, round(res * Q))
    else:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for q, p in zip(sp.points, pts):
            q.co = (*p, 1)
        sp.use_smooth = True
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    COL.objects.link(o)
    cu.materials.append(MATS[mat])
    return o


def strap(name, pts, w, t, mat, up=(0, 0, 1), cyclic=False):
    """Flat strap swept along points; `up` is roughly the flat face's normal, or a function of the point."""
    pts = [V(p) for p in pts]
    n = len(pts)
    vs, fs = [], []
    for i, p in enumerate(pts):
        a = pts[i - 1] if i or cyclic else p
        b = pts[(i + 1) % n] if i < n - 1 or cyclic else p
        d = (b - a).normalized()
        u = V(up(p) if callable(up) else up)
        s = d.cross(u).normalized()
        u = s.cross(d).normalized()
        vs += [p + s * w / 2 + u * t / 2, p - s * w / 2 + u * t / 2, p - s * w / 2 - u * t / 2, p + s * w / 2 - u * t / 2]
    for i in range(n if cyclic else n - 1):
        j = (i + 1) % n
        fs += [(i * 4 + k, j * 4 + k, j * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4) for k in range(4)]
    if not cyclic:
        fs += [(0, 1, 2, 3), tuple((n - 1) * 4 + k for k in (3, 2, 1, 0))]
    o = mesh(name, vs, fs, mat)
    o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


def loft(name, rows, mat, lv=2, cap0=False, cap1=False, crease_cols=(), crease=.6, mir=True, thick=None):
    """rows: list of equal-length point lists -> quad surface."""
    n = len(rows[0])
    vs = [p for r in rows for p in r]
    fs = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n - 1)]
    if cap0:
        fs.append(tuple(range(n)))
    if cap1:
        fs.append(tuple((len(rows) - 1) * n + k for k in range(n)))
    o = mesh(name, vs, fs, mat)
    if crease_cols:
        at = o.data.attributes.new('crease_edge', 'FLOAT', 'EDGE')
        for e in o.data.edges:
            a, b = e.vertices
            if a % n == b % n and a % n in crease_cols:
                at.data[e.index].value = crease
    if mir:
        mirror(o)
    if thick:
        solid(o, thick)
    subd(o, lv)
    return o


def ell(name, c, r, mat, rot=(0, 0, 0), seg=32):
    bm = bmesh.new()
    seg = max(12, round(seg * Q / 4) * 4)
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = link(me, name, mat)
    o.location, o.scale, o.rotation_euler = c, r if isinstance(r, tuple) else (r, r, r), rot
    return o


_bolt = {}


def bolt(p, nrm, r=.011, mat='steel'):
    key = (mat,)
    if key not in _bolt:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.45, radius2=1.4, depth=.3, matrix=Matrix.Translation((0, 0, .15)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=1, radius2=.9, depth=.7, matrix=Matrix.Translation((0, 0, .6)))
        me = bpy.data.meshes.new('Bolt')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(MATS[mat])
        me.shade_smooth()
        me.set_sharp_from_angle(angle=.5)
        _bolt[key] = me
    o = bpy.data.objects.new('Bolt', _bolt[key])
    COL.objects.link(o)
    o.matrix_world = Matrix.Translation(V(p)) @ V(nrm).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(random.random() * 6, 4, 'Z') @ Matrix.Scale(r, 4)
    return o


def bvh(o):
    bpy.context.view_layer.update()
    return BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())


def join(objs, name, origin=None):
    """Bake modifiers and curves, then merge into one mesh object."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    new = []
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        k = bpy.data.objects.new(name, me)
        k.matrix_world = o.matrix_world.copy()
        new.append(k)
    col = objs[0].users_collection[0]
    for o in objs:
        bpy.data.objects.remove(o)
    base = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    base.location = origin or (0, 0, 0)
    for k in [base] + new:
        col.objects.link(k)
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=base, object=base, selected_objects=[base] + new, selected_editable_objects=[base] + new):
        bpy.ops.object.join()
    base.name = name
    return base
