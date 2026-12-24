"""Builds everything: bathtub.blend (the tub with its two clips), bathtub-lods.blend (three lighter versions), surfer-bathtub.blend (the surfer's two clips) and bathtub.json (where, when and what the F1 menu needs).

python package.py          writes into the folder above."""
import json
from base import *
import tub, rider


def stage():
    s = bpy.context.scene; s.render.fps = 30; s.frame_start, s.frame_end = 1, END; s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True; b = s.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.6, .78, 1, 1); b.inputs[1].default_value = .7
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.6; l.angle = .1; q = bpy.data.objects.new('Sun', l); s.collection.objects.link(q); q.rotation_euler = (.8, 0, -.6)


def save(file):
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
    for i in bpy.data.images: i.filepath_raw = '//' + i.name; [q.__setattr__('filepath', '//' + i.name) for q in i.packed_files]
    for l in list(bpy.data.libraries) + list(bpy.data.fonts): bpy.data.batch_remove([l])
    bpy.context.scene.render.filepath = '//'; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HOME, file), compress=True); print('OUT saved', file, os.path.getsize(os.path.join(HOME, file)) // 1024, 'KB')


def build():
    B = []
    for k in range(4): b = Batch(3); b.level = k; tub.build(b); B.append(b)
    full = sum(len(f) - 2 for f in B[0].f)
    for light in (0, 1):
        bpy.ops.wm.read_factory_settings(use_empty=True); stage(); mats = materials(); rig = armature('Pipe Tub rig', tub.BONES); rig['front'] = '-Y'; rig['surfer'] = 'surfer-' + tub.SPEC['who']
        for k in ((1, 2, 3) if light else (0,)): o = B[k].object('Pipe Tub' + (' LOD%d' % k if k else ''), mats, rig, max(0, k - 1), 1, int(full * tub.SPEC['lods'][k - 1]) if k else None); o.data.validate(); o.hide_set(k > 1); o.hide_render = k > 1; print('OUT', o.name, tris(o), [round(q, 1) for q in o.dimensions])
        if not light: tub.clips(rig); play(rig, 'Tub_Launch', TOP + 10)
        save('bathtub-lods.blend' if light else 'bathtub.blend')


def surfer():
    bpy.ops.wm.read_factory_settings(use_empty=True); stage(); arm, _, own = rider.bring(); rider.make(rider.Poses(arm, own))
    for a in own.values(): bpy.data.actions.remove(a)
    play(arm, 'Tub_Rider_Float', 1); bpy.context.scene.frame_end = 61; save('surfer-bathtub.blend')


def places():
    sys.path.insert(0, os.path.join(RACE, 'source')); import route as R; M = tub.PLACE; t = M.translation; lip = R.J[2]; r = lambda v, n=3: [round(float(q), n) for q in v]
    json.dump(dict(
        about='Metres and seconds at 30 frames a second, in the space of race-canyon.blend. Yaw in degrees turns the front, -Y, to where the pipe points.',
        mesh='Pipe Tub', surfer='surfer-' + tub.SPEC['who'], place=dict(x=round(t.x, 3), y=round(t.y, 3), z=round(t.z, 3), yaw=round(degrees(atan2(M[1][0], M[0][0])), 3)),
        seat=dict(bone='seat', x=round(SEAT.x, 3), y=round(SEAT.y, 3), z=round(SEAT.z, 3), yaw=180, scale=SIZE), lip_station=round(float(lip), 2),
        start=dict(seconds_before_the_lip=LEAD, at_most_metres_before=95, at_least_metres_before=55), clips=dict(launch=['Tub_Launch', 'Tub_Rider_Launch', END], float=['Tub_Float', 'Tub_Rider_Float', 61]),
        seconds={k: round((f - 1) / 30, 2) for k, f in dict(water_bursts_out=OUT, tub_out_of_the_pipe=OUT + 6, hangs=TOP, curtain_opens=OPEN, looks_down=LOOK, falls=DROP, splash=SPLASH, floats=END).items()},
        sound_spots=dict(mouth=r(t), hang=r(M @ HANG), splash=r(M @ V((HANG.x, HANG.y, WATER))))), open(HOME + '/bathtub.json', 'w'), indent=1)


if __name__ == '__main__': build(); surfer(); places()
