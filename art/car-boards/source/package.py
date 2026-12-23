"""Builds car-boards.blend (six boards with their foam, bones and clips) and car-boards-lods.blend (two lighter versions of each).

python package.py          writes into the folder above, and car-boards.json with the numbers the game needs"""
import json
from boards import *
from common import HOME
import rig as R
import wake


def save(file):
    bpy.context.scene.frame_set(1); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
    for l in list(bpy.data.libraries) + list(bpy.data.fonts): bpy.data.batch_remove([l])
    bpy.context.scene.render.filepath = '//'; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HOME, file), compress=True); print('OUT saved', file, os.path.getsize(os.path.join(HOME, file)) // 1024, 'KB')


def build(levels, file):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; s.frame_start, s.frame_end = 1, 48; mats = materials(); x = 0; info = {}
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.6; l.angle = .1; q = bpy.data.objects.new('Sun', l); s.collection.objects.link(q); q.rotation_euler = (.8, 0, -.6)
    s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.6, .78, 1, 1)
    for name, spec in CARS.items():
        made = []
        for k in levels:
            b = Batch(3); b.level = k; B = spec['make'](b); b.soften(rays=28 if not k else 12); f = Batch(4); f.level = k; wake.wake(f, B); made.append((k, b, f))
        g = armature(name + ' board rig', R.bones(B)); g['front'] = '-Y'; tri = {}
        for k, b, f in made:
            tail = ' LOD%d' % k if k else ''
            o = b.object('Board ' + name + tail, mats, g); w = f.object('Wake ' + name + tail, mats, g); tri[k] = (tris(o), tris(w))
            for q in (o, w): q.hide_set(k > 1); q.hide_render = k > 1
        if 0 in levels: R.clips(g, B, spec['belly'])
        lo = [min(v[i] for v in b.v) for i in range(3)]; hi = [max(v[i] for v in b.v) for i in range(3)]; x += B.w * 1.3; g.location.x = x; x += B.w * 1.3 + .6
        info[name] = {'size': [round(hi[i] - lo[i], 2) for i in range(3)], 'nose_y': round(lo[1], 2), 'tail_y': round(hi[1], 2), 'water_below_wheels': round(-wake.draft(B), 3), 'triangles': tri}; print(name, info[name])
    save(file); return info


if __name__ == '__main__':
    a = build((0,), 'car-boards.blend'); b = build((1, 2), 'car-boards-lods.blend')
    for n in a: a[n]['triangles'] = {'board': [a[n]['triangles'][0][0], b[n]['triangles'][1][0], b[n]['triangles'][2][0]], 'wake': [a[n]['triangles'][0][1], b[n]['triangles'][1][1], b[n]['triangles'][2][1]]}
    json.dump({'note': 'Metres. Origin where the car stands: its wheels touch height 0 of the board. Put the wheels this far above the water while surfing.', 'boards': a}, open(os.path.join(HOME, 'car-boards.json'), 'w'), indent=1)
