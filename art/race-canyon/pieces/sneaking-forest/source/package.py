"""Builds everything: sneaking-forest.blend (three firs that share one set of clips), sneaking-forest-lods.blend (three lighter versions of each) and sneaking-forest.json.

python package.py          writes into the folder above."""
from base import *
import fir, clips, act

ROW = {'Sneaky Fir Flowers': 'flowers', 'Sneaky Fir Stripes': 'stripes', 'Sneaky Fir Kid': 'kid'}; LESS = (.42, .19, .06)


def stage():
    s = bpy.context.scene; s.render.fps = 30; s.frame_start, s.frame_end = 1, SNEAK; s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True; b = s.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.6, .78, 1, 1); b.inputs[1].default_value = .7
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.6; l.angle = .1; q = bpy.data.objects.new('Sun', l); s.collection.objects.link(q); q.rotation_euler = (.8, 0, -.6)
def save(file):
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
    for i in bpy.data.images: i.filepath_raw = '//' + i.name; [q.__setattr__('filepath', '//' + i.name) for q in i.packed_files]
    for l in list(bpy.data.libraries) + list(bpy.data.fonts): bpy.data.batch_remove([l])
    bpy.context.scene.render.filepath = '//'; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HOME, file), compress=True); print('OUT saved', file, os.path.getsize(os.path.join(HOME, file)) // 1024, 'KB')


def build():
    B = {}
    for n, l in ROW.items():
        for k in range(4): b = Batch(3); b.level = k; fir.build(b, l); B[n, k] = b
    count = lambda b, d: sum(len(f) - 2 for f, q in zip(b.f, b.size) if (q < 0) == d)
    for light in (0, 1):
        bpy.ops.wm.read_factory_settings(use_empty=True); stage(); mats = materials(); acts = []
        for i, n in enumerate(ROW):
            rig = armature(n + ' rig', fir.BONES); rig['front'] = '-Y'
            for k in ((1, 2, 3) if light else (0,)): b = B[n, k]; o = b.object(n + (' LOD%d' % k if k else ''), mats, rig, max(0, k - 1), 1, count(b, True) + int(count(b, False) * LESS[k - 1]) if k else None); o.data.validate(); o.hide_set(k > 1); o.hide_render = k > 1; print('OUT', o.name, tris(o), [round(q, 1) for q in o.dimensions])
            if not light and not acts: clips.make(rig); acts = [(t.name, t.strips[0].action) for t in rig.animation_data.nla_tracks]
            elif not light:
                rig.animation_data_create()
                for j, (t_, a) in enumerate(acts): t = rig.animation_data.nla_tracks.new(); t.name = t_; q = t.strips.new(t_, 1, a); q.action_slot = a.slots[0]; t.mute = j > 0
            rig.location = ((i - 1) * 10, 0, 0)
        save('sneaking-forest-lods.blend' if light else 'sneaking-forest.blend')


if __name__ == '__main__': build(); act.write()
