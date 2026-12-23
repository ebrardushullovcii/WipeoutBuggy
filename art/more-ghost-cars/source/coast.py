"""Pictures on the coast map with the stage of last-weapons: same road, light, car and crowd. python coast.py <scene> [percent] [samples]    scenes are in scenes/, pictures land in work/"""
import os
import sys

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec')); exec(compile(open(HERE + '/cars.py', encoding='utf8').read(), 'cars.py', 'exec'))
gpu_, home, here, NEW_CARS = gpu, HOME, HERE, dict(CARS, monster=dict(file='monster-truck/monster-truck.blend'))
name, percent, samples = (ARGS + ['ghosts', '50', '16'][len(ARGS):])[:3]
script = open(LAST + '/source/shot.py', encoding='utf8').read()
for a, b in (("CUT=ROOT+'/work/", "CUT=home+'/work/"), ("SCENE=open(SRC+'/shots/%s.py'%NAME)", "SCENE=open(here+'/scenes/%s.py'%NAME)"), ("OUT=ROOT+'/'+", "OUT=home+'/'+"), ("ART=os.path.dirname(ROOT);", "ART=os.path.dirname(ROOT);gpu=gpu_;")):
    assert a in script, a; script = script.replace(a, b)
__file__ = LAST + '/source/shot.py'; sys.argv = ['blender', '--', name, percent, samples]; NEW = {}


def ghost(root, car, q, a, sheet, clip_, f):
    """A ghost with its wheels on the road at q, turned by a. root: an object of either file."""
    M = Matrix.Translation(on(q, .10)) @ tilt(q.x, q.y) @ T(r=(0, 0, a)); out = []
    for m in piece(root, clip_, f):
        if sheet != 'White' and any(s and 'Sheet' in s.name for s in m.materials):
            c = next(x for x in m.materials if 'Sheet' in x.name).copy(); i = D.images.load(LAST + '/source/maps/Sheet_%s.png' % sheet, check_existing=True); [setattr(x, 'image', i) for x in c.node_tree.nodes if x.type == 'TEX_IMAGE']; m = m.copy(); m.materials.clear(); m.materials.append(c)
        out.append(m)
    put(out, M)
    with D.libraries.load(ART + '/' + NEW_CARS[car]['file']) as (x, y): y.objects = [n for n in x.objects if n in ('Wheel_FL', 'Wheel_FR', 'Wheel_RL', 'Wheel_RR', 'Truck')]
    for o in y.objects: ACT.objects.link(o)
    bpy.context.view_layer.update(); W_ = [(o.data, o.matrix_world.copy()) for o in y.objects if o.type == 'MESH']; D.batch_remove(y.objects); [put([m], M @ w) for m, w in W_]


def new_ghosts():
    c, o = bring(home + '/more-ghost-cars.blend', lambda n: n.startswith(('Ghost', 'Puff_Spot')) and '_LOD' not in n); c.hide_render = True; return {x.name.split('.')[0]: x for x in o}


exec(compile(script, 'shot.py', 'exec'))
