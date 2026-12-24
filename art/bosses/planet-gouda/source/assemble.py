"""python assemble.py model                    sculpts everything and lays out the one atlas (work/model.blend)
python assemble.py bake color|orm|normal    one picture at a time, about a minute each on four cores
python assemble.py rig                      damage steps, three distances, skeleton, clips -> planet-gouda.blend and .glb"""
from base import *
import bmesh, gouda, pack
from gouda import C, R, HOLES, ball_at, BONES
NAME = 'planet-gouda'; step = ARGS[0]; T0 = time.time()
SLIM = {'Tufts': 4700, 'Boot': 1150, 'Trim': 1250, 'Pack': 2100, 'Helmet': 1650, 'Ear.': 1250, 'Paw': 980, 'Sleeve': 640, 'Teeth': 420, 'Ball': 11500, 'Tail': 900, 'Badge': 440}
TEXEL = {'Front': 1.5, 'Ball': .8, 'Eye.': 1.7, 'Lid': 1.2, 'Teeth': 1.3, 'Nose': 1.4, 'Tufts': .6, 'Badge': 1.5, 'Cheese': 1.15, 'Flag': 1.3, 'Vest': .95, 'Uvula': .6, 'Moons': .6, 'Leg': .7, 'Holes': .8, 'Crumbs': .7, 'Whiskers': .7}
parts = lambda: [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('PG_')]
short = lambda o: o.name.split('_', 2)[2]


def slim(o, n):
    k = tri_count(o)
    if k <= n * 1.02: return o
    smooth = o.data.has_custom_normals; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / k; m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.object.modifier_apply(modifier='d')
    return o


def fresh_normals(o, angle=58):
    """Smooth shading again after faces were taken away."""
    me = o.data
    if me.has_custom_normals:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], mesh=me): bpy.ops.mesh.customdata_custom_splitnormals_clear()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=radians(angle)); return o


def tidy(o):
    """At most three bones per vertex, adding up to one."""
    bpy.context.view_layer.objects.active = o
    for q in bpy.context.view_layer.objects: q.select_set(q is o)
    bpy.ops.object.vertex_group_limit_total(limit=3); bpy.ops.object.vertex_group_clean(group_select_mode='ALL', limit=.004); bpy.ops.object.vertex_group_normalize_all(lock_active=False)


def copy(o, name):
    c = o.copy(); c.data = o.data.copy(); c.name = c.data.name = name; bpy.context.scene.collection.objects.link(c); return c


def layout(obs, margin):
    """One atlas. Like unwrap() from the kit, but with fewer and larger patches, and packed by their real outline."""
    ctx = bpy.context
    for o in obs:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV')
    for ang, some in ((66, lambda n: not n.startswith(LONG)), (88, lambda n: n.startswith(LONG))):
        act = [o for o in obs if some(short(o))]
        for o in ctx.view_layer.objects: o.select_set(o in act)
        ctx.view_layer.objects.active = act[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(ang), island_margin=0, area_weight=.5, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    [pressed(o) for o in obs if short(o).startswith(FLAT)]
    for o in ctx.view_layer.objects: o.select_set(o in obs)
    ctx.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); real_size(obs); [unrolled(o) for o in obs if short(o).startswith('Vest')]
    for o in obs:
        uv = o.data.uv_layers[0].data; a = np.empty(len(uv) * 2, F); uv.foreach_get('uv', a); uv.foreach_set('uv', a * o.get('texel', 1))
    return pack.pack(obs)


def unrolled(o):
    """The vest as flat strips of cloth in its real size. Its rim borrows the colour from the edge of the lining."""
    c = np.empty(len(o.data.vertices) * 3, F); o.data.attributes['Cloth'].data.foreach_get('vector', c); c = c.reshape(-1, 3); uv = o.data.uv_layers[0].data
    for f in o.data.polygons:
        q = c[list(f.vertices)]; k = q[:, 2]; rim = k.min() != k.max(); lin = k.max() > 0; s = .45 if lin else 1; n = int(q[:, 0].mean() * 8)
        for l, w in zip(f.loop_indices, q): uv[l].uv = (w[0] * 36.9 * s + 3 * n + (100 if lin else 0) + (200 if rim else 0), (0 if rim else w[1] * 5.2 * s))
def real_size(obs):
    """Average scaling keeps proportions, this brings all of it back to metres."""
    A = B = 0
    for o in obs:
        uv = np.empty(len(o.data.loops) * 2, F); o.data.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); A += sum(p.area for p in o.data.polygons)
        for p in o.data.polygons: q = uv[p.loop_start:p.loop_start + p.loop_total]; B += abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2
    k = float(sqrt(A / B))
    for o in obs: uv = np.empty(len(o.data.loops) * 2, F); o.data.uv_layers[0].data.foreach_get('uv', uv); o.data.uv_layers[0].data.foreach_set('uv', uv * k)


def pressed(o):
    """Small flat things: every loose piece is laid down like a pressed flower, its back lies under its front."""
    bm = bmesh.new(); bm.from_mesh(o.data); L = bm.loops.layers.uv[0]; seen = set(); k = 0
    for f in bm.faces:
        if f in seen: continue
        S = [f]; seen.add(f); part = []
        while S:
            g = S.pop(); part.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); S.append(h)
        P = np.array([v.co for g in part for v in g.verts]); m = P.mean(0); w, A = np.linalg.eigh(np.cov((P - m).T)); u, v = A[:, 2], A[:, 1]; k += 1
        for g in part:
            for l in g.loops: q = np.array(l.vert.co) - m; l[L].uv = (float(q @ u) + 20 * k, float(q @ v))
    bm.to_mesh(o.data); bm.free()
FLAT = ('Tufts', 'Crumbs', 'Whiskers', 'Brow', 'Nails', 'Seams', 'Face', 'Trim', 'Holes', 'EarPlaster', 'HeadPlaster', 'Uvula')
LONG = ('Tufts', 'Holes', 'Trim', 'Tail', 'Suit', 'Seams', 'Crumbs', 'Whiskers', 'Moons', 'Boot', 'Pack', 'Sleeve', 'Brow', 'Face', 'Helmet', 'Arm', 'Nails')


if step == 'model':
    M, obs = gouda.make()
    for o in obs:
        for k, n in SLIM.items():
            if short(o).startswith(k): slim(o, n); fresh_normals(o) if k != 'Ball' else None
    u = bpy.data.objects['PG_S3_Suit']; bm = bmesh.new(); bm.from_mesh(u.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.6 and f.calc_center_median().z < .15], context='FACES'); bm.to_mesh(u.data); bm.free()
    b = bpy.data.objects['PG_S012_Ball']      # face and belly get more room in the picture than her back
    fr = [f.center.y < -4.2 and f.center.z < 11.6 for f in b.data.polygons]; bpy.context.view_layer.objects.active = b
    for q in bpy.context.view_layer.objects: q.select_set(q is b)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); b.data.polygons.foreach_set('select', fr); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    q = next(x for x in bpy.context.selected_objects if x is not b); q.name = q.data.name = 'PG_S012_Front'
    for o in parts():
        for k, n in TEXEL.items():
            if short(o).startswith(k) and 'texel' not in o: o['texel'] = n
    layout(parts(), .0016); a = 0
    for o in parts():
        uv = np.empty(len(o.data.loops) * 2, F); o.data.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        for p in o.data.polygons: q = uv[p.loop_start:p.loop_start + p.loop_total]; a += abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2
    print('ATLAS used %.0f%%' % (100 * a)); [print('STEP', s, sum(tri_count(o) for o in parts() if s in o.name.split('_')[1])) for s in '0123']; save(WORK + '/model.blend')

if step == 'bake':
    tag = ARGS[1]; px = 2048; bpy.ops.wm.open_mainfile(filepath=WORK + '/model.blend'); S = bpy.context.scene; act = parts(); cpu(S, {'color': 14, 'orm': 6, 'normal': 4}[tag]); im = bpy.data.images.new(NAME + '-' + tag, px, px, alpha=False); im.generated_color = (.5, .5, 1, 1) if tag == 'normal' else (.2, .2, .2, 1)
    if tag != 'color': im.colorspace_settings.name = 'Non-Color'
    for o in S.objects: o.select_set(o in act); o.hide_render = False
    bpy.context.view_layer.objects.active = act[0]
    for m in {m for o in act for m in o.data.materials}:
        nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(nt.nodes[{'color': 'BAKE_COLOR', 'orm': 'BAKE_ORM', 'normal': 'BAKE_SHADE'}[tag]].outputs[0], out.inputs[0])
    bpy.ops.object.bake(type='NORMAL' if tag == 'normal' else 'EMIT', margin=8, use_clear=False); q = np.empty(px * px * 4, F); im.pixels.foreach_get(q); q = q.reshape(-1, 4)[:, :3]; full = float((np.abs(q - np.array(im.generated_color[:3])).max(1) > .01).mean()); print('FILLED', tag, round(full, 2)); im.filepath_raw = os.path.join(WORK, im.name + '.png'); im.file_format = 'PNG'; im.save()


def baked():
    m = bpy.data.materials.new(NAME); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; T = {}; L = nt.links.new
    for i, k in enumerate(('color', 'orm', 'normal')):
        t = T[k] = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(WORK + '/%s-%s.png' % (NAME, k)); t.image.pack(); t.image.filepath_raw = '//%s-%s.png' % (NAME, k); t.location = (-900, 300 - 330 * i)
        if i: t.image.colorspace_settings.name = 'Non-Color'
    sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-500, -30); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-500, -360); L(T['color'].outputs[0], p.inputs['Base Color']); L(T['orm'].outputs[0], sp.inputs[0]); L(sp.outputs[1], p.inputs['Roughness']); L(sp.outputs[2], p.inputs['Metallic']); L(T['normal'].outputs[0], nm.inputs[1]); L(nm.outputs[0], p.inputs['Normal']); return m


def weld(o):
    """Both halves of the ball become one again, with the normals they had."""
    me = o.data; co = coords(o).copy(); n = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('normal', n); cn = np.empty(len(me.loops) * 3, F); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); N = np.zeros((len(co), 3)); np.add.at(N, vi, cn)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(co)); [kd.insert(c, i) for i, c in enumerate(co)]; kd.balance(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bm.to_mesh(me); bm.free(); return kd, N
def old_normals(o, kd, N, skip=()):
    me = o.data; out = []
    for v in me.vertices: q = kd.find_n(v.co, 3); w = sum((V(N[i]).normalized() / (d + 1e-4) for _, i, d in q), V((0, 0, 0))); out.append(w.normalized())
    me.normals_split_custom_set_from_vertices(out)


def cut_ball(b):
    """Step 2: the same ball with cheese holes. The bowls behind them are parts of their own."""
    o = copy(b, 'PG_S2_Ball'); bm = bmesh.new()
    for az, z, k in HOLES: p = ball_at(az, z); T = T4(p) @ (p - C).to_track_quat('Z', 'Y').to_matrix().to_4x4(); bmesh.ops.create_cone(bm, cap_ends=True, segments=18, radius1=k * 1.0, radius2=k * 1.0, depth=2.4, matrix=T)
    me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free(); c = bpy.data.objects.new('cut', me); bpy.context.scene.collection.objects.link(c); me.materials.append(bpy.data.materials.new('CUT')); m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'; m.material_mode = 'TRANSFER'; bpy.context.view_layer.objects.active = o; bpy.context.view_layer.update()
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.object.modifier_apply(modifier='b')
    bad = [i for i, q in enumerate(o.data.materials) if q and q.name.startswith('CUT')]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in bad], context='FACES'); bm.to_mesh(o.data); bm.free(); bpy.data.objects.remove(c)
    while len(o.data.materials) > 1: o.data.materials.pop()
    o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.vertex_groups.clear(); put(o, gouda.weights(coords(o))); print('CUT', tri_count(b), '->', tri_count(o)); return o


def finished_parts():
    """One material, and the copies that need no room in the picture."""
    m = baked()
    for o in list(bpy.data.objects):
        if o.name.startswith('PROJ_'): bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    for o in parts():
        o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); 'texel' in o and o.__delitem__('texel')
        for a in ('Cloth', 'Tint'):
            if a in o.data.attributes: o.data.attributes.remove(o.data.attributes[a])
    b = join('PG_S01_Ball', [bpy.data.objects['PG_S012_Ball'], bpy.data.objects['PG_S012_Front']]); kd, N = weld(b); old_normals(b, kd, N); o = cut_ball(b); old_normals(o, kd, N)
    # the badge hangs by a thread from step 1
    B = V(BONES['badge'][0]); n = (ball_at(56, 7.75) - C).normalized(); u = (Z - n * n.z).normalized(); d = copy(bpy.data.objects['PG_S0_Badge'], 'PG_S12_Badge'); d.data.transform(T4(-u * 1.25 + n * .14) @ T4(B) @ Matrix.Rotation(radians(48), 4, n) @ T4(-B))
    # her things around the small mouse
    for src, name, T in (('PG_S012_Helmet', 'PG_S3_Helmet', T4(V((1.75, -1.95, .72))) @ Matrix.Rotation(radians(-62), 4, 'X') @ Matrix.Rotation(radians(30), 4, 'Z') @ Matrix.Scale(.52, 4)), ('PG_S0_Badge', 'PG_S3_Badge', None), ('PG_S012_Pack', 'PG_S3_Pack', T4(V((-1.3, 2.35, .62))) @ Matrix.Rotation(radians(-68), 4, 'X') @ Matrix.Rotation(radians(16), 4, 'Z') @ Matrix.Scale(.5, 4) @ T4(-V((0, 8.0, 8.35)))), ('PG_S012_Flag', 'PG_S3_Flag', T4(V((-2.3, 1.2, .1))) @ Matrix.Rotation(radians(-14), 4, 'Y') @ Matrix.Scale(.62, 4) @ T4(-V((-.15, 1.5, 13.4))))):
        q = copy(bpy.data.objects[src], name)
        if name == 'PG_S3_Badge': w = V((-1.0, -1.75, 0)); T = None; s = bpy.data.objects['PG_S3_Suit']; h = s.ray_cast(V((-1.15, -1.55, 4)), -Z); w, k = h[1], h[2]; T = T4(w + k * .06) @ Z.rotation_difference(k).to_matrix().to_4x4() @ Matrix.Rotation(radians(-25), 4, 'Z') @ Matrix.Scale(.42, 4) @ (n.rotation_difference(Z).to_matrix().to_4x4()) @ T4(-B)
        elif name == 'PG_S3_Helmet': A = (gouda.ear_frame(1) @ Matrix.Rotation(radians(14), 3, 'Y') @ Matrix.Rotation(radians(8), 3, 'X')).to_4x4(); T = T @ A.inverted() @ T4(-V(BONES['helmet'][0]))
        q.data.transform(T)
        for v in q.data.vertices: v.co.z = v.co.z if v.co.z > .1 else .1 + (v.co.z - .1) * .05      # what would stick in the ground lies flat on it
        q.vertex_groups.clear(); put(q, {'Helmet': 'helmet', 'Badge': 'badge', 'Pack': 'pack', 'Flag': 'squash'}[name.split('_')[2]])
    return m


# ------------------------------------------------------------------ three distances
NAMES = {'S012': 'Body', 'S01': 'Suit', 'S0': 'Things', 'S12': 'Plasters', 'S1': 'Things', 'S2': 'Holes', 'S3': 'Tiny'}      # what the parts of a step are joined into
GONE = {1: ('Crumbs', 'Uvula', 'Nails', 'Face'), 2: ('Crumbs', 'Uvula', 'Nails', 'FingerNail', 'Face', 'Trim', 'Seams', 'TailBandage', 'HeadPlaster', 'Tongue', 'Lid', 'Leg')}
KEEP = {1: {'Finger.': .5, 'Ball': .42, 'Tufts': .30, 'Vest': .42, 'Trim': .22, 'Eye.': .6, 'Lid': .5, 'Whiskers': .7, 'Holes': .34, 'Cheese': .5, 'Nose': .5, 'Brow': .6, 'Suit': .42, 'Mouse': .6, 'Ear.': .42, 'Flag': .5},
        2: {'Ball': .125, 'Tufts': .055, 'Vest': .10, 'Eye.': .24, 'Whiskers': .25, 'Holes': .07, 'Cheese': .15, 'Nose': .2, 'Brow': .3, 'Boot': .09, 'Pack': .11, 'Helmet': .13, 'Ear.': .15, 'EarIn': .14, 'Moons': .2, 'Paw': .13, 'Finger.': .2, 'Teeth': .15, 'Flag': .25, 'Suit': .16, 'Mouse': .3}}
def islands(bm):
    seen = set(); out = []
    for v in bm.verts:
        if v in seen: continue
        S = [v]; seen.add(v); q = []
        while S:
            w = S.pop(); q.append(w)
            for e in w.link_edges:
                o = e.other_vert(w)
                if o not in seen: seen.add(o); S.append(o)
        out.append(q)
    return out
def fewer(o, share):
    """Only the largest loose pieces stay. Better than grinding every lock of fur down to a splinter."""
    bm = bmesh.new(); bm.from_mesh(o.data); P = islands(bm); size = lambda q: max((a.co - q[0].co).length for a in q); P.sort(key=size, reverse=True); bmesh.ops.delete(bm, geom=[v for q in P[max(1, int(len(P) * share)):] for v in q], context='VERTS'); bm.to_mesh(o.data); bm.free()
def lighter(o, lod):
    s = short(o)
    if s.startswith(GONE[lod]): return None
    c = copy(o, 'TMP_%d_%s' % (lod, o.name)); n = tri_count(c)
    if s.startswith(('Tufts', 'Holes')) and 'S3' not in o.name and lod == 2 and s != 'Holes': fewer(c, .34)
    k = next((v for q, v in KEEP[lod].items() if s.startswith(q)), .36 if lod == 1 else .12); slim(c, max(8, n * k)); fresh_normals(c, 70); return c


def clean(o):
    """No triangles without a surface and none twice, importers drop them anyway."""
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); out = []
    for f in bm.faces:
        k = frozenset(tuple(round(q, 6) for q in v.co) for v in f.verts)
        if len(k) < 3 or k in seen or f.calc_area() < 1e-9: out.append(f)
        seen.add(k)
    if out: bmesh.ops.delete(bm, geom=out, context='FACES'); bm.to_mesh(o.data)
    bm.free()


def rigged():
    import moves
    S = bpy.context.scene; S.render.fps = 30; A = my.skeleton('PG_Rig', {n: b for n, b in BONES.items()}); A['forward'] = '-Y'; A['scale'] = '1 unit = 1 m'; by = {}
    for o in parts(): by.setdefault(o.name.split('_')[1], []).append(o)
    done = []
    for code, obs in by.items():
        far = {l: [q for q in (lighter(o, l) for o in obs) if q] for l in (1, 2)}
        for l, q in ((0, obs), *far.items()):
            if q: o = join('PG_%s_%s_LOD%d' % (code, NAMES[code], l), q); done.append(o)
    for o in done: tidy(o); clean(o); my.bind(o, A)
    for l in range(3): print('LOD', l, [sum(tri_count(o) for o in done if s in o.name.split('_')[1] and o.name.endswith(str(l))) for s in '0123'])
    points(A); moves.clips(A); return A, done


POINTS = {'Point_Hat': ('crown', (0, -.6, 14.0)), 'Point_Foam': ('crown', (0, 0, 14.0)), 'Point_Globe': ('jaw', (0, -6.0, 5.75)), 'Point_Shirt': ('belly', (0, -7.05, 4.9))}
def points(A):
    for n, (b, p) in POINTS.items():
        e = bpy.data.objects.new(n, None); e.empty_display_type = 'ARROWS'; e.empty_display_size = .6; bpy.context.scene.collection.objects.link(e); e.parent = A; e.parent_type = 'BONE'; e.parent_bone = b; bpy.context.view_layer.update(); e.matrix_world = T4(V(p))
def export(p): bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_extras=True, export_rest_position_armature=True, export_yup=True, export_image_format='AUTO', export_influence_nb=4, export_all_vertex_colors=False); print('GLB', os.path.basename(p), round(os.path.getsize(p) / 1e6, 1), 'MB')


if step in ('parts', 'rig'):
    bpy.ops.wm.open_mainfile(filepath=WORK + '/model.blend'); gouda.bones(); finished_parts(); [print('STEP', s, sum(tri_count(o) for o in parts() if s in o.name.split('_')[1])) for s in '0123']
    if step == 'parts': save(WORK + '/raw.blend')
if step == 'rig':
    A, obs = rigged(); S = bpy.context.scene
    for o in list(bpy.data.objects):
        if o not in obs and o is not A and not o.name.startswith('Point_'): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    for o in S.objects: o.hide_set(False); o.select_set(True)
    my.use(A, 'Bounce_Walk', 1); S.frame_start = 1; S.frame_end = 40
    for o in obs: v = '0' in o.name.split('_')[1] and o.name.endswith('LOD0'); o.hide_render = not v; o.hide_set(not v)
    S.name = NAME; save(os.path.join(ROOT, NAME + '.blend'), compress=True); print('SAVED', len(A.data.bones), 'bones')
if step == 'glb':
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, NAME + '.blend')); A = bpy.data.objects['PG_Rig']; A.animation_data.action = None
    for o in bpy.context.scene.objects: o.hide_set(False); o.select_set(True)
    for t in A.animation_data.nla_tracks: t.mute = False
    export(os.path.join(WORK, NAME + '.glb'))
print('T', step, round(time.time() - T0, 1))
