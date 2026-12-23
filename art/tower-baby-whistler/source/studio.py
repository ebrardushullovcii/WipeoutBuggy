"""Large pictures on a plain background: python studio.py [name ...] [px]    -> work/studio-<name>.png    SPP sets the samples"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); exec(compile(open(HERE + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))
WANT = [a for a in sys.argv[1:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600); BABY = 'Baby_Whistler'
# name: pieces (what, clip, frame, x), seat or not, azimuth, height, target, size of the view in metres, width : height
VIEWS = {
    'whistler': (((BABY, 'Baby_Suck', 1, 0),), 1, -22, 10, (.01, 0, .50), 1.06, 1), 'face': (((BABY, 'Baby_Suck', 1, 0),), 1, -14, 8, (0, -.08, .590), .50, 1),
    'cap-slips': (((BABY, 'Baby_Suck', 42, 0),), 1, -16, 10, (0, -.08, .590), .56, 1), 'holds-his-breath': (((BABY, 'Baby_Fire', 4, 0),), 1, -20, 8, (0, -.06, .570), .62, 1),
    'fires': (((BABY, 'Baby_Fire', 7, 0),), 1, -26, 10, (.03, -.05, .50), .84, 1), 'feet': (((BABY, 'Baby_Suck', 1, 0),), 1, -10, 6, (0, -.12, .32), .46, 1), 'alone': (((BABY, 'Baby_Suck', 20, 0),), 0, 58, 12, (0, -.02, .49), .84, 1),
    'shot': ((('Shot_Whistler', None, 1, 0),), 0, -34, 24, (0, .03, .06), .84, 1.4), 'levels': (tuple((BABY + l, 'Baby_Suck', 1, x) for l, x in (('', -.46), ('_LOD1', 0), ('_LOD2', .46))), 0, 0, 8, (0, 0, .49), 1.42, 1.6),
}


def light(target, size, az, el, energy, colour, width):
    a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for name in WANT or VIEWS:
    pieces, seat, az, el, target, view, aspect = VIEWS[name]; bpy.ops.wm.open_mainfile(filepath=HOME + '/tower-baby-whistler.blend'); s = bpy.context.scene; O = bpy.data.objects; out = []; O['Shot_Baby_Whistler'].location = (0, 0, 0)
    poke = O.new('poke', None); s.collection.objects.link(poke)
    for what, clipname, f, x in list(pieces) + ([(n, 'Baby_Suck', pieces[0][2], 0) for n in ('Seat_Shell', 'Sign_Spring', 'Sign_Plate')] if seat else []):
        if clipname: play(clipname)
        o = O[what]; o.hide_set(False); bpy.context.view_layer.update(); s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e, depsgraph=dg); m.transform(T((x, 0, 0)) @ e.matrix_world); out.append(m)
    for o in list(O): O.remove(o)
    for m in out: s.collection.objects.link(O.new(m.name, m))
    target = V(target); a, e = radians(az), radians(el); v = V((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); low = min(p.co.z for m in out for p in m.vertices)
    # floor and wall in one curve, turned towards the camera
    n = 20; curve = [(-6, 0)] + [(1.6 + 1.2 * sin(t), 1.2 - 1.2 * cos(t)) for t in (pi / 2 * k / n for k in range(n + 1))] + [(2.8, 9)]; g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in curve for x in (-14, 14)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(curve) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    floor = O.new('floor', g); s.collection.objects.link(floor); floor.rotation_euler.z = a; floor.location.z = low - .002; m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    s.render.engine = 'CYCLES'; gpu(); s.cycles.samples = int(os.getenv('SPP', '64')); s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .04; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 6
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    big = max(view, .8) * 1.3; light(target, big, az - 42, 40, 38, (1, .95, .87), 1); light(target, big, az + 58, 16, 13, (.8, .9, 1), 1.4); light(target, big, az + 172, 46, 30, (1, 1, 1), .9)
    cam = O.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_start = .01; cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y = PX, int(PX / aspect); s.render.resolution_percentage = 100; s.render.filepath = WORK + '/studio-%s.png' % name; bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
