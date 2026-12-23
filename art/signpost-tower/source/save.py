"""Writes ../signpost-tower.blend, ../parts.json and ../moves.json: every part, two lighter versions, the collision shapes and the loose pieces. python save.py"""
import json
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/pieces.py', encoding='utf8').read())
import moves                                                                         # noqa: E402

moves.setup(globals())
s = bpy.context.scene
# share of the triangles, and the smallest loose bit that stays, in metres
LIGHTER = {'LOD1': (.45, .10), 'LOD2': (.155, .32)}
PIECE_SHARE = {'LOD1': .33, 'LOD2': .11}
# what you look at keeps more of its triangles than the rest
DEAR = {'NB_Eye_L': 1.8, 'NB_Eye_R': 1.8, 'NB_Mouth': 1.8, 'NB_Mouth_Talk': 1.8, 'NB_Lid_L': 1.5, 'NB_Lid_R': 1.5, 'NB_Brow_L': 1.6, 'NB_Brow_R': 1.6, 'NB_Big': 1.8, 'NB_Head': 1.2, 'NB_Body': 1.5, 'NB_Map': 2, 'NB_KO_Sign': 2, 'S3_Carousel': 1.2, 'R6_Clock': 1.2, 'NB_Tusk': .7}
WHOLE = ('NB_Eye_L', 'NB_Eye_R', 'NB_Mouth', 'NB_Mouth_Talk', 'NB_Map', 'NB_Cord_L', 'NB_Cord_R')            # no loose bits thrown away here


def islands(bm):
    seen = set()
    for first in bm.verts:
        if first in seen: continue
        seen.add(first); group = [first]
        for v in group:
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen: seen.add(w); group.append(w)
        yield group


ROOF = (17 * 7, 17 * 4)


def stripes(mesh, far):
    """The striped roof, 33 points around and 7 up: one flat strip for each colour, and half the rows when far. Simplifying it freely would mix the colours."""
    bm = bmesh.new(); bm.from_mesh(mesh)
    roof = next(g for g in islands(bm) if len(g) == 33 * 7)
    edges = {e for v in roof for e in v.link_edges if len(e.link_faces) == 2}
    uv = bm.loops.layers.uv.active
    colour = lambda f: tuple(int(8 * sum(l[uv].uv[k] for l in f.loops) / len(f.loops)) for k in (0, 1))       # which tile of the paint
    rows, gone = (5.60, 5.55, 4.0, 2.35, 1.05, .55, .40), []                          # how far out each row is, from the rim to the top
    for e in edges:
        f, g = e.link_faces
        out = max(v.co.xy.length for v in e.verts)
        if abs(f.calc_center_median().xy.length - g.calc_center_median().xy.length) < .1:
            if colour(f) == colour(g): gone.append(e)                  # the middle of a strip
        elif far and min(range(7), key=lambda k: abs(rows[k] - out)) % 2: gone.append(e)
    bmesh.ops.dissolve_edges(bm, edges=gone, use_verts=True)
    bm.to_mesh(mesh); bm.free()


def lighter(o, share, smallest):
    """A copy of one part with fewer triangles. Loose bits that are too small to see go first."""
    c = o.copy()
    s.collection.objects.link(c)
    if o.type == 'EMPTY': return c
    c.data = o.data.copy()
    full = tris(o)
    if o.name not in WHOLE:
        bm = bmesh.new(); bm.from_mesh(c.data); gone = []
        for g in islands(bm):
            size = sorted(max(v.co[k] for v in g) - min(v.co[k] for v in g) for k in range(3))
            if size[2] < smallest and size[0] > .004: gone += g                      # a picture has no thickness, but it is what you read
        if len(gone) < len(bm.verts) * .8: bmesh.ops.delete(bm, geom=gone, context='VERTS')
        bm.to_mesh(c.data); bm.free()
    if o.name == 'S3_Carousel': stripes(c.data, smallest > .2)
    words = c.data.copy()                                                            # pictures and words stay whole, only the shapes under them get simpler
    for mesh_, keep in ((c.data, False), (words, True)):
        bm = bmesh.new(); bm.from_mesh(mesh_); bm.normal_update(); gone = []
        for g in islands(bm):
            n = g[0].link_faces[0].normal if g[0].link_faces else Z
            flat = len(g) <= 12 and all(abs((v.co - g[0].co).dot(n)) < .003 for v in g) or len(g) <= 20 and any(q in o.name for q in ('Arrow', 'NB_Big', 'R1_Swing', 'S3_Carousel', 'Sign_Ground')) or o.name == 'S3_Carousel' and len(g) in ROOF
            if flat != keep: gone += g
        bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(mesh_); bm.free()
    left, want = tris(c), max(full * share * DEAR.get(o.name, 1) - sum(len(p.vertices) - 2 for p in words.polygons), min(full, 40))
    if 0 < want < left:
        m = c.modifiers.new('d', 'DECIMATE'); m.ratio = want / left; m.use_collapse_triangulate = True
        c.data = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); c.modifiers.clear()
    if words.polygons:
        bm = bmesh.new(); bm.from_mesh(c.data); bm.from_mesh(words); bm.to_mesh(c.data); bm.free()
    bm = bmesh.new(); bm.from_mesh(c.data)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(c.data); bm.free(); c.data.validate(clean_customdata=False)
    return c


def lighter_set(parts, tag, share, smallest):
    out = {n: lighter(o, share, smallest) for n, o in parts.items()}
    for n, c in out.items():
        c.name = '%s_%s' % (n, tag); c.parent = out[parts[n].parent.name] if parts[n].parent else None
        if c.data: c.data.name = c.name
    return out


def hull(name, points, when):
    bm = bmesh.new()
    for p in points: bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m); s.collection.objects.link(o); o.display_type = 'WIRE'; COL[name] = when


COL = {}
def drum(x, y, r, z, n=8): return [(x + r * cos(tau * (k + .5) / n), y + r * sin(tau * (k + .5) / n), z) for k in range(n)]
def block(x, y, z): return [(a, b, c) for a in x for b in y for c in z]


for up, tag, when in ((0, '', 'always, except at Rush hour 6'), (tiers.LIFT, '_Up', 'Rush hour 6')):
    hull('Norbert_Col_Bucket' + tag, drum(0, 0, 2.7, up - (.4 if not up else 0), 12) + drum(0, 0, 2.75, 2.4 + up, 12), when)
    hull('Norbert_Col_Body' + tag, drum(0, 0, 2.3, 2.4 + up, 12) + drum(0, -.1, 2.75, 4.6 + up, 12) + drum(0, 0, 2.2, 7.6 + up, 12) + drum(0, 0, .9, 9.0 + up, 12), when)
hull('Norbert_Col_Machine', block((-4.15, -2.75), (-4.15, -2.85), (-.4, 4.0)), 'Scenic route 1 to 5, not with Rush hour 6')
hull('Norbert_Col_Telescope', drum(P2.x, P2.y, .45, -.4) + drum(P2.x, P2.y, .45, 4.2), 'Scenic route 2 to 5, not with Rush hour 6')
hull('Norbert_Col_Rack', drum(R2.x, R2.y, .7, -.4) + drum(R2.x, R2.y, .7, 4.9), 'Scenic route 2 to 5 with Rush hour 0 to 2')
hull('Norbert_Col_Rack_Low', drum(R2.x, R2.y, .7, -.4) + drum(R2.x, R2.y, .7, 2.7), 'Scenic route 2 with Rush hour 3 to 5')
hull('Norbert_Col_Stop', drum(3.72, 1.95, .45, -.4) + drum(3.8, 1.95, .35, 3.4), 'Rush hour 4 and 5')
hull('Norbert_Col_Station', block((-3.95, 3.95), (-3.95, 3.95), (-.4, 4.6)), 'Rush hour 6')
for k, az in enumerate((45, 135, 225, 315)):
    a, b = around(az, 5.35, 0), around(az, 6.0, 3.0)
    hull('Norbert_Col_Pillar%d' % (k + 1), drum(a.x, a.y, .6, -.4) + drum(b.x, b.y, .45, 3.0), 'Scenic route 6')

SETS = {'': dict(P)}
for tag, (share, smallest) in LIGHTER.items(): SETS[tag] = lighter_set(P, tag, share, smallest)
LOOSE_SETS = {'': dict(L)}
for tag, share in PIECE_SHARE.items(): LOOSE_SETS[tag] = lighter_set(L, tag, share, LIGHTER[tag][1])


def folder(name, objects, show=True):
    c = bpy.data.collections.new(name); s.collection.children.link(c)
    for o in objects:
        for old in list(o.users_collection): old.objects.unlink(o)
        c.objects.link(o)
    c.hide_render = c.hide_viewport = not show


for name, pre in (('Norbert', 'NB_'), ('Scenic route', 'S'), ('Rush hour', 'R')): folder(name, [o for n, o in P.items() if n.startswith(pre)])
folder('Loose pieces', L.values(), False)
for tag in LIGHTER: folder('Lighter ' + tag, list(SETS[tag].values()) + list(LOOSE_SETS[tag].values()), False)
folder('Collision', [bpy.data.objects[n] for n in COL], False)
for n, o in list(P.items()) + list(L.items()):
    if o.data: o.data.name = n

ON = {m: tiers.visible(*m) for m in tiers.MIXES}


def change(path, k):
    now, was = (set(ON[(q, 0) if path == 'a' else (0, q)]) for q in (k, k - 1))
    return dict(show=sorted(now - was), hide=sorted(was - now))


def count(parts, names): return sum(tris(parts[n]) for n in names if parts[n].type == 'MESH')
def numbers(v, k=4): return [round(x, k) for x in v]


def describe(parts):
    out = {}
    for n, o in parts.items():
        q = o.rotation_quaternion if o.rotation_mode == 'QUATERNION' else o.rotation_euler.to_quaternion()
        out[n] = dict(parent=o.parent.name if o.parent else None, position=numbers(o.location), rotation_wxyz=numbers(q, 5), pivot_on_the_tower=numbers(o.matrix_world.translation))
        if 'length' in o: out[n]['length'] = round(o['length'], 4)
    return out



bpy.context.view_layer.update()
info = dict(
    units='metres, Z up, front -Y, origin on the ground in the middle',
    rule='Take the list in visible for your mix of Scenic route and Rush hour, for example "3,1". scenic_route and rush_hour show what each step changes while the other path is at 0.',
    base=ON[0, 0], scenic_route={k: change('a', k) for k in range(1, 7)}, rush_hour={k: change('b', k) for k in range(1, 7)},
    lift=dict(when='Rush hour 6', metres=tiers.LIFT, parts=list(tiers.LIFTED)), not_in_any_tier=dict(NB_Mouth_Talk='only while he talks: Explain and Hail swap it with NB_Mouth', NB_KO_Sign='only while he is knocked out'),
    visible={'%d,%d' % m: v for m, v in ON.items()}, triangles={'%d,%d' % m: [count(SETS[t], v) for t in ('', 'LOD1', 'LOD2')] for m, v in ON.items()},
    parts=describe(P), pieces=describe(L), piece_parts=SHOWN, piece_triangles={k: [count(LOOSE_SETS[t], v) for t in ('', 'LOD1', 'LOD2')] for k, v in SHOWN.items()},
    collision=COL, driven=moves.DRIVEN, press=numbers(-d_press),
    hands={'R6_%s_%d' % (h, k + 1): numbers(Matrix.Rotation(radians(90 * k), 3, 'Z') @ F) for k in range(4) for h in ('Hour', 'Minute')},
    headwear=dict(middle=numbers((0, -.05, 8.55)), radius=1.05, tilt_degrees=numbers((4, 5, 0)), note='The tusk comes out in the middle, radius .43. Sleeping cap and sweatband both need a hole there. Hide R3_Cap while he wears one.'))
json.dump(info, open(HOME + '/parts.json', 'w'), indent=1)
json.dump(dict(fps=moves.FPS, moves=moves.export()), open(HOME + '/moves.json', 'w'), separators=(',', ':'))

for o in bpy.data.objects:
    for k in ('pivot', 'length'):
        if k in o: del o[k]
t = bpy.data.texts.new('show_tier.py')
t.write("# Set the two tiers and press Run (Alt+P)\nSCENIC, RUSH = 0, 0\nimport bpy\n" + open(HERE + '/tiers.py', encoding='utf8').read() + '''
if not legal(SCENIC, RUSH): print('Not a legal mix in the game')
if 'rest' not in bpy.context.scene: bpy.context.scene['rest'] = {n: bpy.data.objects[n].location.z for n in LIFTED}
for n, rule in PARTS + [(n, lambda a, b: False) for n in LOOSE]:
    o = bpy.data.objects[n]; o.hide_viewport = o.hide_render = not rule(SCENIC, RUSH)
for n in LIFTED: bpy.data.objects[n].location.z = bpy.context.scene['rest'][n] + lift(SCENIC, RUSH)
''')
t = bpy.data.texts.new('play_move.py')
t.write('''# Puts one move on the timeline: set the name, press Run, press Space. NAME = '' clears it
NAME = 'Idle'
import bpy, json
s = bpy.context.scene; J = json.load(open(bpy.path.abspath('//moves.json'))); O = bpy.data.objects; R = json.load(open(bpy.path.abspath('//parts.json')))['parts']
for n, p in R.items():
    o = O[n]; o.animation_data_clear(); o.rotation_mode = 'QUATERNION'; o.location = p['position']; o.rotation_quaternion = p['rotation_wxyz']; o.scale = (1, 1, 1)
if NAME:
    m = J['moves'][NAME]; s.render.fps = 30; s.frame_start = 1; s.frame_end = 1 + int(m['seconds'] * 30)
    for n, p in m['parts'].items():
        for c, prop in (('position', 'location'), ('rotation_wxyz', 'rotation_quaternion'), ('scale', 'scale')):
            for k in p.get(c, []): setattr(O[n], prop, k[1:]); O[n].keyframe_insert(prop, frame=1 + k[0] * 30)
for n in ('NB_Mouth_Talk',): O[n].hide_viewport = O[n].hide_render = NAME not in ('Explain', 'Hail')
O['NB_KO_Sign'].hide_viewport = O['NB_KO_Sign'].hide_render = not NAME.startswith(('KnockedOut', 'Revive'))
''')
for n, o in P.items(): o.hide_viewport = o.hide_render = n not in ON[0, 0]
bpy.ops.outliner.orphans_purge(do_recursive=True)
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/signpost-tower.blend')
T_ = info['triangles']
print('OUT base', T_['0,0'], 'heaviest', max(T_.items(), key=lambda q: q[1][0]), max(q[1] for q in T_.values()), max(q[2] for q in T_.values()), info['piece_triangles'], os.path.getsize(HOME + '/signpost-tower.blend') // 2 ** 20, 'MB')
