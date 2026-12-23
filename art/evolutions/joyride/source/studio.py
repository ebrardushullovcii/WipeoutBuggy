"""Large pictures of each piece on its own, on a plain background: python studio.py <weapon> [name ...] [px] -> <weapon>/work/studio-<name>.png

The views are listed in <weapon>/source/views.py. LOD=1 or 2 shows the lighter versions, SPP sets the samples.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); WEAPON = sys.argv[1]
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else ''
WANT = [a for a in sys.argv[2:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[2:] if a.isdigit()), 1600)
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/cast.py', encoding='utf8').read())
exec(open(SRC + '/views.py', encoding='utf8').read())


def backdrop():
    """Floor and wall in one sweep, so there is no horizon."""
    n = 24; R_ = 60.
    prof = [(-R_ * 2, 0)] + [(R_ + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(R_ + 30, 260)]
    g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); S.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = int(os.getenv('SPP', '64')); S.cycles.use_denoising = True; S.cycles.max_bounces = 6
    S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; w = S.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .32
    return o


def soft(target, size, az, el, energy, colour, width):
    v = P(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); S.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for name in WANT or VIEWS:
    fill, az, el, target, view, aspect = VIEWS[name]        # what stands there, direction and height of the camera, middle, width of the view in metres, width : height
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; begin_cast()
    obs = fill(); bpy.context.view_layer.update(); pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
    if target is None:
        a = [p.dot(right) for p in pts]; b_ = [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts); target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b_) + max(b_)) / 2 - mid.dot(up)); view = max(max(a) - min(a), (max(b_) - min(b_)) * aspect) * 1.07
    target = V(target); floor = backdrop(); floor.rotation_euler.z = radians(az); floor.location.z = min(p.z for p in pts) - .002 * view; floor.scale = (max(.05, view / 18),) * 3
    big = view / max(1, aspect * .8) * 1.3
    soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01
    cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler(); S.render.resolution_x, S.render.resolution_y = PX, int(PX / aspect); S.render.resolution_percentage = 100
    os.makedirs(ROOT + '/work', exist_ok=True); S.render.filepath = ROOT + '/work/studio-%s%s.png' % (name, LOD.lower()); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
