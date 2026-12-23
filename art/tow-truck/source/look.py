"""Quick look before baking: look.py views... Pictures go to work/."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
a = sys.argv[sys.argv.index('--') + 1:]; reset(); A, R, D = parts(); O = place(A, R, D)
print('RESULT TRIS', sum(tri_count(o) for o in O.values()), 'parts', len(O)); q = [o.matrix_world @ v.co for o in O.values() for v in o.data.vertices]; print('RESULT size', [(round(min(p[i] for p in q), 2), round(max(p[i] for p in q), 2)) for i in range(3)])
bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/work/raw.blend', compress=False)      # view.py, test.py and fit.py read this, so the truck is built only once
if 'nana' in a or 'tuna' in a:
    n = 'nana-nitro' if 'nana' in a else 'big-tuna'
    with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (n, n)) as (x, y): y.objects = x.objects; y.actions = [k for k in x.actions if k.endswith('Drive')]
    for o in y.objects: bpy.context.scene.collection.objects.link(o)
    rig = next(o for o in y.objects if o.type == 'ARMATURE'); rig.animation_data.use_nla = False; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; rig.location = C
    for o in y.objects: o.hide_render = not (o == rig or o.type == 'MESH' and o.find_armature() == rig)
if 'kennel' in a:
    with bpy.data.libraries.load(ART + '/more-weapons/harpoon-chain.blend') as (x, y): y.objects = x.objects
    k = next(o for o in y.objects if o.name == 'Kennel')
    for o in (k, *k.children_recursive):
        bpy.context.scene.collection.objects.link(o); o.hide_render = 'Arms' in o.name
        if o.animation_data: [setattr(t, 'mute', t.name != 'Kennel_Wait') for t in o.animation_data.nla_tracks]
    k.location = (0, 1.66, PAD); k.rotation_euler = (0, 0, pi)
VIEW = dict(hero=((-5.2, -7.6, 2.9), (0, -.05, 1.15), 50), front=((0, -10.5, 1.9), (0, 0, 1.25), 58), side=((11, 0, 1.7), (0, .15, 1.30), 52), chase=((0, 7.0, 3.55), (0, -2.6, 1.35), 22.2), rear=((-5.0, 7.0, 3.0), (0, .3, 1.35), 50), rear2=((4.2, 6.4, 3.4), (0, .8, 1.5), 50), top=((0, -.01, 13), (0, 0, 1), 45), face=((-1.5, -6.6, 1.9), (0, -2.2, 1.15), 58), low=((1.8, -6, .3), (0, 0, .8), 40))
for v in a:
    if v in VIEW: quick(ROOT + '/work/look_%s.png' % v, *VIEW[v], size=(960, 600), samples=16)
print('RESULT done')
