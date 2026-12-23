"""Surfers in the new clips, on a plain background.
python people.py <file> <picture> <look:clip:frame[:extra+extra][@x,y,turn]> ... [the same settings as look.py]   ->   ../work/<picture>.png"""
from look import *
CROWD = os.path.join(ART_, 'surfers', *dict(dam=('crowd-dam', 'surfer-dam.blend'), desert=('crowd-desert', 'surfer-desert.blend')).get(os.getenv('MAP'), ('crowd', 'surfer-crowd.blend')))      # MAP=dam or MAP=desert dresses them for that map
_body = {}
def person(O, look, clip, frame, extras=(), lod=0):
    """Meshes of one of the six looks and of what they hold or wear, frozen in a clip from the file O."""
    if look not in _body:
        with bpy.data.libraries.load(CROWD) as (a, b): b.objects = ['surfer-%s_LOD%d' % (look, lod)]; b.actions = ['Idle', 'Run'] if not _body else []
        o = b.objects[0]; [bpy.context.scene.collection.objects.link(q) for q in (o, o.parent) if q.name not in bpy.context.scene.collection.objects]; o.hide_render = True; o.parent.animation_data_create(); [t.__setattr__('mute', True) for t in o.parent.animation_data.nla_tracks]; _body[look] = o
    o = _body[look]; arm = o.parent; act = bpy.data.actions[clip]; out = []; back = []
    for q in [o] + [O[e + '_LOD0'] for e in extras]:
        mod = next(m for m in q.modifiers if m.type == 'ARMATURE'); back.append((mod, mod.object)); mod.object = arm
    arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; arm.matrix_world = Matrix.Identity(4); bpy.context.scene.frame_set(int(frame)); arm.update_tag(refresh={'OBJECT', 'DATA', 'TIME'}); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for q in [o] + [O[e + '_LOD0'] for e in extras]: out.append(bpy.data.meshes.new_from_object(q.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg))
    for mod, a in back: mod.object = a
    return out
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if '=' not in a]; Q = {k: float(v) for k, v in (a.split('=') for a in sys.argv[1:] if '=' in a)}; reset(); O = load(A[0]); obs = []; row = Q.pop('row', 0); x = 0
    for a in A[2:]:
        what, _, at = a.partition('@'); w = (what.split(':') + ['', '', ''])[:4]; at = [float(q) for q in at.split(',')] if at else [x, 0, 0]; x += row
        if len(w[0]) and w[0][0].isupper(): obs.append(put(still(O, w[0], w[1], int(w[2] or 1)), (at[0], at[1], 0), at[2])); continue
        obs += [put(me, (at[0], at[1], 0), at[2]) for me in person(O, w[0], w[1], int(w[2]), [e for e in w[3].split('+') if e])]
    Q = {k: int(v) if k in ('px', 'spp') else v for k, v in Q.items()}; shoot(os.path.join(WORK, A[1] + '.png'), obs, **Q); print('RESULT', A[1])
