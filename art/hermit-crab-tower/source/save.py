"""Builds everything and writes ../hermit-crab-tower.blend, ../parts.json and ../moves.json:   python save.py"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
from build import *  # noqa: E402,F403
import moves  # noqa: E402
import tiers  # noqa: E402
from unstick import unstick  # noqa: E402

scn = bpy.context.scene
bpy.context.view_layer.update()
unstick(P, tiers.together)
moves.setup(P)
moves.settle(P, 'hut')
KEEP = {'LOD1': .44, 'LOD2': .15}
LOOSE = [n for n in P if n not in dict(tiers.PARTS) and n not in ('HC_Root', 'HC_Frame', 'HC_House')]
r4 = lambda q: [round(x, 4) + 0. for x in q]

# ---- collision: simple closed shapes. The legs have none, so that every car drives through ----------------------------------------------
COL = {}


def solid(name, lo, hi, parent, when, cut=.0):
    """A box with its upright edges cut off."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    c = cut
    ring_ = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)] if c else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    n = len(ring_)
    me = bpy.data.meshes.new(name)
    piv = V(P[parent]['pivot'])
    me.from_pydata([V((x, y, z)) - piv for z in (z0, z1) for x, y in ring_], [], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
    o = bpy.data.objects.new(name, me)
    scn.collection.objects.link(o)
    o.parent = P[parent]
    o.display_type = 'WIRE'
    COL[name] = (o, parent, when)


solid('HC_Col_Body', (-3.1, -2.9, 4.65), (3.1, 3.2, 8.0), 'HC_Body', 'always', 1.0)
solid('HC_Col_Hut', (-2.6, -1.5, 6.6), (2.6, 4.2, 14.2), 'HC_House', 'house hut')
solid('HC_Col_Villa', (-4.6, -1.6, 7.6), (4.6, 5.2, 14.2), 'HC_House', 'house villa')
solid('HC_Col_Hotel', (-4.5, -2.6, 8.0), (4.5, 5.0, 22.2), 'HC_House', 'house hotel')
solid('HC_Col_Van', (-3.4, -1.9, 4.65), (3.4, 6.6, 11.0), 'HC_House', 'house van')
solid('HC_Col_Parcel', (-3.55, -1.8, 5.0), (3.55, 5.35, 19.0), 'HC_House', 'house parcel')
solid('HC_Col_Post', (-.2, -.2, 0), (.2, .2, 5.0), 'HC_Post', 'with HC_Post')

# ---- lighter versions -------------------------------------------------------------------------------------------------------------------


def lighter(o, ratio):
    c = o.copy()
    if o.type != 'MESH':
        scn.collection.objects.link(c)
        return c
    c.data = o.data.copy()
    scn.collection.objects.link(c)
    n = tris(o)
    if n > 40:
        m = c.modifiers.new('d', 'DECIMATE')
        m.ratio = max(ratio, min(1, (110 if ratio < .3 else 60) / n))
        m.use_collapse_triangulate = True
        me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        c.modifiers.clear()
        c.data = me
    return c


SETS = {'': dict(P)}
for tag, ratio in KEEP.items():
    L = {n: lighter(P[n], ratio) for n in P}
    for n, c in L.items():
        c.name = n + '_' + tag
        c.parent = L[P[n].parent.name] if P[n].parent else None
        if c.type == 'MESH': c.data.name = c.name
    SETS[tag] = L


def coll(name, obs):
    c = bpy.data.collections.new(name)
    scn.collection.children.link(c)
    for o in obs:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
    return c


ladder_ = [n for n in P if n[0] == 'P' and n[1].isdigit() and n not in LOOSE]
moving_ = [n for n in P if n[0] == 'M' and n[1].isdigit() and n not in LOOSE]
coll('Base tower', [P[n] for n in P if n not in ladder_ + moving_ + LOOSE])
coll('Property ladder', [P[n] for n in ladder_])
coll('Always moving', [P[n] for n in moving_])
coll('Loose pieces', [P[n] for n in LOOSE])
CC = coll('Collision', [o for o, _, _ in COL.values()])
CL = {t: coll('Lighter ' + t, SETS[t].values()) for t in KEEP}
for n, o in P.items():
    if o.type == 'MESH' and o.data.users == 1: o.data.name = n

# ---- parts.json -------------------------------------------------------------------------------------------------------------------------
MIX = tiers.MIXES
on = {m: set(tiers.visible(*m)) for m in MIX}
count = lambda t, names: sum(tris(SETS[t][n]) for n in names if P[n].type == 'MESH')


def change(path, k):
    now, was = (on[(k, 0)], on[(k - 1, 0)]) if path == 'P' else (on[(0, k)], on[(0, k - 1)])
    return dict(show=sorted(now - was), hide=sorted(was - now))


HOUSES = ('hut', 'villa', 'hotel', 'van', 'parcel')
places = {}
for h in HOUSES:
    moves.settle(P, h)
    places[h] = {n: dict(position=r4(P[n].location), scale=r4(P[n].scale)) for n in ('P2_Chimney', 'HC_KO_Shutter')}
moves.settle(P, 'hut')
info = dict(
    units='metres, Z up, front -Y, origin on the ground in the middle',
    base=tiers.visible(0, 0),
    rule='Take the list under visible for the two tiers. property_ladder and always_moving say what changes from one tier to the next on that path alone. house and mode follow from the two tiers.',
    property_ladder={k: change('P', k) for k in range(1, 7)}, always_moving={k: change('M', k) for k in range(1, 7)},
    visible={'%d,%d' % m: tiers.visible(*m) for m in MIX},
    house={'%d,%d' % m: tiers.house(*m) for m in MIX}, mode={'%d,%d' % m: tiers.mode(*m) for m in MIX},
    places=places,
    only_in_moves={'HC_Cloth': ['home', 'rise', 'settle'], 'HC_KO_Shutter': ['knocked_out', 'revive'], 'HC_Mouth_Wow': 'scale in the keys', 'HC_Mouth_Breath': 'scale in the keys', 'M6_Tape_Mouth': ['ship'], 'M6_FX_Tape': ['ship']},
    loose={n: count('', [n]) for n in LOOSE},
    triangles={'%d,%d' % m: [count(t, on[m]) for t in ('', 'LOD1', 'LOD2')] for m in MIX},
    parts={n: dict(parent=o.parent.name if o.parent else None, position=r4(o.location), pivot_on_the_tower=r4(o['pivot'])) for n, o in P.items()},
    legs=dict(what='To put a foot on uneven ground: take the foot from feet in moves.json (x, y, height, pitch in degrees, in HC_Root), add the height of the ground there, and solve the two joints. The knee bends to the side of pole. Ankle = foot + ankle_height.',
              thigh=THIGH, shin=SHIN, ankle_height=ANKLE, hip_in_HC_Body={l: r4(HIP[l] - BODY) for l in LEGS}, pole_from_hip={l: r4(POLE(l)) for l in LEGS}, foot_standing={l: r4(STAND[l]) for l in LEGS}, longest_reach=round((THIGH + SHIN) * .999, 3)),
    eyes=dict(lids=['HC_Lid_L', 'HC_Lid_R'], shut_degrees_about_X=moves.LID_SHUT, eyeballs=['HC_Eye_L', 'HC_Eye_R'], radius=EYE_R),
    wheels=dict(radius=WHEEL_R, names=['M3_Wheel_' + n for n in WHEEL], degrees_per_metre=round(360 / moves.ROLL, 3)),
    collision={n: dict(parent=p, when=w) for n, (o, p, w) in COL.items()},
    nightcap=json.load(open(HERE + '/nightcap.json')))
json.dump(info, open(D + '/parts.json', 'w'), indent=1)
json.dump(dict(keys_per_second=moves.FPS, twice_as_many_in=moves.QUICK, what='Position, rotation and scale of each part inside its parent. Keys: seconds first. A single key holds for the whole move. Play parts and the entry of modes that fits. HC_KO_Shutter: scale times the one in places. Parts that the tier hides stay hidden.', moves=moves.export()), open(D + '/moves.json', 'w'), separators=(',', ':'))

# ---- the .blend -------------------------------------------------------------------------------------------------------------------------
for q in SETS.values():
    for o in q.values():
        if 'pivot' in o: del o['pivot']
bpy.ops.object.select_all(action='DESELECT')
src = open(HERE + '/tiers.py').read()
t = bpy.data.texts.new('show_tier.py')
t.write('''# Set the two tiers and press Run (Alt+P)
PROPERTY, MOVING = 0, 0
import bpy, json
''' + src + '''
if not legal(PROPERTY, MOVING): print('Not a legal mix in the game')
on = visible(PROPERTY, MOVING)
J = json.load(open(bpy.path.abspath('//parts.json')))
for n, p in J['places'][house(PROPERTY, MOVING)].items():
    bpy.data.objects[n].location, bpy.data.objects[n].scale = p['position'], p['scale']
for n in J['parts']:
    o = bpy.data.objects[n]
    o.hide_viewport = o.hide_render = o.type == 'MESH' and n not in on
''')
t = bpy.data.texts.new('play_move.py')
t.write('''# Puts one move on the timeline: set the name and the mode (legs, hotel, van, parcel), press Run, press Space. NAME = '' clears it
NAME, MODE = 'walk', 'legs'
import bpy, json
s, O = bpy.context.scene, bpy.data.objects
J, R = (json.load(open(bpy.path.abspath('//%s.json' % n))) for n in ('moves', 'parts'))
for n, p in R['parts'].items():
    o = O[n]
    o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; o.location = p['position']; o.rotation_quaternion = (1, 0, 0, 0); o.scale = (1, 1, 1)
house = {'legs': 'hut'}.get(MODE, MODE)
for n, p in R['places'][house].items(): O[n].location, O[n].scale = p['position'], p['scale']
for n in ('HC_Mouth_Wow', 'HC_Mouth_Breath'): O[n].hide_viewport = not NAME
for n, w in R['only_in_moves'].items():
    if isinstance(w, list): O[n].hide_viewport = O[n].hide_render = NAME not in w
if NAME:
    m = J['moves'][NAME]
    s.render.fps = 30; s.frame_start = 1; s.frame_end = 1 + round(m['seconds'] * 30)
    for n, p in {**m['parts'], **m['modes'][MODE]}.items():
        for c, prop in (('position', 'location'), ('rotation_wxyz', 'rotation_quaternion'), ('scale', 'scale')):
            for k in p.get(c, []):
                v = k[1:]
                if n == 'HC_KO_Shutter': v = [a * b for a, b in zip(v, R['places'][house][n]['scale'])]
                setattr(O[n], prop, v); O[n].keyframe_insert(prop, frame=1 + k[0] * 30)
''')
show = on[(0, 0)]
for n, o in P.items(): o.hide_viewport = o.hide_render = o.type == 'MESH' and n not in show
for tag in KEEP:
    for o in SETS[tag].values(): o.hide_render = True
for c in [CC, *CL.values()]: c.hide_viewport = c.hide_render = True
for i in bpy.data.images:                                      # no folder names of this computer in a public file
    if i.source == 'FILE' and not i.packed_file: i.pack()
    i.filepath = i.filepath_raw = '//' + i.name
    for q in i.packed_files: q.filepath = '//' + i.name
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=D + '/hermit-crab-tower.blend', compress=True)
T = info['triangles']
print('OUT base', T['0,0'], 'heaviest', sorted(T.items(), key=lambda q: -q[1][0])[:6])
print('OUT share', [round(sum(v[k] for v in T.values()) / sum(v[0] for v in T.values()), 3) for k in (1, 2)], 'loose', info['loose'])
