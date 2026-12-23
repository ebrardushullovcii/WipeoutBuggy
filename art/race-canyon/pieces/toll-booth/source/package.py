"""Builds everything: toll-booth.blend (booth with guard, and the paper barrier), toll-booth-lods.blend (three lighter versions of each) and toll-booth.json.

python package.py          writes into the folder above."""
import json
from base import *
import guard, wake, barrier

ROW = {'Toll Booth': (guard, wake.make, (.5, .2, .08), -9), 'Toll Paper': (barrier, barrier.clips, (.6, .3, .15), 9)}


def stage():
    s = bpy.context.scene; s.render.fps = 30; s.frame_start, s.frame_end = 1, wake.SLEEP; s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True; b = s.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.6, .78, 1, 1); b.inputs[1].default_value = .7
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.6; l.angle = .1; q = bpy.data.objects.new('Sun', l); s.collection.objects.link(q); q.rotation_euler = (.8, 0, -.6)
def save(file):
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
    for i in bpy.data.images: i.filepath_raw = '//' + i.name; [q.__setattr__('filepath', '//' + i.name) for q in i.packed_files]
    for l in list(bpy.data.libraries) + list(bpy.data.fonts): bpy.data.batch_remove([l])
    bpy.context.scene.render.filepath = '//'; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HOME, file), compress=True); print('OUT saved', file, os.path.getsize(os.path.join(HOME, file)) // 1024, 'KB')


def build():
    B = {}
    for n, (m, *_) in ROW.items():
        for k in range(4): b = Batch(3); b.level = k; m.build(b); B[n, k] = b
    for light in (0, 1):
        bpy.ops.wm.read_factory_settings(use_empty=True); stage(); mats = materials()
        for n, (m, make, less, x) in ROW.items():
            rig = armature(n + ' rig', m.BONES); rig['front'] = '-Y'; full = sum(len(f) - 2 for f in B[n, 0].f)
            for k in ((1, 2, 3) if light else (0,)): o = B[n, k].object(n + (' LOD%d' % k if k else ''), mats, rig, max(0, k - 1), 1, int(full * less[k - 1]) if k else None); o.data.validate(); o.hide_set(k > 1); o.hide_render = k > 1; print('OUT', o.name, tris(o), [round(q, 1) for q in o.dimensions])
            if not light: make(rig); play(rig, 'Toll_Sleep' if m is guard else 'Toll_Paper', 23)
            rig.location.x = x
        save('toll-booth-lods.blend' if light else 'toll-booth.blend')


def places():
    sys.path.insert(0, os.path.join(RACE, 'source')); import route as R; t = degrees(float(R.line(STATION)[2])) - 90; r = lambda q, z: dict(zip(('x', 'y', 'z', 'yaw'), (round(float(q[0]), 3), round(float(q[1]), 3), round(z, 3), round(t % 360, 2))))
    p, q = R.cross(STATION, 0), R.cross(STATION, RIGHT); z = float(p[2]); edge = float(R.cross(STATION, 11.)[2])
    json.dump(dict(about='Metres, seconds and degrees in the space of race-canyon.blend. Yaw turns the front, -Y, towards the cars that come.', station=STATION, paper=dict(mesh='Toll Paper', **r(p, z), roll=round(degrees(atan2(float(R.cross(STATION, 11.)[2] - R.cross(STATION, -11.)[2]), 22)), 2)), booth=dict(mesh='Toll Booth', **r(q, edge)),
        wake=dict(seconds_before_the_paper=round((HIT - 1) / 30, 2), clip='Toll_Wake', then='Toll_Sleep'), burst=dict(at='the front of the first car touches the paper', clip='Toll_Paper_Burst', then='Toll_Paper_Torn'),
        seconds=dict(bubble_pops=0., jumps=.1, lands=.53, salutes=.97, paper_bursts=round((HIT - 1) / 30, 2), scrap_lands_on_his_cap=3.57, eyes_shut=4.5, sits=5.7, sign_says_asleep=6.3, sleeps=7.)), open(HOME + '/toll-booth.json', 'w'), indent=1)


if __name__ == '__main__': build(); places()
