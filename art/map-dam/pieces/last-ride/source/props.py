"""Freezes everything the pictures need into work/props.blend, because posing inside the big map takes minutes: python props.py"""
from surfers import *

POSES = {'Lift_Wait': (1, 9, 17), 'Lift_Jump': (10, 13, 16, 20), 'Lift_Party': (1, 9, 17, 25, 33, 39), 'Wave_Cheer': (1, 9, 17, 25, 33), 'Wave_Belly': (1, 9, 17, 25, 33)}
FRAMES = (1, 7, 13, 21, 29, 37)


def frozen(o, name):
    dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); m.name = name; m.transform(o.matrix_world); return m


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; out = set()
    arm, people, own = bring(['surfer-%s_LOD0' % k for k in ('kip', 'coco', 'finn', 'luna', 'bo', 'june')]); make(Poses(arm, own))
    for n, F in POSES.items():
        for f in F: play(arm, n, f); out |= {frozen(o, '%s|%s|%d' % (o.name.split('_')[0], n, f)) for o in people}
    with bpy.data.libraries.load(os.path.join(HOME, 'last-ride.blend')) as (a, b): b.objects = [n for n in a.objects if n != 'Sun']
    for o in b.objects: s.collection.objects.link(o)
    for o in b.objects:
        if o.type != 'MESH': continue
        rig = o.parent; rig.location = (0, 0, 0)
        for n, F in (('Ring_Bob', FRAMES), ('Ring_Collect', (6, 10))) if 'Ring' in o.name else (('Lift_Bob', FRAMES), ('Lift_Left', (14,))):
            for f in F:
                play(rig, n, f); m = frozen(o, '%s|%s|%d' % (o.name, n, f)); out.add(m)
                if 'seat' in rig.pose.bones: p = rig.pose.bones['seat']; q = Matrix.Translation(p.matrix.translation) @ (p.matrix.to_3x3() @ p.bone.matrix_local.to_3x3().inverted()).to_4x4(); m['seat'] = [x for r in q for x in r]; m['who'] = rig['surfer']
    with bpy.data.libraries.load(os.path.join(ART, 'bosses', 'surfer-king', 'kings-wave.blend')) as (a, b): b.objects = list(a.objects)
    for o in b.objects: s.collection.objects.link(o)
    rig = next(o for o in b.objects if o.type == 'ARMATURE'); play(rig, 'Roll', 6); w = [o for o in b.objects if o.type == 'MESH']; print('OUT wave', [o.name for o in w]); out |= {frozen(o, 'wave|%d' % i) for i, o in enumerate(w)}
    # King Kelvin himself, for the picture where our pieces stand next to finished ones
    with bpy.data.libraries.load(os.path.join(ART, 'bosses', 'surfer-king', 'surfer-king.blend')) as (a, b): b.objects = [n for n in a.objects if n == 'KK_Rig' or '1' in n.split('_')[1]]
    for o in b.objects: s.collection.objects.link(o)
    play(next(o for o in b.objects if o.type == 'ARMATURE'), 'Cheer', 12); out |= {frozen(o, 'king|%d' % i) for i, o in enumerate(o for o in b.objects if o.type == 'MESH')}
    os.makedirs(HOME + '/work', exist_ok=True); bpy.data.libraries.write(HOME + '/work/props.blend', out, fake_user=True); print('OUT', len(out), 'props')
