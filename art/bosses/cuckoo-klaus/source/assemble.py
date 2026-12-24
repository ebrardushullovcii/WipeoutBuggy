"""python assemble.py model            builds and unwraps everything (work/model.blend)
python assemble.py bake color|orm|normal [pixels] [samples]   one picture at a time (work/<name>.png)
python assemble.py rig [raw]        lighter versions, skeleton, clips, cuckoo-klaus.blend and klaus-props.blend. raw: without pictures, into work/
Also works as blender -b -P assemble.py -- model"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import klaus, pickle
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; step = a[0]; T0 = time.time(); NAME = 'cuckoo-klaus'; STILL = ('case', 'roof')
def save(p, **k): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=p, **k)


def smaller(o, sizes):
    """Patches nobody looks at closely, like the dark inside, get less of the picture."""
    me = o.data; uv = me.uv_layers[0].data; q = np.empty(len(uv) * 2, F); uv.foreach_get('uv', q); q = q.reshape(-1, 2); up = list(range(len(me.polygons))); seen = {}
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for p in me.polygons:
        for l in p.loop_indices: k = (me.loops[l].vertex_index, round(float(q[l, 0]), 5), round(float(q[l, 1]), 5)); up[top(p.index)] = top(seen.setdefault(k, p.index))
    isl = {}; [isl.setdefault(top(p.index), []).append(p) for p in me.polygons]
    for ps in isl.values():
        k = max(sizes.get(me.materials[p.material_index].name.split('.')[0], 1) for p in ps)
        if k < 1: l = [i for p in ps for i in p.loop_indices]; c = q[l].mean(0); q[l] = c + (q[l] - c) * k
    uv.foreach_set('uv', q.ravel())


if step == 'model':
    klaus.make(); obs = []
    for p in PIECES: p.ob['texel'] = p.texel; obs.append(p.ob)
    kit.unwrap(obs, .001, float(os.getenv('ANG', 68))); [smaller(o, {'CK dark': .3, 'CK red2': .7}) for o in obs]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.0019, shape_method=os.getenv('SHAPE', 'CONVEX'), scale=True); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT')
    for p in PIECES:      # who gets a shadow painted on by its neighbours: everything that never moves
        q = [x for x in p.spots if '0' in x[2]]; p.ob['still'] = not p.alone and len(q) == 1 and q[0][1] in STILL and q[0][0] == Matrix()
    info = [(p.name, p.lod, [([list(r) for r in m], b if isinstance(b, str) else {k: v.tolist() for k, v in b.items()}, s) for m, b, s in p.spots]) for p in PIECES]; pickle.dump((info, klaus.BONES), open(WORK + '/model.pkl', 'wb')); save(WORK + '/model.blend')
    uv = 0
    for p in PIECES:
        me = p.ob.data; me.calc_loop_triangles(); q = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get('uv', q); q = q.reshape(-1, 2); t = np.array([l.loops for l in me.loop_triangles]); A, B, C = q[t[:, 0]], q[t[:, 1]], q[t[:, 2]]; uv += np.abs((B - A)[:, 0] * (C - A)[:, 1] - (B - A)[:, 1] * (C - A)[:, 0]).sum() / 2
    print('PICTURE USED', round(float(uv), 2))


if step == 'bake':
    tag = a[1]; px = int(a[2]) if len(a) > 2 else 2048; spp = int(a[3]) if len(a) > 3 else {'color': 16, 'orm': 4, 'normal': 2}[tag]
    info, B_ = pickle.load(open(WORK + '/model.pkl', 'rb')); bpy.ops.wm.open_mainfile(filepath=WORK + '/model.blend'); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = spp; S.cycles.use_denoising = False; S.render.use_persistent_data = False
    im = D.images.new('bake', px, px, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.full(px * px * 4, -5, F)); obs = [D.objects[n] for n, l, s in info]
    mats = {m for o in obs for m in o.data.materials}
    for m in mats:
        nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; [setattr(n, 'select', n == t) for n in nt.nodes]; nt.nodes.active = t; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(nt.nodes[{'color': 'BAKE_COLOR', 'orm': 'BAKE_ORM', 'normal': 'BAKE_SHADE'}[tag]].outputs[0], out.inputs[0])
    def local(v):
        for m in mats:
            for n in m.node_tree.nodes:
                if n.type == 'AMBIENT_OCCLUSION': n.only_local = v
    def bake(sel, seen):
        for o in S.objects: o.hide_render = o not in seen; o.select_set(o in sel)
        bpy.context.view_layer.objects.active = sel[0]; bpy.ops.object.bake(type='NORMAL' if tag == 'normal' else 'EMIT', margin=0, use_clear=False)
    still = [o for o in obs if o['still']]; around = []
    for n, l, spots in info:
        if D.objects[n]['still']: continue
        for m, b, s in spots:
            if b in STILL and '0' in s: o = D.objects.new('around', D.objects[n].data); o.matrix_world = Matrix(m); S.collection.objects.link(o); around.append(o)
    local(tag != 'color'); bake(still, still + around); print('STILL', len(still), round(time.time() - T0), 's', flush=True); local(True); [D.objects.remove(o) for o in around]
    rest = [o for o in obs if not o['still']]
    for i, o in enumerate(rest): o.location.x += 0; bake([o], [o])
    q = np.empty(px * px * 4, F); im.pixels.foreach_get(q); q = q.reshape(px, px, 4)[:, :, :3].copy(); full = q[..., 0] > -1; print('FILLED', tag, round(float(full.mean()), 3)); assert full.mean() > .3
    for _ in range(max(4, px // 200)):      # spread every patch a little, so far away versions don't pick up the gaps
        n = np.zeros(full.shape, F); c = np.zeros_like(q)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): w = np.roll(full, (dy, dx), (0, 1)); n += w; c += np.roll(q, (dy, dx), (0, 1)) * w[..., None]
        new = ~full & (n > 0); q[new] = c[new] / n[new][:, None]; full |= new
    q[~full] = {'color': (.12, .06, .035), 'orm': (1, .6, 0), 'normal': (.5, .5, 1)}[tag]; q = q.clip(0, 1)
    if tag == 'color': q = np.where(q <= .0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - .055)
    from PIL import Image; Image.fromarray(np.uint8(q[::-1] * 255 + .5)).save(WORK + '/%s-%s.png' % (NAME, tag))


def baked(raw):
    m = D.materials.new(NAME + ' | atlas'); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; L = nt.links.new; tx = {}
    if raw: p.inputs['Base Color'].default_value = (.5, .4, .3, 1); return m
    for i, k in enumerate(('color', 'orm', 'normal')):
        t = tx[k] = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(WORK + '/%s-%s.png' % (NAME, k)); t.image.name = NAME + '_' + k; t.image.pack(); t.location = (-900, 300 - 330 * i)
        if i: t.image.colorspace_settings.name = 'Non-Color'
    sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-500, -30); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-500, -360); L(tx['color'].outputs[0], p.inputs['Base Color']); L(tx['orm'].outputs[0], sp.inputs[0]); L(sp.outputs[1], p.inputs['Roughness']); L(sp.outputs[2], p.inputs['Metallic']); L(tx['normal'].outputs[0], nm.inputs[1]); L(nm.outputs[0], p.inputs['Normal']); return m


def thin(o, ratio):
    """A copy with that share of the triangles."""
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
    if ratio < 1:
        m = c.modifiers.new('less', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = c
        with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]): bpy.ops.object.modifier_apply(modifier='less')
    c.data.validate(); return c


if step == 'rig':
    raw = 'raw' in a; info, BONES = pickle.load(open(WORK + '/model.pkl', 'rb')); klaus.bones(); BONES = klaus.BONES; info = [(n, klaus.lods(n, l), s) for n, l, s in info]; bpy.ops.wm.open_mainfile(filepath=WORK + '/model.blend'); S = bpy.context.scene; S.render.fps = 30; S.unit_settings.system = 'METRIC'; mat = None if raw else baked(raw); masters = {}
    for n, l, spots in info:
        o = D.objects[n]; me = o.data
        if mat: me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set('material_index', [0] * len(me.polygons))
        [me.color_attributes.remove(c) for c in list(me.color_attributes)] if mat else None; [o.__delitem__(k) for k in list(o.keys())]; masters[n] = o
        if n.startswith('Arm_'): me.transform(klaus.squash(int(n[-1]) - 1))
    parts = []; COUNT = {}
    for lod in range(3):
        cut = {n: thin(masters[n], l[lod]) for n, l, s in info if s and l[lod] > 0}
        for st_ in '0123':
            here = []
            for n, l, spots in info:
                for m, b, s in spots:
                    if st_ not in s or n not in cut: continue
                    m = Matrix(m); c = cut[n].copy(); c.data = cut[n].data.copy(); S.collection.objects.link(c); c.data.transform(m)
                    if m.determinant() < 0: c.data.flip_normals()
                    if isinstance(b, str): c.vertex_groups.new(name=b).add(range(len(c.data.vertices)), 1, 'REPLACE')
                    elif lod == 0 and l[0] == 1 and 'cuckoo' in b:
                        for k, w in b.items():
                            g = c.vertex_groups.new(name=k); [g.add([i], float(v), 'REPLACE') for i, v in enumerate(w) if v > .004]
                    else:      # thinned out: work the weights out again from the height
                        z = coords(c); w = {}
                        if 'cuckoo' in b: h = (z[:, 2] > klaus.BIRD.z + 1).astype(F); w = {'cuckoo_head': h, 'cuckoo': 1 - h}
                        else: w = klaus.wool(z[:, 2], '.L' if z[:, 0].mean() > 0 else '.R')
                        for k, v in w.items(): g = c.vertex_groups.new(name=k); [g.add([i], float(x), 'REPLACE') for i, x in enumerate(v) if x > .004]
                    here.append(c)
            o = join('CK_S%s_Body_LOD%d' % (st_, lod), here); o['damage_step'] = st_; parts.append(o); COUNT[st_, lod] = tri_count(o)
        [D.objects.remove(o) for o in cut.values()]
    print('TRIANGLES', {l: [COUNT[s, l] for s in '0123'] for l in range(3)}, round(time.time() - T0), 's', flush=True)
    props = [D.objects[n] for n, l, s in info if n.startswith('Klaus_')]; [D.objects.remove(o) for n, o in masters.items() if o not in props]; [D.objects.remove(o) for o in list(D.objects) if o.name.startswith('PROJ_')]
    import moves; A = moves.skeleton('CK_Rig'); used = {g.name for o in parts for g in o.vertex_groups}; print('BONES', len(A.data.bones), 'without a mesh', set(BONES) - used); assert used <= set(BONES)
    for o in parts: m = o.modifiers.new('Rig', 'ARMATURE'); m.object = A; o.parent = A
    for n, (b, p) in klaus.POINTS.items(): e = D.objects.new(n, None); S.collection.objects.link(e); e.empty_display_size = .4; e.parent = A; e.parent_type = 'BONE'; e.parent_bone = b; bpy.context.view_layer.update(); e.matrix_world = Matrix.Translation(V(p))
    moves.clips(A); A['forward'] = '-Y'; A['scale'] = '1 unit = 1 m'; D.orphans_purge(do_recursive=True)
    keep = [A] + parts + [o for o in S.objects if o.type == 'EMPTY']; c = D.collections.new(NAME); S.collection.children.link(c)
    for o in keep: [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o)
    for o in parts: v = o.name == 'CK_S0_Body_LOD0'; o.hide_render = not v; o.hide_set(not v)
    for o in props: o.hide_render = True
    moves.use(A, 'Tick', 1); S.frame_start = 1; S.frame_end = 60; W = os.path.join(WORK, 'raw.blend')
    if raw: save(W)
    else:
        save(WORK + '/all.blend'); [D.objects.remove(o) for o in props]; D.orphans_purge(do_recursive=True); S.name = NAME; save(ROOT + '/%s.blend' % NAME, compress=True)
        bpy.ops.wm.open_mainfile(filepath=WORK + '/all.blend'); [D.objects.remove(o) for o in list(D.objects) if not o.name.startswith('Klaus_')]; [D.actions.remove(x) for x in list(D.actions)]
        for i, o in enumerate(D.objects): o.location = (0, 0, 0); o.hide_render = False; o.hide_set(False)
        for x in list(D.collections): D.collections.remove(x)
        D.orphans_purge(do_recursive=True); S = bpy.context.scene; S.name = 'klaus-props'; print('PROPS', [(o.name, tri_count(o)) for o in D.objects]); save(ROOT + '/klaus-props.blend', compress=True)
print('T', step, round(time.time() - T0, 1))
