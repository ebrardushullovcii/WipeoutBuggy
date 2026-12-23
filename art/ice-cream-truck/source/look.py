"""look.py build: makes work/raw.blend, no picture.   look.py <view> [baked]: one small Eevee picture of it, for heavy --draft."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
from place import *
RAW = ROOT + '/work/raw.blend'
if a[0] == 'build':
    import time; t0 = time.time(); reset(); A, R = parts(); O = place(A, R); print('RESULT TRIS', sum(tri_count(o) for o in O.values()), len(O), 'meshes, %d s' % (time.time() - t0)); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=RAW)
else:
    VIEW = dict(hero=((4.6, -6.6, 2.7), (0, -.1, 1.1), 48), front=((0, -9, 1.9), (0, 0, 1.2), 55), side=((9.5, 0, 1.7), (0, 0, 1.2), 52), chase=((0, 8.6, 4.6), (0, -.4, 1.2), 42), rear=((-4.4, 6.4, 3.1), (0, .2, 1.2), 48), low=((1.5, -7.5, .35), (0, 0, 1.5), 38), top=((0, -.01, 12), (0, 0, 1), 45), face=((1.7, -4.9, 1.8), (0, -1.7, 1.0), 50), organ=((-1.6, 5.6, 3.0), (0, 2.0, 1.7), 50))
    bpy.ops.wm.open_mainfile(filepath=ROOT + '/ice-cream-truck.blend' if 'baked' in a else RAW, load_ui=False); O = {o.name: o for o in bpy.data.objects}; h, d = music(1.42); pose(O, hop=h, drum=d, number=37, steer=-14 if a[0] in ('hero', 'face') else 0); s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 12; s.render.resolution_x, s.render.resolution_y = 960, 600; s.render.resolution_percentage = 100; s.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .75, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4; l.color = (1, .92, .8); o = bpy.data.objects.new('sun', l); s.collection.objects.link(o); o.rotation_euler = (.85, .1, 2.6 if a[0] in ('chase', 'rear', 'organ') else -.6)
    me = bpy.data.meshes.new('floor'); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('floor', me); s.collection.objects.link(g); k = bpy.data.materials.new('sand'); k.use_nodes = True; k.node_tree.nodes['Principled BSDF'].inputs[0].default_value = rgb('d8b183'); me.materials.append(k)
    L, tg, f = VIEW[a[0]]; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); c.location = L; c.rotation_euler = (V(tg) - V(L)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = f; s.camera = c; s.render.filepath = ROOT + '/work/look_%s.png' % a[0]; bpy.ops.render.render(write_still=True)
