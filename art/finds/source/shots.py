"""Pictures of the finished files. blender -b -P shots.py -- name [percent] [samples] [out folder]
Studio names are file:Find:Clip:seconds, for example gnorman:Gnorman:TooSmall:6.5. Scenes: see SCENES."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['']; NAMES = a[0].split(','); PCT = int(a[1]) if len(a) > 1 else 50; SPP = int(a[2]) if len(a) > 2 else 24; OUT = os.path.join(ROOT, a[3] if len(a) > 3 else 'work')
def bring(file, find, clip=None, t=0, at=(0, 0, 0), turn=0, size=1, lod=0, rot=None):
    """A find out of its finished file, frozen in a moment of a clip. Returns {part: object} for loose ones, or the object."""
    with bpy.data.libraries.load(os.path.join(ROOT, file + '.blend')) as (x, y): y.collections = ['find ' + find]
    c = y.collections[0]; s = bpy.context.scene; s.collection.children.link(c); arm = next((o for o in c.objects if o.type == 'ARMATURE'), None); E = rot or (0, 0, radians(turn)); W = Matrix.LocRotScale(V(at), Euler(E), V((size,) * 3))
    if not arm:
        out = {o.name.split('.')[0]: o for o in c.objects if o.get('lod') == lod}; [bpy.data.objects.remove(o) for o in list(c.objects) if o.get('lod') != lod]
        for o in out.values(): o.matrix_world = W @ o.matrix_basis
        return out
    if clip:
        act = bpy.data.actions.get('%s_%s' % (find, clip)) or next(st.action for tr in arm.animation_data.nla_tracks if tr.name == clip for st in tr.strips); arm.animation_data.use_nla = False; arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; f = t * FPS; s.frame_set(int(f), subframe=f % 1)
    bpy.context.view_layer.update(); src = next(o for o in c.objects if o.name.split('.')[0].endswith('_LOD%d' % lod)); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(src.evaluated_get(dg), depsgraph=dg); q = bpy.data.objects.new(find, me); s.collection.objects.link(q); q.matrix_world = W; q['groups'] = [g.name for g in src.vertex_groups]; q['catch'] = [list(r) for r in (W @ arm.pose.bones['Catch'].matrix)] if 'Catch' in arm.pose.bones else 0
    for o in list(c.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(c); return q
def studio(name):
    file, find, clip, t = (name.split(':') + ['', '0'])[:4]; reset(); q = bring(file, find, clip or None, float(t)); v = np.array([tuple(q.matrix_world @ p.co) for p in q.data.vertices]) if hasattr(q, 'data') else np.concatenate([[tuple(o.matrix_world @ p.co) for p in o.data.vertices] for o in q.values()]); lo, hi = np.percentile(v, .5, 0), np.percentile(v, 99.5, 0); c = (lo + hi) / 2; r = max(hi - lo) * .62
    quick(OUT + '/st-%s.png' % name.replace(':', '-'), tuple(c + np.array((.35, -1, .22)) * r * 5.6), tuple(c), 82, (int(1000 * PCT / 100), int(900 * PCT / 100)), SPP)
if __name__ == '__main__':
    for n in NAMES:
        if ':' in n: studio(n)
        else: import scenes; scenes.SCENES[n](OUT + '/%s.png' % n, PCT, SPP)
        print('RESULT shot', n, flush=True)
