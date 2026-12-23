"""Large pictures of each piece on its own, on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''        # LOD=1 or 2 shows the lighter versions
WANT = [a for a in sys.argv[1:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
exec(open(HERE + '/kit.py', encoding='utf8').read())

# name: file, meshes, clip, frame, azimuth, height, target (None: middle of the piece), size of the view in metres (None: all of it), width : height
VIEWS = {
    'hands': ('grabby-water', ('GrabbyWater_Mesh',), 'Hands_Ready', 1, 158, 14, None, None, 1.25),
    'hands-front': ('grabby-water', ('GrabbyWater_Mesh',), 'Hands_Ready', 20, 28, 12, None, None, 1.25),
    'nails': ('grabby-water', ('GrabbyWater_Mesh',), 'Hands_Ready', 1, 168, 12, (3.9, -3.0, 4.75), 6.2, 1.25),
    'grab': ('grabby-water', ('GrabbyWater_Mesh',), 'Hands_Grab', 52, 150, 26, None, None, 1.25),
    'dizzy': ('surfer-dizzy', ('Kip', 'DizzyRing_Mesh'), 'Surfer_Dizzy', 8, 24, 10, None, None, 1),
}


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
    file, meshes, action, frame_, az, el, target, view, aspect = VIEWS[name]; meshes = tuple(m.replace('_Mesh', '') + LOD for m in meshes) if LOD else meshes
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30
    with bpy.data.libraries.load(HOME + '/%s.blend' % file) as (x, y): y.objects = [n for n in x.objects if n not in ('Key', 'Rim')]
    for o in y.objects: s.collection.objects.link(o)
    O = {o.name: o for o in y.objects}
    for o in y.objects:
        if o.type == 'MESH': o.hide_render = o.name not in meshes
        if o.parent is None: o.location = (0, 0, 0)
    if name == 'dizzy':     # the ring over his head is a piece of the other file
        with bpy.data.libraries.load(HOME + '/grabby-water.blend') as (x, y): y.objects = ['DizzyRing', 'DizzyRing_Rig', 'DizzyRing_Mesh']
        for o in y.objects: s.collection.objects.link(o); O[o.name] = o
        O['DizzyRing'].location = (0, 0, 1.62); O['DizzyRing_Mesh'].hide_render = False
    rig = O[meshes[0]].find_armature()
    for t in rig.animation_data.nla_tracks: t.mute = t.name != action
    s.frame_set(frame_); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for n in meshes: e = O[n].evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.to_mesh().vertices]
    v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
    if target is None:
        a = [p.dot(right) for p in pts]; b_ = [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts); target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b_) + max(b_)) / 2 - mid.dot(up)); view = max(max(a) - min(a), max(b_) - min(b_)) * 1.07
    target = V(target); floor = studio(); floor.rotation_euler.z = radians(az); floor.location.z = 0 if file == 'grabby-water' else min(p.z for p in pts) - .002 * view
    big = view * 1.3
    soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01
    cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler(); s.render.resolution_x, s.render.resolution_y = PX, int(PX / aspect); s.render.resolution_percentage = 100
    floor.scale = (max(.05, view / 18),) * 3
    os.makedirs(HOME + '/work', exist_ok=True); s.render.filepath = HOME + '/work/studio-%s%s.png' % (name, LOD.lower()); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
