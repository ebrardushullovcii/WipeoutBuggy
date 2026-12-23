"""Pictures on the coast map with the stage of last-weapons: same road, light, car and crowd. python coast.py <scene> [percent] [samples]    scenes are in scenes/, pictures land in work/"""
import os
import sys

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))
gpu_, home, source, last = gpu, HOME, SOURCE, LAST
name, percent, samples = (sys.argv[1:] + ['babies', '50', '16'][len(sys.argv) - 1:])[:3]
script = open(LAST + '/source/shot.py', encoding='utf8').read()
for a, b in (("CUT=ROOT+'/work/", "CUT=home+'/work/"), ("SCENE=open(SRC+'/shots/%s.py'%NAME)", "SCENE=open(source+'/scenes/%s.py'%NAME)"), ("OUT=ROOT+'/'+", "OUT=home+'/'+"), ("ART=os.path.dirname(ROOT);", "ART=os.path.dirname(ROOT);gpu=gpu_;")):
    assert a in script, a; script = script.replace(a, b)
sys.path.remove(SOURCE); sys.modules.pop('regions', None); __file__ = LAST + '/source/shot.py'; sys.argv = ['blender', '--', name, percent, samples]


def new_baby(who, clip_, f):
    """One of the new babies as frozen meshes, measured from the seat."""
    if not NEW:
        c, o = bring(home + '/tower-babies.blend', lambda n: n.startswith(('Baby_', 'Shot_')) and '_LOD' not in n); c.hide_render = True; NEW.update({x.name.split('.')[0]: x for x in o})
    return still([NEW['Baby_%s_Rig' % who], NEW['Baby_' + who]], clip_, f, NEW['Baby_%s_Rig' % who])


def new_shot(who, f=1): new_baby(who, 'Baby_Suck', 1) if not NEW else None; m = NEW['Shot_' + who].data; return [m]
def old_seat(W, level=4, baby=None, clip_='Baby_Suck', f=1):
    """The finished seat, empty or with one of the first six babies."""
    for n, o in W.items():
        if o.type == 'MESH' and n.startswith('Baby_'): o.hide_render = n != 'Baby_%s' % baby
    for n, l in (('Seat_Mobile', 2), ('Mobile_Toys', 2), ('Seat_Milk', 3), ('Seat_Crown', 4)): W[n].hide_render = level < l
    return piece(W['BabySeat'], clip_, f)


def tower(path, M, keep=lambda o: True):
    """A big tower, as its file opens."""
    with D.libraries.load(path) as (a, b): b.objects = a.objects
    o = [x for x in b.objects if x and x.type in ('MESH', 'EMPTY', 'ARMATURE')]
    for x in o: ACT.objects.link(x)
    bpy.context.view_layer.update()
    for x in o:
        if x.parent is None: x.matrix_world = M @ x.matrix_world
        if x.type == 'MESH' and not keep(x): x.hide_render = True
    return o


NEW = {}
exec(compile(script, 'shot.py', 'exec'))
