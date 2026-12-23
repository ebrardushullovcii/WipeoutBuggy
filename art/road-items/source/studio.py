"""Large pictures of each piece on its own, on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png

LOD=1 or 2 shows the lighter versions. SPP sets the samples.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''
WANT = [a for a in sys.argv[1:] if not a.isdigit()]
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
BAGS, GRAN = 'nanas-handbag', 'grandpas-nap'
MAN = ('Grandpa_Mesh', 'Grandpa_Chair', 'Grandpa_Parasol', 'Grandpa_Paper')

# name: file, meshes, clip, frame, azimuth, height, target (None: middle of the piece), size of the view in metres (None: all of it)
VIEWS = {
    'handbag': (BAGS, ('HandbagBig_Mesh',), 'HandbagBig_Idle', 1, 24, 10, None, None),
    'handbag-burst': (BAGS, ('HandbagBig_Mesh', 'HandbagBig_Stuff', 'HandbagSmall_Mesh'), 'HandbagBig_Burst', 18, 14, 24, None, None),
    'handbag-small': (BAGS, ('HandbagSmall_Mesh',), 'HandbagSmall_Idle', 1, -22, 10, None, None),
    'purse': (BAGS, ('Purse_Mesh',), 'Purse_Idle', 1, 20, 9, None, None),
    'teeth': (BAGS, ('Teeth_Mesh',), 'Teeth_Chatter', 3, 30, 6, None, None),
    'grandpa': (GRAN, MAN + ('Grandpa_Zzz',), 'Grandpa_Sleep', 62, 24, 10, None, None),
    'grandpa-back': (GRAN, MAN, 'Grandpa_Sleep', 62, 158, 12, None, None),
    'grandpa-face': (GRAN, MAN, 'Grandpa_Sleep', 38, 14, 4, (0, .35, 2.75), 3.0),
    'grandpa-wake': (GRAN, MAN, 'Grandpa_Wake', 11, 22, 8, None, None),
    'grandpa-shout': (GRAN, MAN + ('Grandpa_Shout',), 'Grandpa_Shout', 25, 12, 8, (.3, .6, 3.9), 9.4),
    'grandpa-shout-face': (GRAN, MAN, 'Grandpa_Shout', 25, 16, 3, (0, 0, 2.9), 3.6),
    'grandpa-stomp': (GRAN, MAN + ('Grandpa_Grumble',), 'Grandpa_Stomp', 7, 34, 8, None, None),
}


def studio():
    """Floor and wall in one sweep, so there is no horizon."""
    s = bpy.context.scene
    g = bpy.data.meshes.new('floor'); n = 24; R_ = 60.
    prof = [(-R_ * 2, 0)] + [(R_ + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(R_ + 30, 260)]
    g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '64')); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 6
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    return o


def soft(target, size, az, el, energy, colour, width):
    v = P(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def light(target, big, az):
    soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)


# ---- end of helpers
for name in WANT or VIEWS:
    file, meshes, action, frame_, az, el, target, view = VIEWS[name]
    meshes = tuple(m.replace('_Mesh', '') + LOD for m in meshes) if LOD else meshes
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30
    with bpy.data.libraries.load(ROOT + '/%s.blend' % file) as (x, y): y.objects = [n for n in x.objects if n not in ('Key', 'Rim')]
    for o in y.objects: s.collection.objects.link(o)
    O = {o.name: o for o in y.objects}
    for o in y.objects:
        if o.type == 'MESH': o.hide_render = o.name not in meshes
        if o.parent is None: o.location = (0, 0, 0)
    for m in meshes:
        rig = O[m].find_armature()
        # the piece that jumps out of another one is shown a few frames into its own clip
        own = action if any(t.name == action for t in rig.animation_data.nla_tracks) else next(t.name for t in rig.animation_data.nla_tracks if 'PopOut' in t.name)
        for t in rig.animation_data.nla_tracks: t.mute = t.name != own
        if own != action:
            for t in rig.animation_data.nla_tracks: t.strips[0].frame_start_ui += 8
    s.frame_set(frame_); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for n in meshes: e = O[n].evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.to_mesh().vertices]
    v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
    if target is None:
        a = [p.dot(right) for p in pts]; b_ = [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts); target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b_) + max(b_)) / 2 - mid.dot(up)); view = max(max(a) - min(a), max(b_) - min(b_)) * 1.07
    target = V(target); floor = studio(); floor.rotation_euler.z = radians(az); floor.location.z = min(0, min(p.z for p in pts)) - .002 * view
    light(target, view * 1.3, az)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01
    cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler(); s.render.resolution_x = s.render.resolution_y = PX; s.render.resolution_percentage = 100
    floor.scale = (max(.05, view / 18),) * 3
    os.makedirs(ROOT + '/work', exist_ok=True); s.render.filepath = ROOT + '/work/studio-%s%s.png' % (name, LOD.lower()); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
