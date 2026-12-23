"""Builds everything: last-ride.blend (rings and floats with their clips), last-ride-lods.blend (three lighter versions of each) and surfer-last-ride.blend.

python package.py          writes into the folder above. GLBs for the check land in work/."""
from kit import *
import ring, floats, surfers

ROW = [('Ride Ring', ring.SPEC, (0, 0, 0))] + [(n, s, (9 + 6.5 * i, 0, 0)) for i, (n, s) in enumerate(floats.SPECS.items())]


def stage(name):
    s = bpy.context.scene; s.render.fps = 30; s.frame_start, s.frame_end = 1, 49; s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True; b = s.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.6, .78, 1, 1); b.inputs[1].default_value = .7
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.6; l.angle = .1; q = bpy.data.objects.new('Sun', l); s.collection.objects.link(q); q.rotation_euler = (.8, 0, -.6)


def save(file):
    bpy.context.scene.frame_set(1); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
    for i in bpy.data.images: i.filepath_raw = '//' + i.name; [q.__setattr__('filepath', '//' + i.name) for q in i.packed_files]
    for l in list(bpy.data.libraries) + list(bpy.data.fonts): bpy.data.batch_remove([l])
    bpy.context.scene.render.filepath = '//'; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HOME, file), compress=True); print('OUT saved', file, os.path.getsize(os.path.join(HOME, file)) // 1024, 'KB')


def build():
    B = {}
    for n, spec, _ in ROW:
        for k in range(4): b = Batch(3); b.level = k; spec['build'](b) if not k or n == 'Ride Ring' else None; B[n, k] = b if b.f else B[n, 0]
    fonts = list(bpy.data.fonts); bpy.data.batch_remove(fonts) if fonts else None
    for light in (0, 1):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        for a in list(bpy.data.actions): bpy.data.actions.remove(a)
        bpy.ops.outliner.orphans_purge(do_recursive=True); mats = materials(); acts = {}; stage('x')
        for n, spec, at_ in ROW:
            rig = armature(n + ' rig', spec['bones']); rig['front'] = '-Y'; full = sum(len(f) - 2 for f in B[n, 0].f)
            for k in ((0,) if not light else (1, 2, 3)):
                o = B[n, k].object(n if not k else '%s LOD%d' % (n, k), mats, rig, max(0, k - 1), 1, None if not k else int(full * spec['lods'][k - 1])); o.hide_set(k > 1); o.hide_render = k > 1; print('OUT', o.name, tris(o))
            if not light:
                kind = 'ring' if n == 'Ride Ring' else 'lift'
                if kind not in acts: spec['clips'](rig); acts[kind] = [(t.name, t.strips[0].action) for t in rig.animation_data.nla_tracks]
                else:
                    rig.animation_data_create()                 # all six floats share one set of clips
                    for i, (t_, a) in enumerate(acts[kind]): t = rig.animation_data.nla_tracks.new(); t.name = t_; q = t.strips.new(t_, 1, a); q.action_slot = a.slots[0]; t.mute = i > 0
                if 'who' in spec: rig['surfer'] = 'surfer-' + spec['who']
            rig.location = at_
        save('last-ride-lods.blend' if light else 'last-ride.blend')


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); build()
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; stage('x'); arm, (kip,), own = surfers.bring(['surfer-kip_LOD0']); surfers.make(surfers.Poses(arm, own))
    for a in own.values(): bpy.data.actions.remove(a)
    play(arm, 'Lift_Wait', 1); s.frame_end = 67; save('surfer-last-ride.blend')
