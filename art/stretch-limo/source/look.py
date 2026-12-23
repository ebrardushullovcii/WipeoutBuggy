"""Quick look before baking: look.py views... Pictures go to work/. With 'again' it uses the limo that was built last time."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
CARPET = dict(Carpet=(7, 12, 0), CarpetBurrito=(7, -2, .52))
a = sys.argv[sys.argv.index('--') + 1:]; size = (1280, 800) if 'big' in a else (960, 600)
if 'again' in a: bpy.ops.wm.open_mainfile(filepath=ROOT + '/work/raw.blend')
else:
    reset(); A, R = parts(); O, guests = place(A, R); import carpet; X_ = carpet.build(guests)
    for n, o in X_.items(): o.location = CARPET[n]
    print('RESULT TRIS', sum(tri_count(o) for o in O.values()), 'parts', len(O)); q = [o.matrix_world @ v.co for o in O.values() for v in o.data.vertices]; print('RESULT size', [(round(min(p[i] for p in q), 2), round(max(p[i] for p in q), 2)) for i in range(3)])
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/work/raw.blend', compress=False)      # test.py and fit.py can read this, so the limo is built only once
for n in ('nana-nitro', 'big-tuna', 'dj-coconut'):
    if n not in a: continue
    with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (n, n)) as (x, y): y.objects = x.objects; y.actions = [k for k in x.actions if k.endswith('Drive')]
    for o in y.objects: bpy.context.scene.collection.objects.link(o)
    rig = next(o for o in y.objects if o.type == 'ARMATURE'); rig.animation_data.use_nla = False; rig.animation_data.action = y.actions[0]; rig.animation_data.action_slot = y.actions[0].slots[0]; rig.location = C
    for o in y.objects: o.hide_render = not (o == rig or o.type == 'MESH' and o.find_armature() == rig)
VIEW = dict(hero=((-5.6, -7.4, 2.9), (0, -.15, .85), 50), front=((0, -10.5, 1.7), (0, 0, .95), 62), side=((11.5, 0, 1.6), (0, 0, .95), 50), chase=((0, 8.0, 3.7), (0, -2.6, .9), 26), rear=((-4.6, 7.4, 2.9), (0, .4, .9), 50), rear2=((4.4, 7.0, 3.2), (0, .7, 1.0), 50), top=((0, -.01, 14), (0, 0, 1), 60), face=((-1.6, -6.4, 1.7), (0, -2.8, .85), 62), low=((1.8, -6, .3), (0, 0, .6), 40),
            tub=((.9, 5.4, 2.7), (0, 2.1, 1.25), 60), tubside=((-3.6, 3.8, 2.3), (0, 2.1, 1.25), 60), cab=((-2.4, -3.6, 2.4), (0, -.7, 1.15), 45), window=((3.6, 1.4, 1.7), (.7, .75, 1.3), 60), wheel=((-3.4, -3.0, .9), (-1, -2.15, .5), 60), plate=((-.4, 5.6, 1.1), (0, 3.1, .75), 55), gaps=((3.4, 0, 1.3), (.76, -.1, .85), 50), hood=((-1.5, -4.6, 2.4), (0, -2.2, 1.1), 55), burrito=((10.6, -6.2, 2.0), (7, -2, .5), 50), strip=((9.5, 16, 2.6), (7, 9, 0), 40), statue=((-.9, -4.2, 1.55), (0, -2.8, 1.2), 75))
for v in a:
    if v in VIEW: quick(ROOT + '/work/look_%s.png' % v, *VIEW[v], size=size, samples=16)
print('RESULT done')
