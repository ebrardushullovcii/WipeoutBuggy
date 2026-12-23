"""Quick look before baking: look.py views... Pictures go to work/. Add 'raw' to reuse the last build, or 'done' for the finished file."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
a = sys.argv[1:]; W = ROOT + '/work/'; os.makedirs(W, exist_ok=True)
if 'raw' in a or 'done' in a:
    bpy.ops.wm.open_mainfile(filepath=W + 'raw.blend' if 'raw' in a else ROOT + '/swan-boat.blend'); O = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(('QL', 'Rack_'))}
else:
    reset(); A, R = parts(); O = place(A, R); print('RESULT TRIS', sum(tri_count(o) for o in O.values()), 'parts', len(O)); q = [o.matrix_world @ v.co for n, o in O.items() for v in o.data.vertices]; print('RESULT size', [(round(min(p[i] for p in q), 2), round(max(p[i] for p in q), 2)) for i in range(3)])
    bpy.ops.wm.save_as_mainfile(filepath=W + 'raw.blend', compress=False)
if 'open' in a:
  pose(O, out=(90, 90), flat=(90, 90), flap=(18, 18), bend=(10, 10), beak=22, neck=((0, 10), (0, 0), (0, 5)), lids=(-20, -20), pedals=40)
if 'nana' in a or 'tuna' in a:
    n = 'nana-nitro' if 'nana' in a else 'big-tuna'
    with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (n, n)) as (x, y): y.objects = x.objects; y.actions = [k for k in x.actions if k.endswith('Drive')]
    for o in y.objects: bpy.context.scene.collection.objects.link(o)
    rig = next(o for o in y.objects if o.type == 'ARMATURE'); rig.animation_data.use_nla = False; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; rig.location = C
    for o in y.objects: o.hide_render = not (o == rig or o.type == 'MESH' and o.find_armature() == rig)
VIEW = dict(hero=((-5.0, -6.6, 2.9), (0, -.05, 1.2), 50), side=((9.5, 0, 1.7), (0, .1, 1.3), 52), chase=((0, 6.6, 3.45), (0, -2.0, 1.2), 24), rear=((-4.4, 6.0, 3.0), (0, .3, 1.15), 50), rear2=((3.8, 5.6, 2.4), (0, .8, 1.1), 50), top=((0, -.01, 11), (0, 0, 1), 50), front=((0, -9, 1.9), (0, 0, 1.4), 52),
            face=((-1.9, -4.4, 2.75), (0, -1.75, 2.55), 95), face2=((1.0, -4.6, 2.5), (0, -1.75, 2.55), 95), pit=((-.5, 2.6, 3.6), (0, -.4, 1.0), 50), low=((3.4, -4.0, .5), (.2, -.6, .7), 45), bow=((-2.6, -4.6, 1.6), (-.1, -1.7, .95), 60), flank=((4.2, .9, 1.5), (.9, .35, 1.0), 60), stern=((.9, 5.4, 1.5), (0, 2.0, .85), 60), wheel=((2.6, -2.7, .55), (.75, -1.3, .42), 70))
sz = (1200, 750) if 'big' in a else (800, 500)
for v in a:
    if v in VIEW: quick(W + 'look_%s.png' % v, *VIEW[v], size=sz, samples=10)
