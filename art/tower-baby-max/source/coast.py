"""Pictures on the coast map with the stage of last-weapons: same road, light, car and crowd. python coast.py <scene> [percent] [samples]    scenes are in scenes/, pictures land in work/"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); exec(compile(open(HERE + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))
gpu_, home, source, babies_home = gpu, HOME, SOURCE, BABIES_HOME
name, percent, samples = (sys.argv[1:] + ['next-to-the-others', '50', '16'][len(sys.argv) - 1:])[:3]
script = open(LAST + '/source/shot.py', encoding='utf8').read()
for a, b in (("CUT=ROOT+'/work/", "CUT=home+'/work/"), ("SCENE=open(SRC+'/shots/%s.py'%NAME)", "SCENE=open(source+'/scenes/%s.py'%NAME)"), ("OUT=ROOT+'/'+", "OUT=home+'/'+"), ("ART=os.path.dirname(ROOT);", "ART=os.path.dirname(ROOT);gpu=gpu_;")):
    assert a in script, a; script = script.replace(a, b)
FILES = {'Max': home + '/tower-baby-max.blend', 'Whistler': os.path.dirname(home) + '/tower-baby-whistler/tower-baby-whistler.blend', 'Glare': babies_home + '/tower-babies.blend', 'Gurgle': babies_home + '/tower-babies.blend'}; LOADED = {}
SEAT_LEVELS = (('Seat_Mobile', 2), ('Mobile_Toys', 2), ('Seat_Milk', 3), ('Seat_Crown', 4))


def load(who):
    if FILES[who] not in LOADED:
        c, o = bring(FILES[who], lambda n: n.startswith(('Baby_', 'Shot_')) and '_LOD' not in n); c.hide_render = True; LOADED[FILES[who]] = {x.name.split('.')[0]: x for x in o}
    return LOADED[FILES[who]]


def new_baby(who, clip_, f):
    """One of the newer babies as frozen meshes, measured from the seat."""
    o = load(who); rig = o['Baby_%s_Rig' % who]; return still([rig, o['Baby_' + who]], clip_, f, rig)


def old_seat(W, level=4, baby=None, clip_='Baby_Suck', f=1):
    """The finished seat, empty or with one of the first six babies."""
    for n, o in W.items():
        if o.type == 'MESH' and n.startswith('Baby_'): o.hide_render = n != 'Baby_%s' % baby
    for n, l in SEAT_LEVELS: W[n].hide_render = level < l
    return piece(W['BabySeat'], clip_, f)


def tower(path, M, keep=lambda n: True):
    """A big tower. keep(name) says which of its meshes show."""
    with D.libraries.load(path) as (a, b): b.objects = a.objects
    o = [x for x in b.objects if x and x.type in ('MESH', 'EMPTY', 'ARMATURE')]
    for x in o: ACT.objects.link(x)
    bpy.context.view_layer.update()
    for x in o:
        if x.parent is None: x.matrix_world = M @ x.matrix_world
        if x.type == 'MESH': x.hide_render = not keep(x.name)


# shot.py brings its own regions module and its own command line
sys.path.remove(SOURCE); sys.modules.pop('regions', None); __file__ = LAST + '/source/shot.py'; sys.argv = ['blender', '--', name, percent, samples]
exec(compile(script, 'shot.py', 'exec'))
