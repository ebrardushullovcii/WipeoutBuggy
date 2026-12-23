"""python look.py build | view <views> <steps> [size] [file]     quick pictures of the unbaked model"""
from base import *
import brenda as B


def look(path, loc, target, lens, n, samples=20):
    s = bpy.context.scene; cpu(s, samples); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.render.resolution_x = s.render.resolution_y = n; s.render.use_persistent_data = True; s.cycles.max_bounces = 3
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.1
    if 'QL_cam' not in D.objects:
        w = D.worlds.new('QL'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.5, .72, 1, 1); b.inputs[1].default_value = .75
        l = D.lights.new('QL_sun', 'SUN'); l.energy = 4.2; l.angle = .06; l.color = (1, .9, .76); o = D.objects.new('QL_sun', l); s.collection.objects.link(o); o.rotation_euler = (.85, .1, -.6)
        s.collection.objects.link(D.objects.new('QL_cam', D.cameras.new('QL_cam'))); me = D.meshes.new('QL_floor'); me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(D.objects.new('QL_floor', me))
        m = D.materials.new('QL_sand'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = rgb('c9a24e'); p.inputs['Roughness'].default_value = .9; me.materials.append(m)
    c = D.objects['QL_cam']; c.location = loc; c.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 900; s.camera = c; s.render.filepath = path; bpy.ops.render.render(write_still=True)


VIEWS = dict(front=((4, -30, 7), (0, -.5, 6.2), 60), three=((-19, -23, 8), (0, -.3, 6.2), 60), side=((30, -2, 7), (0, 0, 6.2), 58), back=((7, 27, 6), (0, .5, 6.0), 58), face=((-3.2, -14, 11.2), (0, -4, 10.9), 90), low=((9, -17, 3), (0, -1, 6.4), 40), keith=((-6, -4.5, 11.5), (0, .6, 9.6), 80), boots=((-6, -12, 3), (0, 0, 1.6), 70), rear=((2, 16, 6), (0, 3, 6.6), 60), top=((-12, 10, 17), (0, .5, 7), 60), chest=((1, -16, 7), (0, -3, 6.4), 60))
if __name__ != "__main__": pass
elif ARGS[0] == "build":
    t = time.time(); reset(); M, T, obs = B.make(); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/raw.blend'); print('BUILT', round(time.time() - t))
    for k in range(4): print('STEP', k, sum(tri_count(o) for o in obs if str(k) in o.name.split('_')[1]))
    for o in sorted(obs, key=tri_count)[::-1][:60]: print('%6d %s' % (tri_count(o), o.name))
else:
    f = WORK + '/' + (ARGS[4] if len(ARGS) > 4 else 'raw') + '.blend'; bpy.ops.wm.open_mainfile(filepath=f); n = int(ARGS[3]) if len(ARGS) > 3 else 640
    s = bpy.context.scene
    for v in ARGS[1].split(','):
        for k in ARGS[2]:
            for o in D.objects:
                if o.name.startswith('BB_S'): o.hide_render = k not in o.name.split('_')[1] or any(q in o.name for q in ('Chicks', 'Drop', 'Egg')) or not ('LOD' not in o.name or o.name.endswith('LOD0'))
                if o.name.startswith('TPL'): o.hide_render = True
            p, t, l = VIEWS[v]; look(WORK + '/q-%s-%s.png' % (v, k), p, t, l, n)
