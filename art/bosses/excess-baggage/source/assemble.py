"""python assemble.py model              builds all three and lays out one texture (work/model.blend)
python assemble.py bake color|orm|normal   paints one picture. DEV=GPU uses the graphics card
python assemble.py rig                     mirrors, joins, lighter versions, skeleton, clips, excess-baggage.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
NAME, SETS = 'excess-baggage', {'big': (0, 0), 'middle': (1, 40), 'small': (2, 70)}; PX = 2048


def flatten(o):
    """Patches seen from six sides, with crumbs handed to their neighbours. Far fewer pieces than Blender's own projection."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); N = np.array([f.normal[:] for f in bm.faces]); W_ = np.array([f.calc_area() for f in bm.faces]) + 1e-9; nb = [[e.link_faces[0].index if e.link_faces[1].index == f.index else e.link_faces[1].index for e in f.edges if len(e.link_faces) == 2] for f in bm.faces]; s6 = np.concatenate([N, -N], 1); lab = s6.argmax(1); part = np.full(len(lab), -1); np_ = 0
    for i in range(len(lab)):      # loose pieces of one object
        if part[i] < 0:
            st_ = [i]; part[i] = np_
            while st_:
                for k in nb[st_.pop()]:
                    if part[k] < 0: part[k] = np_; st_.append(k)
            np_ += 1
    tot = np.bincount(part, W_)
    for _ in range(12):
        isl = np.full(len(lab), -1); G = []
        for i in range(len(lab)):
            if isl[i] < 0:
                st_ = [i]; isl[i] = len(G); g = [i]
                while st_:
                    for k in nb[st_.pop()]:
                        if isl[k] < 0 and lab[k] == lab[i]: isl[k] = len(G); st_.append(k); g.append(k)
                G.append(g)
        moved = 0
        for g in sorted(G, key=lambda g: W_[g].sum()):
            share = W_[g].sum() / tot[part[g[0]]]; least = .55 if share > .004 else .2      # never lay a patch down so flat that its paint gets stretched
            if share > .07: continue
            v = {}
            for i in g:
                for k in nb[i]:
                    if isl[k] != isl[i] and (W_[g] @ s6[g])[lab[k]] > least * W_[g].sum(): v[lab[k]] = v.get(lab[k], 0) + 1
            if v: lab[g] = max(v, key=v.get); moved += 1
        if not moved: break
    ax = ((1, 2), (0, 2), (0, 1)); a = np.empty((len(me.loops), 2), F); co = coords(o); mid = np.array([f.calc_center_median()[:] for f in bm.faces]); side = np.zeros(len(lab), int)
    for g in G:                    # a hollow frame becomes four strips, so its middle isn't wasted
        g = np.array(g); q = mid[g][:, ax[lab[g[0]] % 3]]; lo, hi = q.min(0), q.max(0); box = np.prod(hi - lo)
        if len(g) > 12 and box > .02 and (W_[g] * np.abs(s6[g, lab[g[0]]])).sum() < .5 * box: side[g] = np.stack([q[:, 0] - lo[0], hi[0] - q[:, 0], q[:, 1] - lo[1], hi[1] - q[:, 1]], 1).argmin(1)
    for f, p in enumerate(me.polygons):
        u, v = ax[lab[f] % 3]; sg = (1 if lab[f] < 3 else -1) * (-1 if lab[f] % 3 == 1 else 1); k = UNSEEN[lab[f]] if o.name in ('Body', 'Lid', 'Mid', 'MidLid', 'Small', 'SmallLid') else 1
        for l in p.loop_indices: q = co[me.loops[l].vertex_index]; a[l] = (q[u] * sg * k + side[f] * 50 + lab[f] * 200 + part[f] * 2000, q[v] * k)
    me.uv_layers[0].data.foreach_set('uv', a.ravel()); bm.free()


UNSEEN = (1, .85, 1, 1, 1, .5)      # left, back, top, right, front, bottom
FAINT = {'pink': .42, 'dark': .25, 'bind': .7, 'steel': .8, 'cream': .7}      # nobody looks for detail there
TWINS = (('_R', '_L'), ('MidWheelFR', 'MidWheelFL'), ('MidWheelBL', 'MidWheelFL'), ('MidWheelBR', 'MidWheelFL'), ('SmallLegFR', 'SmallLegFL'), ('SmallLegBL', 'SmallLegFL'), ('SmallLegBR', 'SmallLegFL'))
def layout(obs):
    """One texture for everything. Threads, nails, teeth, wheels, legs and the two sides of a face share the patch of the first of their kind."""
    sized = {o.name: o for o in obs}; same = {}
    for o in obs:
        for a, b in TWINS:
            q = sized.get(o.name.replace(a, b)) if a in o.name else None
            if q is not None and q is not o and len(q.data.loops) == len(o.data.loops) and len(q.data.polygons) == len(o.data.polygons): same[o.name] = q; break
    act = [o for o in obs if o.name not in same]; print('PATCHES', len(act), 'shared', len(same))
    for o in obs:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV')
    [flatten(o) for o in act]
    for o in act:
        uv = o.data.uv_layers[0].data; a = np.empty(len(uv) * 2, F); uv.foreach_get('uv', a); a = a.reshape(-1, 2) * min(o.get('texel', 1), 2)
        for p in o.data.polygons:
            k = FAINT.get(o.data.materials[p.material_index].name[3:], 1) if o.data.materials[p.material_index] else 1
            if k != 1: a[p.loop_start:p.loop_start + p.loop_total] *= k
        uv.foreach_set('uv', a.ravel())
    import pack; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; tris, home = [], []
    for o in act:
        me = o.data; n = o.get('rep') or len(me.polygons); a = np.empty((len(me.loops), 2), F); me.uv_layers[0].data.foreach_get('uv', a.ravel()); me.calc_loop_triangles(); T = np.array([t.loops[:] for t in me.loop_triangles if t.polygon_index < n]); used = np.unique(T); vi = np.array([l.vertex_index for l in me.loops]); key = np.unique(np.column_stack([vi, np.round(a, 4)]), axis=0, return_inverse=True)[1].ravel(); K = key[T]; r = np.concatenate([K[:, 0], K[:, 1]]); c = np.concatenate([K[:, 1], K[:, 2]]); m = key.max() + 1; lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(m, m)))[1][key]
        for g in np.unique(lab[used]): tris.append(a[T[lab[T[:, 0]] == g]]); home.append((o, used[lab[used] == g]))
    print('ISLANDS', len(tris)); k, spots = pack.pack(tris); area = 0; new = {}
    for (o, l), t, (turned, x, y) in zip(home, tris, spots):
        a = new.setdefault(o.name, np.empty((len(o.data.loops), 2), F)); q = np.empty((len(o.data.loops), 2), F); o.data.uv_layers[0].data.foreach_get('uv', q.ravel()); q = q[l]; q, t = [z[..., ::-1] * (1, -1) if turned else z for z in (q, t)]; a[l] = (q - t.reshape(-1, 2).min(0)) * k + (x, y)
    for o in act: o.data.uv_layers[0].data.foreach_set('uv', new[o.name].ravel())
    for o in act:
        n = o.get('rep'); uv = o.data.uv_layers[0].data; a = np.empty(len(uv) * 2, F); uv.foreach_get('uv', a)
        if n: l = o.data.polygons[n].loop_start if n < len(o.data.polygons) else len(uv); uv.foreach_set('uv', np.tile(a[:l * 2], len(uv) // l))
        a = a.reshape(-1, 2); t = 0
        for p in (o.data.polygons[:n] if n else o.data.polygons): q = a[p.loop_start:p.loop_start + p.loop_total]; t += abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2
        area += t; real = sum(p.area for p in (o.data.polygons[:n] if n else o.data.polygons))
        if o.name in ('Body', 'Mid', 'Small', 'Coast', 'BigEye_L', 'Tag', 'Photo', 'Baggage_Case', 'Granny'): print('DETAIL', o.name, round(sqrt(t / real) * PX), 'pixels per metre')
    for n, q in same.items(): a = np.empty(len(q.data.loops) * 2, F); q.data.uv_layers[0].data.foreach_get('uv', a); sized[n].data.uv_layers[0].data.foreach_set('uv', a)
    flat = []
    for o in act:
        a = np.empty((len(o.data.loops), 2), F); o.data.uv_layers[0].data.foreach_get('uv', a.ravel()); r = np.array([(p.area, abs(np.dot(a[p.loop_start:p.loop_start + p.loop_total, 0], np.roll(a[p.loop_start:p.loop_start + p.loop_total, 1], 1)) - np.dot(a[p.loop_start:p.loop_start + p.loop_total, 1], np.roll(a[p.loop_start:p.loop_start + p.loop_total, 0], 1))) / 2) for p in o.data.polygons]); q = r[:, 1] / np.maximum(r[:, 0], 1e-9); flat.append((float(r[q < .3 * np.quantile(q, .9), 0].sum() / r[:, 0].sum()), o.name))
    print('USED', round(float(area), 3), 'STRETCHED', [(n, round(k, 2)) for k, n in sorted(flat, reverse=True)[:8]])


OPEN_AO = ('leather', 'bind', 'lidskin', 'bag', 'shell', 'blue', 'dots', 'hood', 'teal2', 'g_coat', 'g_skin')
def finish_model(obs, path):
    for m in D.materials:
        if any(m.name.startswith('EB ' + k) for k in OPEN_AO) and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'AMBIENT_OCCLUSION': n.only_local = False
    layout(obs); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=path)


def bake(path, tag, name, px):
    bpy.ops.wm.open_mainfile(filepath=path); S = bpy.context.scene; obs = [o for o in S.objects if o.type == 'MESH']; device(S, {'color': 12, 'orm': 6, 'normal': 2}[tag]); size = px; im = D.images.new('%s-%s' % (name, tag), size, size, alpha=True); im.generated_color = (0, 0, 0, 0)
    if tag != 'color': im.colorspace_settings.name = 'Non-Color'
    for o in S.objects: o.select_set(o in obs)
    bpy.context.view_layer.objects.active = obs[0]
    for m in {m for o in obs for m in o.data.materials}:
        nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(nt.nodes[{'color': 'BAKE_COLOR', 'orm': 'BAKE_ORM', 'normal': 'BAKE_SHADE'}[tag]].outputs[0], out.inputs[0])
    # Every part is baked on its own, and Blender's margin would paint over the neighbours that are already there. So the edges are grown here, once, after all of them.
    bpy.ops.object.bake(type='NORMAL' if tag == 'normal' else 'EMIT', margin=0, use_clear=False); q = np.empty(size * size * 4, F); im.pixels.foreach_get(q); q = q.reshape(size, size, 4); full = q[..., 3] > .5; print('BAKED', tag, 'filled', round(float(full.mean()), 2))
    for _ in range(12):
        s, n = np.zeros((size, size, 3), F), np.zeros((size, size), F)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): m = np.roll(full, d, ax); s += np.roll(q[..., :3], d, ax) * m[..., None]; n += m
        new = ~full & (n > 0); q[new, :3] = s[new] / n[new][:, None]; full |= new
    q[~full, :3] = q[full, :3].mean(0); q[..., 3] = 1; im.pixels.foreach_set(q.ravel()); im.update(); im.filepath_raw = os.path.join(WORK, im.name + '.png'); im.file_format = 'PNG'; im.save()


def painted(name, title):
    m = D.materials.new(title); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; T = {}
    for i, k in enumerate(('color', 'orm', 'normal')):
        t = T[k] = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(WORK + '/%s-%s.png' % (name, k)); t.image.name = '%s-%s' % (name, k); t.image.pack(); t.image.filepath_raw = '//' + t.image.name + '.png'; t.location = (-900, 300 - 330 * i)
        if i: t.image.colorspace_settings.name = 'Non-Color'
    sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-500, -30); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-500, -360); L = nt.links.new; L(T['color'].outputs[0], p.inputs['Base Color']); L(T['orm'].outputs[0], sp.inputs[0]); L(sp.outputs[1], p.inputs['Roughness']); L(sp.outputs[2], p.inputs['Metallic']); L(T['normal'].outputs[0], nm.inputs[1]); L(nm.outputs[0], p.inputs['Normal']); return m


def dress(obs, m):
    for o in obs:
        o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); [o.data.color_attributes.remove(c) for c in list(o.data.color_attributes)]
    for o in list(D.objects):
        if o.name.startswith('PROJ_'): D.objects.remove(o)


def slim(o, tris):
    n = tri_count(o)
    if n > tris:
        m = o.modifiers.new('less', 'DECIMATE'); m.ratio = tris / n; m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.object.modifier_move_to_index(modifier='less', index=0); bpy.ops.object.modifier_apply(modifier='less')
    o.data.validate(); return o


def merged(name, obs, tris):
    c = []
    for o in obs: q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); c.append(q)
    o = join(name, c); [o.__delitem__(k) for k in list(o.keys())]; return slim(o, tris)


def tidy(o):
    bpy.context.view_layer.objects.active = o
    for q in bpy.context.view_layer.objects: q.select_set(q is o)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.object.vertex_group_limit_total(limit=3); bpy.ops.object.vertex_group_normalize_all(lock_active=False)


def POINTS_():
    """Where the towers' things sit: hat, foam, globe and shirt for the big one, the first three again for the middle one."""
    from moves import B_, M_
    return (('Point_Hat', 'big_lid', B_.LID @ V((-2.9, -.2, 12.15))), ('Point_Foam', 'big_lid', B_.LID @ V((0, 0, 12.1))), ('Point_Globe', 'big_arm3_L', B_.S3 + V((.0, -.6, -.7))), ('Point_Shirt', 'big_body', V((0, -2.85, 3.2))), ('Mid_Point_Hat', 'mid_lid', M_.LID @ V((-1.5, -.2, 7.45))), ('Mid_Point_Foam', 'mid_lid', M_.LID @ V((0, -.4, 7.4))), ('Mid_Point_Globe', 'mid_body', V((0, .45, 6.5))), ('Mid_Point_Shirt', 'mid_body', V((0, -2.0, 2.4))))


LODS = {'big': (45000, 18000, 5500), 'middle': (38000, 15000, 4800), 'small': (24000, 10000, 3200)}
if __name__ == '__main__':
    step = sys.argv[1]; T0 = time.time()
    if step == 'model':
        import big, middle, small, props; reset(); P = nice(1); big.paints(P); middle.paints(P); small.paints(P); props.paint(P); obs = []
        for n, mod in (('big', big), ('middle', middle), ('small', small)):
            before = set(D.objects)
            main = mod.make(P); hurt = mod.damage(P); extra = small.ending(P) if n == 'small' else props.cargo(P) if n == 'big' else []
            for o in main: o['set'] = n + ':main'
            for o in hurt: o['set'] = n + ':hurt'
            for o in extra: o['set'] = n + ':extra'
            new = [o for o in D.objects if o not in before]; obs += main + hurt + extra
            for o in new: o.location.x += SETS[n][1]
        bpy.context.view_layer.update()
        finish_model(obs, WORK + '/model.blend'); print('MODEL', sum(tri_count(o) for o in obs))
    if step == 'relayout':
        bpy.ops.wm.open_mainfile(filepath=WORK + '/model.blend'); layout([o for o in bpy.context.scene.objects if o.type == 'MESH']); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/model.blend')
    if step == 'bake': bake(WORK + '/model.blend', sys.argv[2], NAME, PX)
    if step == 'rig':
        import moves; bpy.ops.wm.open_mainfile(filepath=WORK + '/model.blend'); S = bpy.context.scene; S.render.fps = 30; S.unit_settings.system = 'METRIC'; obs = [o for o in S.objects if o.type == 'MESH']; dress(obs, painted(NAME, 'excess-baggage | atlas'))
        for o in obs: o.location.x -= SETS[o['set'].split(':')[0]][1]
        bpy.context.view_layer.update(); obs = expand(obs); out = []; pick = lambda s, lod=0, f=lambda o: True: [o for o in obs if o['set'] == s and o.get('lod', 9) >= lod and f(o)]
        for n, code in (('big', 'S0_Big'), ('middle', 'S1_Middle'), ('small', 'S23_Small')):
            for l in range(3): out.append(merged('EB_%s_LOD%d' % (code, l), pick(n + ':main', l), LODS[n][l]))
        for l, k in enumerate((1, .5, .25)):
            for n, code in (('big', 'D1_S0_Big'), ('middle', 'D1_S1_Middle'), ('small', 'D1_S2_Small')): q = pick(n + ':hurt'); out.append(merged('EB_%s_LOD%d' % (code, l), q, int(sum(map(tri_count, q)) * k)))
            q = pick('small:extra'); out.append(merged('EB_S3_Ending_LOD%d' % l, q, int(sum(map(tri_count, q)) * k))); q = pick('big:extra', 0, lambda o: 'Cargo' in o.name); out.append(merged('EB_S01_Cargo_LOD%d' % l, q, (620, 420, 200)[l])); q = pick('big:extra', 0, lambda o: 'Sock' in o.name); out.append(merged('EB_S0_Socks_LOD%d' % l, q, (900, 500, 250)[l]))
        for o in obs: D.objects.remove(o, do_unlink=True)
        for o in out: tidy(o); o['damage_steps'] = o.name.split('_S')[1].split('_')[0]; bad = {g.name for g in o.vertex_groups} - set(moves.BONES); assert not bad, (o.name, bad)
        A = rig('EB_Rig', moves.BONES, out); moves.build(A); A['forward'] = '-Y'; A['scale'] = '1 unit = 1 m'
        def point(n, bone, p): e = D.objects.new(n, None); S.collection.objects.link(e); e.empty_display_size = .5; e.parent = A; e.parent_type = 'BONE'; e.parent_bone = bone; bpy.context.view_layer.update(); e.matrix_world = Matrix.Translation(V(p))
        for q in POINTS_(): point(*q)
        c = D.collections.new(NAME); S.collection.children.link(c)
        for o in list(S.objects):
            for q in list(o.users_collection): q.objects.unlink(o)
            c.objects.link(o)
        anim.use(A, 'Walk', 1); S.frame_start, S.frame_end = 1, 48
        for o in out: v = o.name.startswith('EB_S') and '0' in o['damage_steps'] and o.name.endswith('LOD0'); o.hide_render = not v; o.hide_set(not v)
        D.orphans_purge(do_recursive=True); S.name = NAME; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, NAME + '.blend'), compress=True)
        for o in out: print(o.name, tri_count(o))
    if step == 'props':
        import big, middle, small, props, granny; reset(); P = nice(1); [q.paints(P) for q in (big, middle, small)]; props.paint(P); props.granny_paint(P); obs = [props.tower_case(P), props.flying(P, 'Baggage_Flying', (0, 0, 0), {}), props.sockball(P, 'Baggage_Sock', (0, 0, 0), .27, {}), props.ramp(P, 'Baggage_Shell_Big', 9, 9.5, 2.5, P['leather'], (P['navy'], P['bind']), P['gold']), props.ramp(P, 'Baggage_Shell_Middle', 6, 6.4, 1.7, P['blue'], (P['yellow'], P['navy']), P['navy']), props.granny(P), granny.leash(P)]
        for i, (o, k) in enumerate(zip(obs, (1, 1.6, 1.8, 1, 1, 3.2, .5))): o['texel'] = k; o.location.x = 14 * i
        bpy.context.view_layer.update(); finish_model(obs, WORK + '/props.blend')
        for o in obs: print(o.name, tri_count(o), [round(x, 2) for x in o.dimensions])
    if step == 'bakeprops': bake(WORK + '/props.blend', sys.argv[2], 'baggage-props', 1024)
    if step == 'rigprops':
        import granny; bpy.ops.wm.open_mainfile(filepath=WORK + '/props.blend'); S = bpy.context.scene; S.render.fps = 30; S.unit_settings.system = 'METRIC'; obs = [o for o in S.objects if o.type == 'MESH']; dress(obs, painted('baggage-props', 'baggage-props | atlas'))
        for o in obs: o.location = (0, 0, 0); [o.__delitem__(k) for k in list(o.keys())]
        hers = [o for o in obs if o.name.startswith('Granny')]; [tidy(o) for o in hers]; A = rig('Granny_Rig', granny.G, hers); granny.build(A); anim.use(A, 'Granny_Wave', 1); S.frame_start, S.frame_end = 1, 60; S.name = 'baggage-props'
        for o in [o for o in D.objects if o.type == 'EMPTY']: D.objects.remove(o)
        D.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'baggage-props.blend'), compress=True)
    print('T', step, round(time.time() - T0, 1))
