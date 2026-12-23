"""Large pictures of the pieces on a plain background: python closeups.py nest-egg|bubble-wrap [name ...] [px] [samples] -> <evolution>/work/<name>.png
The scenes are in source/closeup_views.py of each evolution: name -> (pieces, azimuth, height of the camera, width : height, room around it, frame it on)
"""
import os, sys, time
D_ = os.path.dirname(os.path.abspath(__file__)); SET = sys.argv[1]; EVO = os.path.normpath(os.path.join(D_, '..', '..', SET)); N = [int(a) for a in sys.argv[2:] if a.isdigit()]; WANT = [a for a in sys.argv[2:] if not a.isdigit()]; PX = N[0] if N else 700; SPP = N[1] if len(N) > 1 else 12
exec(open(D_ + '/kit.py', encoding='utf8').read()); D = bpy.data; T0 = time.time(); os.makedirs(EVO + '/work', exist_ok=True); FILES = {}
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 24; LAB = D.scenes.new('lab')
def lib(f, cols=None):
    if f not in FILES:
        with D.libraries.load(os.path.join(ART, f)) as (x, y):
            if cols: y.collections = cols
            else: y.objects = x.objects
        c = D.collections.new('lib'); LAB.collection.children.link(c)
        if cols: [c.children.link(k) for k in y.collections]
        obs = [o for k in y.collections for o in k.all_objects] if cols else [o for o in y.objects if o]
        if not cols:
            [c.objects.link(o) for o in obs]
            for o in obs:
                if o.parent is None and o.type == 'EMPTY': o.location = (0, 0, 0)
        FILES[f] = {o.name.split('.')[0]: o for o in obs}
    return FILES[f]
def still(f, mesh, clip_=None, frame_=1, act=None):
    # a frozen copy, relative to the root of its piece
    L = lib(f); o = L[mesh]; a = o.find_armature(); r = a or o
    if a and a.animation_data:
        a.animation_data.action = None
        for t in a.animation_data.nla_tracks: t.mute = t.name != clip_
        if act: a.animation_data.use_nla = False; a.animation_data.action = act; a.animation_data.action_slot = act.slots[0]
    LAB.frame_set(frame_); dg = LAB.view_layers[0].depsgraph; dg.update(); me = D.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    while r.parent: r = r.parent
    me.transform((r.matrix_world.inverted() if r.type != 'MESH' else I4) @ o.matrix_world); return me
def buggy(M=I4):
    obs = [o for o in lib('hero-buggy/buggy.blend', ['HERO BUGGY']).values() if o.type == 'MESH' and not o.hide_render]; LAB.frame_set(2); LAB.frame_set(1); dg = LAB.view_layers[0].depsgraph; R_ = []
    for o in obs: me = D.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.evaluated_get(dg).matrix_world); R_.append((me, M))
    f = 'drivers/nana-nitro/nana-nitro.blend'; L = lib(f)
    if 'nana' not in D.actions:
        with D.libraries.load(os.path.join(ART, f)) as (x, y): y.actions = [n for n in x.actions if 'Seated' in n][:1]
        y.actions[0].name = 'nana'
    return R_ + [(still(f, n, act=D.actions['nana']), M) for n, o in L.items() if o.type == 'MESH' and not o.hide_render and '_LOD' not in n]
def surfer(look, clip_, frame_, M, f='evolutions/bubble-wrap/surfer-boing.blend'):
    k = 'act ' + clip_
    if k not in D.actions:
        with D.libraries.load(os.path.join(ART, f)) as (x, y): y.actions = [n for n in x.actions if n.startswith(clip_)][:1]
        y.actions[0].name = k
    c = 'surfers/crowd/surfer-crowd.blend'; o = lib(c)['surfer-%s_LOD0' % look]; me = still(c, 'surfer-%s_LOD0' % look, frame_=frame_, act=D.actions[k]); g = o.vertex_groups['board'].index; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in o.data.vertices if any(w.group == g and w.weight > .5 for w in v.groups)], context='VERTS'); bm.to_mesh(me); bm.free(); return (me, M)
VIEWS = {}; exec(open(EVO + '/source/closeup_views.py', encoding='utf8').read())
for name in WANT or VIEWS:
    pieces, az, el, aspect, pad, focus = VIEWS[name]; obs = []
    for me, M in pieces(): o = D.objects.new('piece', me); S.collection.objects.link(o); o.matrix_world = M; obs.append(o)
    P_ = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]; F_ = [p for p in P_ if (focus is None and p.z > -.02) or (focus and focus(p))]; v = P(az, el); q = v.to_track_quat('Z', 'Y').to_matrix(); Q = [q.transposed() @ p for p in F_]; lo = [min(p[i] for p in Q) for i in range(3)]; hi = [max(p[i] for p in Q) for i in range(3)]
    size = max(hi[0] - lo[0], (hi[1] - lo[1]) * aspect) * pad; mid = q @ V([(a + b_) / 2 for a, b_ in zip(lo, hi)]); extra = []
    # one curved sheet of paper and three soft lamps that grow with the picture
    k = max(size, max((p - mid).length for p in P_) * 1.2); prof = [(-9 * k, 0), (2.0 * k, 0)] + [(2.0 * k + 2 * k * sin(pi / 2 * i / 12), 2 * k * (1 - cos(pi / 2 * i / 12))) for i in range(1, 13)] + [(4 * k, 16 * k)]; back = V((-sin(radians(az)), cos(radians(az)), 0)); side = V((cos(radians(az)), sin(radians(az)), 0)); ground = V((mid.x, mid.y, -.002))
    me = D.meshes.new('paper'); me.from_pydata([ground + back * d + side * w + Z * h for d, h in prof for w in (-16 * k, 16 * k)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); m = D.materials.new('paper'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.36, .47, .53, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(m); extra.append(D.objects.new('paper', me))
    for sd, h, d, w, e, c in ((-1.5, 2.0, 1.7, 1.5, 62, (1, .95, .87)), (1.9, .9, 1.4, 1.8, 20, (.80, .90, 1)), (.9, 2.0, -1.7, 1.2, 46, (.92, .97, 1))): l = D.lights.new('lamp', 'AREA'); l.size = w * k; l.energy = e * k * k; l.color = c; o = D.objects.new('lamp', l); extra.append(o); o.location = mid + side * sd * k - back * d * k + Z * h * k; o.rotation_euler = (mid - o.location).to_track_quat('-Z', 'Y').to_euler()
    S.world = D.worlds.new('w'); S.world.use_nodes = True; w = S.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.75, .86, 1, 1); w.inputs[1].default_value = .55
    cam = D.objects.new('c', D.cameras.new('c')); extra.append(cam); [S.collection.objects.link(o) for o in extra]; S.camera = cam; cam.data.lens = 85; cam.data.clip_end = 4000; cam.data.clip_start = .01; cam.rotation_euler = q.to_euler(); cam.location = mid + v * (size / min(1, aspect) * 85 / 36 + (hi[2] - lo[2]) * .35)
    S.render.resolution_x, S.render.resolution_y = PX, int(PX / aspect); S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .04; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.transparent_max_bounces = 40; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .4
    S.render.image_settings.file_format = 'PNG'; S.render.filepath = EVO + '/work/%s.png' % name; bpy.ops.render.render(write_still=True, scene=S.name); print('OUT', name, '%.0f s' % (time.time() - T0), flush=True); [D.objects.remove(o) for o in obs + extra]
