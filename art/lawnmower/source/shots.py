"""Pictures. shots.py <scene,scene,..> [percent] [samples] [file]    They land in ../work, jpg.py makes the small ones in renders/.
Beach stage of the buggy: hero side rear face gnome bag deck full weapons weapons-back lods.   Coast map: coast freshcut chase."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
import json
ARGS = sys.argv[1:]
if ',' in ARGS[0]:
    me, base = open(os.path.abspath(__file__)).read(), sys.argv[:1]
    for one in ARGS[0].split(','): sys.argv = base + [one] + ARGS[1:]; Paint.images.clear(); exec(compile(me, __file__, 'exec'), {'__name__': 'shot', '__file__': __file__}); print('RESULT picture', one, flush=True)
    sys.exit(0)
a = sys.argv[1:]; NAME = a[0]; PCT = int(a[1]) if len(a) > 1 else 50; SPP = int(a[2]) if len(a) > 2 else 12; OUT = WORK; FILE = os.path.join(ROOT, a[3] if len(a) > 3 else 'lawnmower.blend')
D = bpy.data; COAST = {'coast': (2, 262), 'freshcut': (4, 430), 'chase': (3, 345)}; ran = random.Random(7); U = ran.uniform
# the staging helpers of the monster truck: bring, freeze, put, driver, camera, render, and the coast's height, crowd and cull
T_ = open(ART + '/monster-truck/source/shots.py', encoding='utf8').read(); c0 = T_.index("if NAME in COAST:"); c1 = T_.index('def truck('); c2 = T_.index('def camera('); c3 = T_.index('import time\nexec(')
exec(compile(T_[c0:c1], 'staging', 'exec')); exec(compile(T_[c2:c3], 'staging', 'exec'))
import time


def mower(M=Matrix(), who='nana-nitro', frame=10, parts=(), lod=0, **k):
    o, _ = bring(FILE, lambda n: not n.startswith(('Spot', 'QL', 'PROJ', 'Mower')) and (n.endswith('_LOD%d' % lod) if lod else 'LOD' not in n)); O = {q.name.split('.')[0].replace('_LOD%d' % lod, ''): q for q in o if q.type == 'MESH'}; root = D.objects.new('Mower root', None); ACT.objects.link(root)
    for q in O.values(): q.parent = root; q.matrix_parent_inverse = Matrix(); q.hide_render = q.hide_viewport = False
    bpy.context.view_layer.update(); pose(O, **k)
    if who: put(driver(who, frame), Matrix.Translation(C), root)
    if parts: put(armed(parts), Matrix(), root)
    root.matrix_world = M; return O


def armed(L):
    """These weapons in the places the game would choose, with the racks they need."""
    P = json.load(open(ROOT + '/places.json'))['parts']; s = open(ART + '/car-places/source/show.py', encoding='utf8').read(); g = {}; exec(open(ART + '/more-weapons/source/place_list.py', encoding='utf8').read(), g); sys.path.insert(0, ART + '/car-places/source'); from parts import NEW
    G = dict(globals(), P=P, _p=g, S=S, I4=Matrix(), T=lambda p=(0, 0, 0), r=(0, 0, 0): Matrix.Translation(p) @ Matrix.Rotation(radians(r[2]), 4, 'Z'), out=[], D=D); FILE_ = {n: f[:-6] for f, q in g['FILES'].items() for n in q}; FILE_.update(NEW); FILE_.update({'Coffin': 'last-weapons/sunscreen-slick', 'Cat': 'last-weapons/lightning-link', 'IroningBoard': 'last-weapons/ghost-cars', 'BabySeat': 'last-weapons/roof-tower'}); G['FILE'] = FILE_
    before = set(D.objects); exec(compile(s[s.index('def solve('):s.index('G=solve(L)')], 'show.py', 'exec'), G); got = G['solve'](L); assert got is not None; need = set()
    for n, i in zip(L, got):
        p = P[n]['places'][i]; need |= set(p.get('needs', ())); print('RESULT', n, '->', p['name'], p['at'])
        if n == 'SawFish': [G['part'](n, G['T'](h['at'], (0, 0, h['turn_z'])), .62) for h in P[n]['each']]
        else: G['part'](n, G['T'](p['at'], (0, 0, p['turn_z'])), .62)
    G['freeze']([x for x in G['bring']('lawnmower/lawnmower-racks.blend') if x.name.split('.')[0] in need]); D.batch_remove([o for o in set(D.objects) - before]); return G['out']


def buggy(M):
    if 'HERO BUGGY' in D.collections: c = D.collections['HERO BUGGY']
    else:
        with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (x, y): y.collections = ['HERO BUGGY']
        c = y.collections[0]
    for p in [S.collection, *S.collection.children_recursive]:
        if c.name in p.children: p.children.unlink(c)
    c.hide_render = c.hide_viewport = False; e = D.objects.new('buggy', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.matrix_world = M


def baled(look, M, frame=1):
    """A hay bale with its surfer in it."""
    with D.libraries.load(ART + '/surfers/crowd/surfer-crowd.blend') as (x, y): y.objects = ['surfer-crowd', 'surfer-%s_LOD0' % look]
    with D.libraries.load(ROOT + '/surfer-baled.blend') as (x, z): z.actions = ['Surfer_Baled']
    with D.libraries.load(ROOT + '/hay-bale.blend') as (x, h): h.objects = ['HayBale']
    r, o = y.objects; [ACT.objects.link(q) for q in (r, o)]; r.animation_data_clear(); r.animation_data_create().action = z.actions[0]; r.animation_data.action_slot = z.actions[0].slots[0]; g = o.vertex_groups['board'].index; import bmesh as bm_; k = bm_.new(); k.from_mesh(o.data); d_ = k.verts.layers.deform.verify(); bm_.ops.delete(k, geom=[v for v in k.verts if v[d_].get(g, 0) > .5], context='VERTS'); k.to_mesh(o.data); k.free()
    S.frame_set(frame); ms = freeze([o]); D.batch_remove([r, o]); put([*ms, h.objects[0].data], M)


if NAME in COAST: exec(open(ROOT + '/source/coast.py').read())
else: exec(open(ROOT + '/source/stage.py').read())
