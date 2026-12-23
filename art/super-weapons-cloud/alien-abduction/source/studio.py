"""Large pictures of each piece on its own, on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''        # LOD=1 or 2 shows the lighter versions
FROM = os.getenv('FROM') or os.path.dirname(HERE)             # another folder with the .blend files, to compare versions
WANT = [a for a in sys.argv[1:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
exec(open(HERE + '/kit.py', encoding='utf8').read())

# name: file, meshes, clip, frame, azimuth, height, target (None: middle of the piece), size of the view in metres (None: all of it), width : height
VIEWS = {
    'mothership': ('alien-abduction', ('Mothership_Mesh', 'Mothership_Beam'), 'Mothership_Loop', 1, 16, 5, None, None, 1),
    'mothership-back': ('alien-abduction', ('Mothership_Mesh', 'Mothership_Beam'), 'Mothership_Loop', 26, 158, 9, None, None, 1),
    'mum': ('alien-abduction', ('Mothership_Mesh',), 'Mothership_Loop', 37, 10, 2, (.35, 0, 12.05), 8.6, 1),
    'nozzle': ('alien-abduction', ('Mothership_Mesh', 'Mothership_Beam'), 'Mothership_Loop', 1, 24, -13, (0, 0, 6.2), 11.5, 1),
    'caught': ('alien-abduction', ('Mothership_Mesh', 'Mothership_Beam'), 'Mothership_Loop', 5, 16, 6, (0, 0, 3.6), 13.5, 1.3),       # with a surfer at each catch bone
    'caught-close': ('alien-abduction', ('Mothership_Mesh', 'Mothership_Beam'), 'Mothership_Loop', 5, 16, 3, (2.0, .6, 4.25), 5.6, 1.3),
    'mumphone': ('alien-abduction', ('MumPhone_Mesh',), 'MumPhone_Idle', 12, 160, 11, None, None, 1),
    'mumphone-call': ('alien-abduction', ('MumPhone_Mesh',), 'MumPhone_Call', 11, 200, 9, None, None, 1),
    'surfer': ('surfer-abducted', ('Kip',), 'Surfer_Abducted', 6, 62, 8, None, None, 1),
}


LOOKS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')


def passengers(rig, f):
    """One surfer at each catch bone, attached the way the game does it. Gives his mesh in the world."""
    with bpy.data.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (x, y): y.objects = [n for n in x.objects if n.startswith('surfer-') and n.endswith('_LOD0')]
    crowd = {o.name.split('-')[1].split('_')[0]: o for o in y.objects}
    with bpy.data.libraries.load(FROM + '/surfer-abducted.blend') as (x, y): y.actions = ['Surfer_Abducted']
    clip_ = y.actions[0]; S_ = bpy.context.scene; out = []
    for i in range(8):
        o = crowd[LOOKS[i % 6]]; a = o.find_armature()
        for q in (o, a):
            if q.name not in S_.collection.objects: S_.collection.objects.link(q)
        a.animation_data_create(); a.animation_data.use_nla = False; a.animation_data.action = clip_; a.animation_data.action_slot = clip_.slots[0]
        S_.frame_set(1 + (f + 5 * i) % 24); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
        import bmesh
        g = o.vertex_groups['board'].index; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in o.data.vertices if any(w.group == g and w.weight > .5 for w in v.groups)], context='VERTS'); bm.to_mesh(me); bm.free(); out.append(me)
    for o in crowd.values(): o.hide_render = True
    S_.frame_set(f); bpy.context.view_layer.update()
    for i, me in enumerate(out):
        k = bpy.data.objects.new('caught', me); S_.collection.objects.link(k); b_ = rig.pose.bones['catch_%d' % (i + 1)]; k.matrix_world = rig.matrix_world @ b_.matrix @ b_.bone.matrix_local.inverted() @ Matrix.Translation(b_.bone.head_local + Z * .5)


def studio():
    s = bpy.context.scene
    g = bpy.data.meshes.new('floor'); n = 24; R_ = 60.
    # floor and wall in one sweep, so there is no horizon
    prof = [(-R_ * 2, 0)] + [(R_ + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(R_ + 30, 260)]
    g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '64')); s.cycles.use_denoising = True; s.cycles.max_bounces = 6
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    return o


def soft(target, size, az, el, energy, colour, width):
    v = P(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for name in WANT or VIEWS:
    file, meshes, action, frame_, az, el, target, view, aspect = VIEWS[name]; frame_ = int(os.getenv('FRAME', frame_)); az = float(os.getenv('AZ', az)); el = float(os.getenv('EL', el)); meshes = tuple(m.replace('_Mesh', '') + LOD for m in meshes) if LOD else meshes
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30
    with bpy.data.libraries.load(FROM + '/%s.blend' % file) as (x, y): y.objects = [n for n in x.objects if n not in ('Key', 'Rim')]
    for o in y.objects: s.collection.objects.link(o)
    O = {o.name: o for o in y.objects}
    for o in y.objects:
        if o.type == 'MESH': o.hide_render = o.name not in meshes
        if o.parent is None: o.location = (0, 0, 0)
    rig = O[meshes[0]].find_armature()
    for t in rig.animation_data.nla_tracks: t.mute = t.name != action
    s.frame_set(frame_); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for n in meshes: e = O[n].evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.to_mesh().vertices]
    if name.startswith('caught'): passengers(rig, frame_)
    v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
    if target is None:
        a = [p.dot(right) for p in pts]; b_ = [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts); target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b_) + max(b_)) / 2 - mid.dot(up)); view = max(max(a) - min(a), max(b_) - min(b_)) * 1.07
    target = V(target); floor = studio(); floor.rotation_euler.z = radians(az); floor.location.z = min(0, min(p.z for p in pts)) - .002 * view
    big = view * 1.3
    soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01
    cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler(); s.render.resolution_x, s.render.resolution_y = PX, int(PX / aspect); s.render.resolution_percentage = 100
    floor.scale = (max(.05, view / 18),) * 3
    os.makedirs(ROOT + '/work', exist_ok=True); s.render.filepath = ROOT + '/work/studio-%s%s.png' % (name, LOD.lower()); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
