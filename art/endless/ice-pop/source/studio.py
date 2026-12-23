"""Large pictures of the ice pop on its own, on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png

SPP sets the samples. LOD=1 or 2 shows the lighter versions.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WANT = [a for a in sys.argv[1:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/figures.py', encoding='utf8').read())

# name: what stands there (look, flavour, clip, frame, x), azimuth, height, target, size of the view in metres, width : height
VIEWS = {
    'front': ([('kip', 'Tropical', 'Surfer_IcePop', 3, 0)], 16, 6, (0, 0, 1.58), 3.55, .8),
    'back': ([('kip', 'Tropical', 'Surfer_IcePop', 3, 0)], 158, 8, (0, 0, 1.58), 3.55, .8),
    'side': ([('kip', 'Tropical', 'Surfer_IcePop', 9, 0)], 74, 6, (0, 0, 1.58), 3.55, .8),
    'face': ([('kip', 'Tropical', 'Surfer_IcePop', 6, 0)], 14, 3, (0, -.2, 2.26), 1.55, 1),
    'bite': ([('kip', 'Tropical', 'Surfer_IcePop', 6, 0)], 40, 16, (.32, 0, 2.86), 1.15, 1),
    'feet': ([('kip', 'Tropical', 'Surfer_IcePop', 4, 0)], 14, 9, (0, 0, .55), 1.9, 1.25),
    'looks': ([(l, FLAVOURS[i % 3], 'Surfer_IcePop', 1 + 5 * i, 1.72 * (i - 2.5)) for i, l in enumerate(('coco', 'finn', 'luna', 'bo', 'june', 'kip'))], 6, 5, (0, 0, 1.55), 10.6, 2.7),
    'bump': ([('luna', 'Lagoon', 'Surfer_IcePop_Freeze', f, 2.0 * i) for i, f in enumerate((2, 4, 6))] + [('luna', 'Lagoon', 'Surfer_IcePop_Bump', f, 6.4 + 2.1 * i) for i, f in enumerate((3, 7))], 4, 5, (4.1, 0, 1.75), 10.6, 2.2),
    'burst': ([('bits', 'Tropical', 'IcePopBits_Burst', 8, 0)], 14, 9, (0, 0, 1.9), 5.4, 1.1),
    'burst-steps': ([('bits', 'Melon', 'IcePopBits_Burst', f, x) for f, x in ((4, 0), (7, 4.2), (12, 10.0))], 8, 9, (5.4, 0, 1.9), 16.5, 2.5),
    'stick': ([('bits', 'Tropical', 'IcePopBits_Burst', 36, 0)], 8, 42, (0, -.4, .1), 5.0, 1.6),
}


def studio(az, z, view):
    s = bpy.context.scene; g = bpy.data.meshes.new('floor'); n = 24; r = 60.
    prof = [(-r * 2, 0)] + [(r + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(r + 30, 260)]      # floor and wall in one sweep, so there is no horizon
    g.from_pydata([(x, y, q) for y, q in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)])
    g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    o.rotation_euler.z = radians(az); o.location.z = z; o.scale = (max(.05, view / 18),) * 3
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '64')); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 6
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32


def soft(target, size, az, el, energy, colour, width):
    v = P(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for name in WANT or VIEWS:
    things, az, el, target, view, aspect = VIEWS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; figures_reset()
    for who, fl, action, f, x in things:
        for me in ([bits(fl, action, f)] if who == 'bits' else frozen(who, fl, action, f)):
            o = bpy.data.objects.new(me.name, me); s.collection.objects.link(o); o.location.x = x
    target = V(target); v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix()
    studio(az, -.004, view); big = view * 1.3
    soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01
    if aspect < 1: cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36
    cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler()
    s.render.resolution_x, s.render.resolution_y = (PX, int(PX / aspect)) if aspect >= 1 else (int(PX * aspect), PX); s.render.resolution_percentage = 100
    os.makedirs(ROOT + '/work', exist_ok=True); s.render.filepath = ROOT + '/work/studio-%s%s.png' % (name, '-lod' + os.environ['LOD'] if os.getenv('LOD') else ''); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
