"""Writes urchin-tower.blend, parts.json, moves.json and the GLBs (not in Git): python save.py"""
import json
import os
import sys

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/build.py', encoding='utf8').read())
import kit                                                                 # noqa: E402
from kit import _load                                                      # noqa: E402
L = _load('lighter', HERE + '/lighter.py')
s = bpy.context.scene
s.render.fps = 30
for o in P.values():
    if o.type == 'MESH': o.data.validate(clean_customdata=False)
LIGHT = {'LOD1': (1, .40, .12), 'LOD2': (2, .125, .40)}
SOLID = [n for n in P if '_Col_' in n]
TREE = [n for n in P if n not in SOLID]
SETS = {'': {n: P[n] for n in TREE}}
FACE = {'AO_Eye_L', 'AO_Eye_R', 'AO_Mouth', 'AO_Mouth_Oh', 'AO_Lid_L', 'AO_Lid_R', 'AO_LidLow_L', 'AO_LidLow_R', 'AO_Brow_L', 'AO_Brow_R', 'AO_Body', 'AO_Plate', 'AO_Days', 'P6_Sign', 'S3_SisterLids'}       # what you look at keeps more
for tag, (level, share, least) in LIGHT.items():
    own = {}
    for n in TREE:
        o = P[n]
        if o.type == 'MESH': c = L.lighter(o, share * (1.6 if n in FACE else 1), 0 if n in FACE else least, 60 if level == 1 else 30, level)
        else:
            c = o.copy()
            s.collection.objects.link(c)
        c.name = n + '_' + tag
        if c.data: c.data.name = c.name
        own[n] = c
    for n in TREE: own[n].parent = own[P[n].parent.name] if P[n].parent else None
    SETS[tag] = own
for n, o in P.items():
    if o.data: o.data.name = n

mesh_names = [n for n in TREE if P[n].type == 'MESH']
on = {m: set(tiers.visible(*m)) for m in tiers.MIXES}
count = {m: [sum(L.count(S[n]) for n in on[m]) for S in SETS.values()] for m in tiers.MIXES}


def change(path, k):
    now, was = (on[(q, 0) if path == 'a' else (0, q)] for q in (k, k - 1))
    return dict(show=sorted(now - was), hide=sorted(was - now))


r4 = lambda v: [round(x, 4) for x in v]
info = dict(
    units='metres, Z up, front -Y, origin on the ground in the middle',
    rule='A part shows if both paths show it. Start with base, apply Playtime 1 upwards, then Sharp lessons 1 upwards. A part that one path has hidden stays hidden. visible has the answer for every mix.',
    base=tiers.visible(0, 0), playtime={k: change('a', k) for k in range(1, 7)}, sharp_lessons={k: change('b', k) for k in range(1, 7)},
    AO_Lift_height={'%d,%d' % m: tiers.lift(*m) for m in tiers.MIXES}, visible={'%d,%d' % m: tiers.visible(*m) for m in tiers.MIXES}, triangles={'%d,%d' % m: count[m] for m in tiers.MIXES},
    parts={n: dict(parent=P[n].parent.name if P[n].parent else None, position=r4(moves.REST[n]), pivot_on_the_base_tower=r4(P[n]['pivot']), scale_at_rest=moves.SCALE[n], mesh=P[n].type == 'MESH') for n in TREE},
    collision={n: dict(shape='convex', parent=P[n].parent.name, when=P[n]['when']) for n in SOLID},
    child_leaves=dict(at=[0, -5.0, 3.05], parent='AO_Lift', move='send', seconds=.9), slide_path=[r4(p) for p in SLIDE],
    sleeping_cap=dict(parent='AO_Body', position=[0, -.35, 5.75], tilt_forward_degrees=22.8, opening_radius=2.15, height=3.6, hide=['AO_Bun']))
json.dump(info, open(HOME + '/parts.json', 'w'), indent=1)
json.dump(dict(fps=moves.FPS, moves=moves.export()), open(HOME + '/moves.json', 'w'), separators=(',', ':'))

for S in list(SETS.values()) + [{n: P[n] for n in SOLID}]:
    for o in S.values():
        for k in list(o.keys()): del o[k]
for n in ('hidden',):                                                      # what only a move shows is small until then
    for S in SETS.values():
        for q, o in S.items(): o.scale = (moves.SCALE[q],) * 3


def paths():
    for q, a in (('Base tower', 'AO_'), ('Playtime', 'P'), ('Sharp lessons', 'S')): L.folder(q, [P[n] for n in TREE if n.startswith(a)])
    L.folder('Collision', [P[n] for n in SOLID], False)
    for tag in LIGHT: L.folder('Lighter ' + tag, SETS[tag].values(), False)


paths()
t = bpy.data.texts.new('show_tier.py')
t.write('# Set the two tiers and press Run (Alt+P)\nPLAYTIME, SHARP_LESSONS = 0, 0\nimport bpy\n' + open(HERE + '/tiers.py', encoding='utf8').read() + '''

if not legal(PLAYTIME, SHARP_LESSONS): print('Not a legal mix in the game')
for n, rule in PARTS:
    o = bpy.data.objects[n]
    o.hide_viewport = o.hide_render = not rule(PLAYTIME, SHARP_LESSONS)
bpy.data.objects['AO_Lift'].location.z = lift(PLAYTIME, SHARP_LESSONS)
''')
t = bpy.data.texts.new('play_move.py')
t.write('''# Puts one move on the timeline: set the name, press Run, press Space. NAME = '' clears it
NAME = 'idle'
THRONE = False      # True at Sharp lessons 6
import bpy, json
s, O = bpy.context.scene, bpy.data.objects
moves = json.load(open(bpy.path.abspath('//moves.json')))['moves']
height = O['AO_Lift'].location.z
for n, p in json.load(open(bpy.path.abspath('//parts.json')))['parts'].items():
    o = O[n]
    o.animation_data_clear()
    o.rotation_mode = 'QUATERNION'
    o.location, o.rotation_quaternion, o.scale = p['position'], (1, 0, 0, 0), (p['scale_at_rest'],) * 3
O['AO_Lift'].location.z = height
if NAME:
    m = moves[NAME]
    s.render.fps, s.frame_start, s.frame_end = 30, 1, 1 + int(m['seconds'] * 30)
    for n, p in m['parts'].items():
        if n == 'AO_Rock' and THRONE or n.endswith(' (throne)') and not THRONE: continue
        o = O[n.split(' ')[0]]
        for c, prop in (('position', 'location'), ('rotation_wxyz', 'rotation_quaternion'), ('scale', 'scale')):
            for k in p.get(c, []):
                setattr(o, prop, k[1:])
                o.keyframe_insert(prop, frame=1 + k[0] * 30)
''')
base = on[(0, 0)]
for n in mesh_names: P[n].hide_viewport = P[n].hide_render = n not in base
for a in bpy.data.screens:
    for v in a.areas:
        if v.type == 'VIEW_3D':
            v = v.spaces.active
            v.shading.type = 'MATERIAL'
            v.overlay.show_relationship_lines = False
            v.region_3d.view_distance, v.region_3d.view_location = 34, Z * 7
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/urchin-tower.blend')
print('OUT base', count[(0, 0)], 'heaviest', max(count.items(), key=lambda q: q[1][0]), 'parts', len(mesh_names))
for S in SETS.values():
    for o in S.values(): o.hide_viewport = o.hide_render = False
for tag, S in SETS.items(): L.export('%s/urchin-tower%s.glb' % (HOME, '-' + tag.lower() if tag else ''), list(S.values()))
L.export(HOME + '/urchin-tower-collision.glb', [P[n] for n in SOLID], materials='NONE')
print('OUT saved urchin-tower')
