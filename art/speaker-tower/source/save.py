"""Writes speaker-tower.blend, parts.json and moves.json. The GLB files come from export.py.   python save.py"""
exec(compile(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/build.py').read(), 'build.py', 'exec'))
import tiers, moves, json
moves.setup(globals()); D = os.path.dirname(HERE); scn = bpy.context.scene; KEEP = dict(LOD1=.40, LOD2=.125)
EXTRA = [n for n in P if n.startswith('X_')]; COL = [n for n in P if '_Col_' in n]; VIS = [n for n in P if n not in EXTRA and n not in COL]; HIDDEN = [n for n in VIS if not P[n].get('shown', True)]
for n in HIDDEN: P[n].scale = (1, 1, 1)                # full size in the files, parts.json says which ones start hidden
def lighter(o, ratio):
    c = o.copy(); c.data = o.data.copy(); scn.collection.objects.link(c); n = tris(o)
    if n > 60:
        m = c.modifiers.new('d', 'DECIMATE'); m.ratio = max(ratio, min(1, (150 if ratio < .3 else 60) / n)); m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); c.modifiers.clear(); c.data = me
    return c
SETS = {'': {n: P[n] for n in VIS + EXTRA}}
for tag, ratio in KEEP.items():
    L = {n: lighter(P[n], ratio) for n in VIS + EXTRA}
    for n, c in L.items(): c.name = n + '_' + tag; c.parent = L[P[n].parent.name] if P[n].parent else None; c.data.name = c.name
    SETS[tag] = L
def coll(name, obs):
    c = bpy.data.collections.new(name); scn.collection.children.link(c)
    for o in obs:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
    return c
for n in P: P[n].data.name = n
coll('Base tower', [P[n] for n in VIS if n.startswith('MV_')]); coll('Big Talk', [P[n] for n in VIS if n[0] == 'B']); coll('Audiobook', [P[n] for n in VIS if n[0] == 'A']); CX = coll('Extras', [P[n] for n in EXTRA]); CC = coll('Collision', [P[n] for n in COL]); CL = {t: coll('Lighter ' + t, SETS[t].values()) for t in KEEP}
mixes = [(a, b) for a in range(7) for b in range(7) if tiers.legal(a, b)]; on = {m: [n for n in tiers.visible(*m)] for m in mixes}; seen = lambda m: [n for n in on[m] if n not in HIDDEN and (not n.startswith('MV_Sheet_') or n == 'MV_Sheet_Nobody')]
def change(p, k):
    now, was = (set(on[(q, 0) if p == 'B' else (0, q)]) for q in (k, k - 1)); return dict(show=sorted(now - was), hide=sorted(was - now))
r4 = lambda v, d=4: [round(x, d) for x in v]
def part(n):
    o = P[n]; return dict(parent=o.parent.name if o.parent else None, position=r4(o.location), pivot_on_the_tower=r4(o['pivot']), rotation_wxyz=r4(o.rotation_quaternion, 5), **({'starts_hidden': True} if n in HIDDEN else {}))
info = dict(units='metres, Z up, front -Y, origin on the ground in the middle', base=on[(0, 0)],
    rule='A part shows if both paths show it. Start with base, apply Big Talk 1 upwards, then Audiobook 1 upwards. A part that one path has hidden stays hidden. Or read the finished list in visible. Parts with starts_hidden (hands in other shapes, the cassette in his hand) show only while a move gives them a scale above 0.01. Of the sheets show one at a time.',
    big_talk={k: change('B', k) for k in range(1, 7)}, audiobook={k: change('A', k) for k in range(1, 7)}, sheets=tiers.SHEETS, raised=dict(parts=list(tiers.LIFTED), from_big_talk=5, metres=4.0),
    visible={'%d,%d' % m: on[m] for m in mixes}, triangles={'%d,%d' % m: [sum(tris(SETS[t][n]) for n in seen(m)) for t in ('', 'LOD1', 'LOD2')] for m in mixes},
    parts={n: part(n) for n in VIS}, extras={n: dict(parent=P[n].parent.name if P[n].parent else None, position=[0, 0, 0] if not P[n].parent else r4(P[n].location), triangles=[tris(SETS[t][n]) for t in ('', 'LOD1', 'LOD2')]) for n in EXTRA}, collision={n: dict(shape=P[n]['collision'], when='always' if n == 'MV_Col_Stage' else 'always, %s m higher from Big Talk 5 on' % 4) for n in COL})
json.dump(info, open(D + '/parts.json', 'w'), indent=1); mv = moves.export(); json.dump(dict(fps=moves.FPS, moves=mv), open(D + '/moves.json', 'w'), separators=(',', ':'))
for i, n in enumerate(q for q in EXTRA if not P[q].parent):
    for S in SETS.values(): S[n].location = (9 + 2.4 * i, -6, 1)      # next to him in the .blend, export.py puts them back to 0
for q in [*SETS.values(), {n: P[n] for n in COL}]:
    for o in q.values():
        for k in ('pivot', 'rest', 'shown'):
            if k in o: del o[k]
t = bpy.data.texts.new('show_tier.py'); t.write("# Set the two tiers and press Run (Alt+P)\nBIG_TALK, AUDIOBOOK = 0, 0\nSHEET = 'Nobody'\nimport bpy, json\n" + open(HERE + '/tiers.py').read() + """
J = json.load(open(bpy.path.abspath('//parts.json')))['parts']
if not legal(BIG_TALK, AUDIOBOOK): print('Not a legal mix in the game')
for n, rule in PARTS:
    o = bpy.data.objects[n]; o.hide_viewport = o.hide_render = not rule(BIG_TALK, AUDIOBOOK) or bool(J[n].get('starts_hidden')) or (n in SHEETS and n != 'MV_Sheet_' + SHEET)
for n in LIFTED: bpy.data.objects[n].location.z = J[n]['position'][2] + lift(BIG_TALK, AUDIOBOOK)
""")
t = bpy.data.texts.new('play_move.py'); t.write('''# Puts one move on the timeline: set the name, press Run, press Space. NAME = '' clears it. Run show_tier.py first
NAME = 'idle'; BIG_TALK = 0
import bpy, json
s = bpy.context.scene; J = json.load(open(bpy.path.abspath('//moves.json'))); I = json.load(open(bpy.path.abspath('//parts.json'))); O = bpy.data.objects
up = lambda n: I['raised']['metres'] if n in I['raised']['parts'] and BIG_TALK >= I['raised']['from_big_talk'] else 0
for n, p in I['parts'].items():
    o = O[n]; o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; o.location = p['position']; o.location.z += up(n); o.rotation_quaternion = p['rotation_wxyz']; o.scale = (1, 1, 1)
    if p.get('starts_hidden'): o.scale = (.001,) * 3; o.hide_viewport = not any(q.startswith(n[:3]) and not O[q].hide_viewport for q in I['parts'] if 'Forearm' in q)
if NAME:
    m = J['moves'][NAME]; s.render.fps = 30; s.frame_start = 1; s.frame_end = 1 + int(m['seconds'] * 30)
    for n, p in m['parts'].items():
        for c, prop in (('position', 'location'), ('rotation_wxyz', 'rotation_quaternion'), ('scale', 'scale')):
            for k in p.get(c, []):
                setattr(O[n], prop, k[1:])
                if c == 'position': O[n].location.z += up(n)
                O[n].keyframe_insert(prop, frame=1 + k[0] * 30)
''')
first = set(seen((0, 0)))
for n in VIS: P[n].hide_viewport = P[n].hide_render = n not in first
for c in (CC, CX, *CL.values()): c.hide_viewport = c.hide_render = True
for sc in bpy.data.screens:
    for a in sc.areas:
        if a.type == 'VIEW_3D': v = a.spaces.active; v.shading.type = 'MATERIAL'; v.overlay.show_relationship_lines = False; v.region_3d.view_distance = 34; v.region_3d.view_location = Z * 8; v.region_3d.view_rotation = V((-9, -22, 5)).to_track_quat('Z', 'Y')
for i in bpy.data.images:                                  # no folder names of this computer in a public file
    if i.source == 'FILE' and not i.packed_file: i.pack()
    if i.packed_file:
        i.filepath = i.filepath_raw = '//' + i.name
        for q in i.packed_files: q.filepath = '//' + i.name
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=D + '/speaker-tower.blend', compress=True)
T = info['triangles']; print('OUT base', T['0,0'], 'heaviest', max(T.items(), key=lambda q: q[1][0]), 'lod1', max(q[1] for q in T.values()), 'lod2', max(q[2] for q in T.values()), {k: v['triangles'] for k, v in info['extras'].items()})
