"""Pictures in the race: what the player sees when the first car has been close enough for so many seconds.

python shots.py <view> ... with view = <seconds>[@km/h] for the driver's seat, or `sneak`, `frozen` and `run` for a closer look      PCT, SPP and OUT are optional"""
from base import *
import act
sys.path.insert(0, os.path.join(RACE, 'pieces', 'bathtub', 'source'))
R = act.R


def tools():
    """The camera and the car come from the bathtub's scripts."""
    import importlib.util
    q = sys.modules.pop('base'); s = importlib.util.spec_from_file_location('render_tools', os.path.join(RACE, 'pieces', 'bathtub', 'source', 'render_tools.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.modules['base'] = q; m.HOME = HOME; return m
def dress():
    """The finished plants of the dam instead of the race's stand-ins, which have the same names."""
    want = {o.data.name.split('.')[0] for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('Fir_', 'Maple', 'Birch'))} | {o.name.split('.')[0] for o in bpy.data.objects if o.name.startswith(('Fir_', 'Maple', 'Birch'))}; new = {}
    for f in ('Fir', 'MapleRed', 'MapleGold', 'Birch'):
        with bpy.data.libraries.load(os.path.join(ART, 'plants-dam', f + '.blend')) as (a, b): b.meshes = [n for n in a.meshes if n in want]
        new.update({m.name.split('.')[0]: m for m in b.meshes})
    n = 0
    for o in bpy.data.objects:
        k = o.name.split('.')[0]
        if o.type == 'MESH' and k in new: o.data = new[k]; n += 1
    print('OUT', n, 'plants dressed', sorted(new))
def cast():
    F = {}
    with bpy.data.libraries.load(HOME + '/sneaking-forest.blend') as (a, b): b.objects = list(a.objects)
    have = {o.name.split('.')[0]: o for o in b.objects if o}; C = bpy.context.scene.collection
    for i, (n, *_) in enumerate(act.CAST):
        rig = have[n + ' rig'].copy(); o = have[n].copy(); C.objects.link(rig); C.objects.link(o); o.parent = rig; o.modifiers[0].object = rig; F[i] = rig, o; ad = rig.animation_data
    return F
def hold(poses):
    """Several figures at different moments. Blender knows only one frame at a time, so every pose is taken down and put back. poses: (rig, clip, frame)."""
    keep = []
    for rig, c, f in poses: play(rig, c, f); keep.append([(b, b.matrix_basis.copy()) for b in rig.pose.bones])
    for rig, *_ in poses:
        for t in rig.animation_data.nla_tracks: t.mute = True
    bpy.context.view_layer.update()
    for K in keep:
        for b, m in K: b.matrix_basis = m
    bpy.context.view_layer.update()
def show(F, seconds, speed, ground):
    hold([(rig, *act.state(i, seconds, speed)[:2]) for i, (rig, o) in F.items()])
    for i, (rig, o) in F.items(): c, f, p, y = act.state(i, seconds, speed); rig.matrix_world = Matrix.Translation((p.x, p.y, ground(p) - .04)) @ rot('Z', y) @ scale(act.CAST[i][3])
    bpy.context.view_layer.update()


if __name__ == '__main__':
    T = tools(); T.open_race(); dress(); dg = bpy.context.evaluated_depsgraph_get(); from mathutils.bvhtree import BVHTree; g = next(o for o in bpy.data.objects if o.name.startswith('Headlands')); tree = BVHTree.FromObject(g, dg); I = g.matrix_world.inverted(); ground = lambda p: (g.matrix_world @ tree.ray_cast(I @ V((p.x, p.y, 90)), I.to_3x3() @ -Z)[0]).z
    F = cast(); car, cam = T.car(), T.camera(); near = dict(sneak=(1.7, (1560, 6, 3.2), (1592, 19, 5.0), 46), frozen=(3.3, (1561, 11, 2.6), (1584, 18.5, 5.2), 58), run=(4.35, (1566, 4, 3.4), (1588, 22, 5.2), 66))
    for v in sys.argv[1:]:
        if v in near: t, e, a, o = near[v]; show(F, t, 26.4, ground); T.drive(car, cam, act.FIRST - act.SEE + 26.4 * t); P = lambda q: (lambda p: V((p.x, p.y, ground(p) + q[2])))(act.spot(q[0], q[1])); T.look(cam, P(e), P(a), o); T.shoot(v); continue
        t, _, k = v.partition('@'); t = float(t); k = float(k or 95) / 3.6; show(F, t, k, ground); T.drive(car, cam, act.FIRST - act.SEE + k * t); T.shoot(v.replace('@', '-'))
