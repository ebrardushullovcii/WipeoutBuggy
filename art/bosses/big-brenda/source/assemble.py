"""python assemble.py bake            sculpts everything, paints one picture for all of it and makes the lighter versions, into work/baked.blend
python assemble.py rig [quick]     bones, clips, big-brenda.blend and .glb (quick: only into work/, for looking at moves)"""
from base import *
import brenda as B
T0 = time.time(); NAME = 'big-brenda'
TEXEL = {'Eye': 1.5, 'Keith_Head': 1.7, 'Keith': 1.25, 'TPL': 1.25, 'Head': 1.25, 'Beak': 1.1, 'Lid': .9, 'Sash': 1.1, 'Rosette': 1.4, 'S012_Body': .62, 'S3_Body': .7, 'Wing_': .25, 'Vest': .75, 'Stubble': .4, 'Leg_': .7, 'Egg': .7, 'Hairs': .7}


def thin(o, k):
    """Fewer triangles before the texture is made."""
    if tri_count(o) < 300: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = k; bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.object.modifier_apply(modifier='d')


def tpl_uv(t):
    """Where each point of a feather sits in the picture, once for its good side and once for underneath."""
    me = t.data; uv = me.uv_layers[0].data; top, low = {}, {}
    for p in me.polygons:
        for l, v in zip(p.loop_indices, p.vertices): (top if p.index < 16 else low)[v] = tuple(uv[l].uv)
    return top, low


def feathers(o, T, mat, lod):
    """The finished feathers in three finenesses. They all share the picture of their template."""
    me = o.data; c = coords(o); nv = len(T[0].data.vertices); maps = [tpl_uv(t) for t in T]; tp = list(o['tpl']); ids = lambda r, k: r * 5 + k
    if lod == 0: pat = None
    elif lod == 1: pat = [[(ids(a, x), ids(a, y), ids(b, y), ids(b, x)) for a, b in ((0, 2), (2, 4)) for x, y in ((0, 2), (2, 4))], [(ids(a, 0), ids(b, 0), ids(b, 4), ids(a, 4)) for a, b in ((0, 2), (2, 4))]]
    else: pat = [[(ids(a, 0), ids(a, 4), ids(b, 4), ids(b, 0)) for a, b in ((0, 2), (2, 4))], []]
    name = o.name + '_LOD%d' % lod; uv = []; f = []
    if lod == 0: keep = np.arange(len(c)); fs = [(tuple(p.vertices), p.index < 16) for p in T[0].data.polygons]
    else:
        use = sorted({i for q in pat for g in q for i in g}); keep = np.concatenate([np.array(use) + k * nv for k in range(len(tp))]); new = {v: i for i, v in enumerate(use)}; fs = [(g, True) for g in pat[0]] + [(g, False) for g in pat[1]]
    n1 = nv if lod == 0 else len(use)
    for k, t in enumerate(tp):
        top, low = maps[t]
        for g, up in fs: f.append(tuple((i if lod == 0 else new[i]) + k * n1 for i in g)); uv += [(top if up else low)[i] for i in g]
    m = D.meshes.new(name); m.from_pydata(c[keep], [], f); m.update(); m.uv_layers.new(name='UV').data.foreach_set('uv', np.array(uv, F).ravel()); m.materials.append(mat); m.shade_smooth(); q = D.objects.new(name, m); bpy.context.scene.collection.objects.link(q)
    if tuple(m.polygons[0].normal) and V(m.polygons[0].normal).dot(V(me.polygons[0].normal)) < 0: m.flip_normals()
    W = {g.index: g.name for g in o.vertex_groups}; back = {int(v): i for i, v in enumerate(keep)}; G = {}
    for v in me.vertices:
        if v.index in back:
            for g in v.groups: G.setdefault(W[g.group], np.zeros(len(keep)))[back[v.index]] = g.weight
    return put(q, G)


def bake():
    reset(); M, T, obs = B.make(); fe = [o for o in obs if 'Feathers' in o.name]; ob = [o for o in obs if o not in fe]
    for o in ob:
        if not any(k in o.name for k in ('Eye', 'Sash', 'Rosette', 'Stubble', 'Egg')): thin(o, .77)
    for o in ob + T:
        for k, v in TEXEL.items():
            if k in o.name: o['texel'] = v; break
    for c in D.objects:
        for a in getattr(c.data, 'color_attributes', []): c.data.color_attributes.active_color = a
    mat = kit.bake_atlas(NAME, ob + T, int(ARGS[1]) if len(ARGS) > 1 else 4096, 3); im = next(i for i in D.images if i.name.endswith('_color'))
    if im.size[0] > 2048: im.scale(2048, 2048); im.filepath_raw = os.path.join(kit.MAPS, NAME + '_color.png'); im.save(); im.pack()
    print('T baked', round(time.time() - T0), flush=True); groups = {}
    for o in ob:
        code = o.name.split('_')[1]; big = tri_count(o)
        for lod, k in ((0, 1), (1, .4), (2, .125)):
            if lod == 2 and any(q in o.name for q in ('Stubble', 'Plaster', 'Earring', 'Lash')) and 'Lid' not in o.name: continue
            if lod and 'Sash' in o.name: k = (.7, .4)[lod - 1]      # the letters on it have to stay straight
            groups.setdefault((code, lod), []).append(lighter(o, o.name + '_LOD%d' % lod, max(8, int(big * k)) if lod else big + 1))
    for o in fe:
        for lod in range(3): groups.setdefault((o.name.split('_')[1], lod), []).append(feathers(o, T, mat, lod))
    for o in ob + fe + T: D.objects.remove(o)
    out = []
    for (code, lod), l in sorted(groups.items()):
        for o in l:
            for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
            bpy.context.view_layer.objects.active = o
        out.append(join('BB_%s_Brenda_LOD%d' % (code, lod), l))
    D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/baked.blend')
    for lod in range(3): print('LOD', lod, [sum(tri_count(o) for o in out if str(k) in o.name.split('_')[1] and o.name.endswith(str(lod))) for k in range(4)], [len(o.data.materials) for o in out][:3])


POINTS = dict(Point_Hat=('comb', (0, -3.95, 12.05)), Point_Foam=('head', (0, -4.0, 12.1)), Point_Globe=('root', (0, -1.7, 0)), Point_Shirt=('body', (0, -4.35, 6.2)))


def make_rig(quick):
    import moves as MV, anim
    src = WORK + '/baked.blend'
    bpy.ops.wm.open_mainfile(filepath=src); obs = [o for o in D.objects if o.name.startswith('BB_S')]
    if quick:
        for o in [o for o in obs if not o.name.endswith('LOD0')]: D.objects.remove(o)
        obs = [o for o in D.objects if o.name.startswith('BB_S')]
    for o in obs: put_known(o)
    for o in obs: three_bones(o)
    for i in D.images:
        if i.size[0] > 2048: i.scale(2048, 2048); i.pack()
    bpy.context.view_layer.update()
    arm = rig('BB_Rig', B.BONES, obs); s = bpy.context.scene; s.render.fps = 30; s.unit_settings.system = 'METRIC'; s.frame_start, s.frame_end = 1, 41
    MV.clips(arm, ARGS[2].split(',') if len(ARGS) > 2 else None); c = D.collections.new(NAME); s.collection.children.link(c); pts = []
    for n, (b, p) in POINTS.items():
        e = D.objects.new(n, None); s.collection.objects.link(e); e.empty_display_size = .4; e.parent = arm; e.parent_type = 'BONE'; e.parent_bone = b; bpy.context.view_layer.update(); e.matrix_world = Matrix.Translation(p); pts.append(e)
    for o in [arm] + obs + pts:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o); o.pop('texel', None); o.pop('tpl', None)
        if o in obs: o['damage_steps'] = o.name.split('_')[1][1:]
    arm['forward'] = '-Y'; arm['scale'] = '1 unit = 1 m'
    if not quick: D.orphans_purge(do_recursive=True); export(os.path.join(ROOT, NAME + '.glb'), [arm] + obs + pts)
    for pb in arm.pose.bones: pb.matrix_basis = Matrix()
    if 'Walk' in [t.name for t in arm.animation_data.nla_tracks]: anim.use(arm, 'Walk', 1)
    for o in obs: v = '0' in o.name.split('_')[1] and o.name.endswith('LOD0'); o.hide_render = not v; o.hide_set(not v)
    bpy.ops.wm.save_as_mainfile(filepath=WORK + '/quick.blend' if quick else os.path.join(ROOT, NAME + '.blend'), compress=not quick)


def three_bones(o):
    """Merging points for the far models can leave more than three bones on one. Keeps the strongest three."""
    G = {g.index: g for g in o.vertex_groups}
    for v in o.data.vertices:
        w = sorted(((g.weight, g.group) for g in v.groups), reverse=True); t = sum(a for a, _ in w[:3])
        if len(w) > 3 or abs(t - 1) > 1e-4:
            for a, g in w[3:]: G[g].remove([v.index])
            for a, g in w[:3]: G[g].add([v.index], a / t, 'REPLACE')


def put_known(o):
    for g in o.vertex_groups: assert g.name in B.BONES, (o.name, g.name)


if __name__ == '__main__':
    if ARGS[0] == 'bake': bake()
    else: B.bones(); make_rig('quick' in ARGS)
print('T', round(time.time() - T0, 1))
