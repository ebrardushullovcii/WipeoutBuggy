"""Large pictures of each piece on its own, on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png    SPP sets the samples."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WANT = [a for a in sys.argv[1:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/views.py', encoding='utf8').read())       # VIEWS and what stands in each picture
_loaded = {}


def objects_of(path):
    """Everything in a finished .blend, with the pieces at zero."""
    if path not in _loaded:
        with bpy.data.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if n not in ('Key', 'Rim')]
        for o in y.objects:
            bpy.context.scene.collection.objects.link(o); o.hide_render = True
            if o.parent is None: o.location = (0, 0, 0)
        _loaded[path] = {o.name.split('.')[0]: o for o in y.objects}
    return _loaded[path]


def show(path, mesh, clip_=None, frame_=1, M=I4):
    """A frozen copy of one mesh in one frame of a clip."""
    o = objects_of(path)[mesh]; a = o.find_armature(); s = bpy.context.scene
    if a and clip_:
        for t in a.animation_data.nla_tracks: t.mute = t.name != clip_
    s.frame_set(frame_); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    if a:                       # measured from the root of the piece. A piece without bones has its own origin
        r = a
        while r.parent: r = r.parent
        me.transform(r.matrix_world.inverted() @ o.matrix_world)
    c = bpy.data.objects.new(mesh + ' picture', me); s.collection.objects.link(c); c.matrix_world = M; return c


def surfer(action, frame_, look, M):
    """One of the six looks in a clip of this folder, or running with his board."""
    crowd = objects_of(ART + '/surfers/crowd/surfer-crowd.blend'); s = bpy.context.scene
    name = next(f for f in os.listdir(HOME) if f.startswith('surfer-') and f.endswith('.blend'))
    if not any(a.name.startswith('Surfer_') for a in bpy.data.actions):
        with bpy.data.libraries.load(HOME + '/' + name) as (x, y): y.actions = [n for n in x.actions if n.startswith('Surfer_')]
    act = next(a for a in bpy.data.actions if a.name.split('.')[0] == action); rig, o = crowd['surfer-crowd'], crowd['surfer-%s_LOD0' % look]
    rig.animation_data_create(); rig.animation_data.use_nla = False; rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
    for p in rig.pose.bones: p.matrix_basis = I4.copy()
    s.frame_set(1 + (frame_ - 1) % (int(act.frame_range[1]) - 1)); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
    if action.startswith('Surfer_'):
        g = o.vertex_groups['board'].index; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in o.data.vertices if any(w.group == g and w.weight > .5 for w in v.groups)], context='VERTS'); bm.to_mesh(me); bm.free()
    c = bpy.data.objects.new('surfer picture', me); s.collection.objects.link(c); c.matrix_world = M; return c


def label(text, at, size, az):
    """Bold letters that stand on the floor and face the camera."""
    c = bpy.data.curves.new('label', 'FONT'); c.body = text; c.size = size; c.extrude = size * .06; c.align_x = 'CENTER'; c.font = bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf', check_existing=True)
    m = bpy.data.materials.new('label'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.012, .03, .07, 1); c.materials.append(m)
    o = bpy.data.objects.new('label', c); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = (radians(62), 0, radians(az)); return o


def soft(target, size, az, el, energy, colour, width):
    v = P(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def room(az, low, k):
    """Floor and wall in one sweep, so there's no horizon."""
    s = bpy.context.scene; n = 24
    prof = [(-120, 0)] + [(60 + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * i / n for i in range(n + 1)]] + [(90, 260)]
    g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o); o.rotation_euler.z = radians(az); o.location.z = low; o.scale = (k,) * 3
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.36, .50, .56, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '48')); s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .22


for name in WANT or VIEWS:
    build, az, el, target, view, aspect = VIEWS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True); _loaded.clear(); s = bpy.context.scene; s.render.fps = 30
    obs = build(); bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
    if target is None:
        a = [p.dot(right) for p in pts]; b_ = [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts)
        target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b_) + max(b_)) / 2 - mid.dot(up)); view = max(max(a) - min(a), (max(b_) - min(b_)) * aspect) * 1.17
    target = V(target); room(az, min(0, min(p.z for p in pts)) - .002, max(.05, view / 18))
    big = view * 1.3 / max(1, aspect ** .5)
    soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01
    cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler(); s.render.resolution_x, s.render.resolution_y = PX, int(PX / aspect); s.render.resolution_percentage = 100
    os.makedirs(ROOT + '/work', exist_ok=True); s.render.filepath = ROOT + '/work/studio-%s.png' % name; bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
