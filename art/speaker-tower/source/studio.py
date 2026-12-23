"""Large pictures on a plain background, from the finished files: python studio.py [name ...] [px]  -> work/studio-<name>.png    SPP sets the samples, GPU=1 uses a graphics card"""
import os, sys
exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/finished.py').read(), 'finished.py', 'exec'))
WANT = [a for a in sys.argv[1:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)
# name: who (a, b, move, time, sheet, x), azimuth, height, target, size of the view in metres, width : height
VIEWS = {
    'front': ([(0, 0, 'idle', 0, 'Nobody', 0)], -22, 7, (.5, 0, 7.9), 19.6, 1), 'back': ([(0, 0, 'idle', 0, 'Nobody', 0)], 154, 10, (0, 0, 7.9), 19.6, 1), 'face': ([(0, 0, 'talk', .5, 'Nobody', 0)], -17, 4, (0, -.8, 12.35), 7.6, 1),
    'belly': ([(0, 0, 'idle', 0, 'Nobody', 0)], -12, 8, (0, -1, 6.9), 6.4, 1), 'hands': ([(0, 0, 'idle', 4.55, 'Nobody', 0)], -6, 5, (-4.2, -1.4, 10.4), 9.0, 1), 'stage': ([(0, 0, 'idle', 0, 'Riptide', 0)], 10, 14, (1.2, -1, 2.7), 9.4, 1.25),
    'talk-3': ([(3, 0, 'talk', .95, 'Kicker', 0)], -20, 8, (0, 0, 9.9), 24, 1), 'talk-5': ([(5, 0, 'point', .45, 'Gusto', 0)], -20, 8, (0, 0, 12), 28, 1), 'talk-6': ([(6, 0, 'keynote', 2.4, 'Glare', 0)], -24, 7, (0, 0, 12.2), 27.5, 1), 'cone': ([(6, 0, 'keynote', 2.4, 'Nobody', 0)], -14, 4, (0, -2, 16), 15, 1),
    'book-3': ([(0, 3, 'idle', 0, 'Livewire', 0)], -18, 8, (0, 0, 8), 21.5, 1), 'book-5': ([(0, 5, 'talk', .5, 'Gurgle', 0)], 24, 8, (0, 0, 8.5), 22, 1), 'book-6': ([(0, 6, 'on_air', 1.2, 'BigPhony', 0)], -20, 8, (0, 0, 12.4), 28, 1), 'jacket': ([(0, 3, 'idle', 0, 'Nobody', 0)], -10, 6, (0, -1, 7.6), 12.5, 1.2),
    'pump': ([(4, 0, 'idle', 1.2, 'Whistler', 0)], 148, 14, (0, 1, 4.4), 13, 1.2), 'books': ([(5, 0, 'idle', 0, 'Nobody', 0)], -14, 10, (0, -1, 3.3), 10, 1.4), 'wink': ([(0, 0, 'idle', 5.0, 'Nobody', 0)], -8, 4, (0, -.8, 12.35), 7.6, 1), 'flat-battery': ([(0, 0, 'knocked_out', 4, 'Nobody', 0)], -24, 9, (0, 0, 7.2), 18.5, 1),
    'cassette': ('cassette', -32, 20, (0, 0, .34), 1.05, 1.3), 'sweatband': ('band', -24, 24, (0, 0, .05), 3.0, 1.5), 'levels': ([(0, 0, 'idle', 0, 'Nobody', x) for x in (-19, 0, 19)], 0, 7, (0, 0, 8), 56, 2.6)}
def world(s, az, low, scale):
    n = 24; prof = [(-120, 0)] + [(60 + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(90, 260)]; g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); o = bpy.data.objects.new('floor', g); s.collection.objects.link(o)
    m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m); o.rotation_euler.z = radians(az); o.location.z = low; o.scale = (scale,) * 3
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes.get('Background') or s.world.node_tree.nodes.new('ShaderNodeBackground'); w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
P_ = lambda az, el: V((sin(radians(az)) * cos(radians(el)), -cos(radians(az)) * cos(radians(el)), sin(radians(el))))
def soft(s, target, size, az, el, energy, colour, width):
    v = P_(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
def picture(name, az, el, target, view, aspect, low=0, light=None):
    s = bpy.context.scene; target = V(target); v = P_(az, el); world(s, az, low - .002 * view, max(.03, view / 18)); cycles(s, 48, 6); big = (light or max(view, 6 if view > 4 else 0)) * 1.3
    soft(s, target, big, az - 42, 40, 38, (1, .95, .87), 1); soft(s, target, big, az + 58, 16, 13, (.8, .9, 1), 1.4); soft(s, target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01; cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y = PX, int(PX / aspect); s.render.resolution_percentage = 100; s.render.film_transparent = False; os.makedirs(SRC + '/work', exist_ok=True); s.render.filepath = SRC + '/work/studio-%s.png' % name; bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
if __name__ == '__main__':
    for name in WANT or VIEWS:
        who, az, el, target, view, aspect = VIEWS[name]; bpy.ops.wm.read_factory_settings(use_empty=True); c = bpy.context.scene.collection; light = None
        if who == 'cassette': extra(c, 'X_Cassette', Matrix())
        elif who == 'band': extra(c, 'X_Band', Matrix.Translation((0, 0, .235))); extra(c, 'X_Sweat', Matrix.Translation((1.32, -.75, .16)))
        else:
            for i, (a, b, mv, t, sheet, x) in enumerate(who): speaker(c, Matrix.Translation((x, 0, 0)), a, b, mv, t, sheet, ('', '_LOD1', '_LOD2')[i] if name == 'levels' else '')
            light = 20 if view < 20 else None
        picture(name, az, el, target, view, aspect, light=light)
