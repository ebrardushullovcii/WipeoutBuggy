"""Quick small check pictures: python look.py <clip:frame:azimuth:height> ...  -> work/look-*.png. WAVE=1 adds the wave and the buggy."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
import time
os.makedirs(HOME + '/work', exist_ok=True)
if os.getenv('BUILD') or not os.path.exists(HOME + '/work/look.blend'):
    exec(open(HERE + '/hands.py', encoding='utf8').read()); begin(); bpy.context.scene.render.fps = 30; collection('x'); build_hands(); dizzy().location = (0, 9, 1)
    o = bpy.data.objects['GrabbyWater_Mesh']; print('TRIS', tris(o), tris(bpy.data.objects['DizzyRing_Mesh'])); bpy.ops.wm.save_as_mainfile(filepath=HOME + '/work/look.blend')
else: bpy.ops.wm.open_mainfile(filepath=HOME + '/work/look.blend')
s = bpy.context.scene; rig = bpy.data.objects['GrabbyWater_Rig']
if os.getenv('WAVE'):
    with bpy.data.libraries.load(ART + '/weapons-and-items/weapons.blend') as (x, y): y.objects = [n for n in x.objects if n in ('Wave_L', 'Wave_R')]
    for o in y.objects: s.collection.objects.link(o); o.parent = None; o.location = (0, 0, 0)
    with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (x, y): y.collections = ['HERO BUGGY']
    s.collection.children.link(y.collections[0])
g = bpy.data.meshes.new('g'); g.from_pydata([(-99, -99, 0), (99, -99, 0), (99, 99, 0), (-99, 99, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); s.collection.objects.link(o); m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.36, .30, .16, 1); g.materials.append(m)
l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 3.6; l.data.angle = .1; s.collection.objects.link(l); l.rotation_euler = (radians(46), 0, radians(-34 + 180))
s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.6, .78, 1, 1); w.inputs[1].default_value = .7
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', 12)); s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.resolution_x, s.render.resolution_y = 720, 540; s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 35
for a in sys.argv[1:]:
    c, f, az, el, *more = a.split(':'); f = int(f); d = float(more[0]) if more else 17; t = V([float(q) for q in more[1].split(',')]) if len(more) > 1 else V((0, -2.5, 2))
    for q in rig.animation_data.nla_tracks: q.mute = q.name != c
    s.frame_set(f); v = P(float(az), float(el)); cam.location = t + v * d; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = HOME + '/work/look-%s-%d-%s.png' % (c, f, az); T0 = time.time(); bpy.ops.render.render(write_still=True); print('OUT', a, round(time.time() - T0), 's')
