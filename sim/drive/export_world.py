"""Reads a map or race from its .blend and writes everything that stops or carries a car, for drive.cpp.

    python export_world.py Coast ../../work/drive      (or Redwater, Dam, SaltRush, PipeDream)

It runs the game's own exporters, Game/Tools/export_art.py and export_race.py, and keeps what they call solid instead of writing GLB files. So the
test drives on the same ground, houses and trunks as the game, and a change to the exporter counts here too. Needs bpy 5.3 and numpy.
A new map works as soon as it has its file in Game/Tools/maps or Game/Tools/races, or with --blend file.blend [--water metres].
"""
import csv, glob, json, os, re, sys
import numpy as np
import bpy

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(HERE + '/../..'); TOOLS = REPO + '/Game/Tools'; ART = REPO + '/art'
SURFACES = ['Dirt', 'Grass', 'Sand', 'Mud', 'Wood']
args = sys.argv[1:]; opt = {}
while '--blend' in args or '--water' in args:
    i = next(i for i, a in enumerate(args) if a in ('--blend', '--water')); opt[args[i][2:]] = args[i + 1]; del args[i:i + 2]
NAME, OUT = args[0], os.path.abspath(args[1]); os.makedirs(OUT, exist_ok=True)
tracks = {r['Name']: r for r in csv.DictReader(open(REPO + '/data/race_tracks.csv', encoding='utf-8-sig'))}
RACE = NAME in tracks
own_file = f"{TOOLS}/{'races' if RACE else 'maps'}/{NAME}.json"
OWN_MAP = json.load(open(own_file, encoding='utf8')) if os.path.exists(own_file) else {}
RULES = {**json.load(open(TOOLS + '/map_settings.json', encoding='utf8')), **OWN_MAP}
blend = opt.get('blend') or (ART + '/' + (tracks[NAME]['Art'] if RACE else OWN_MAP.get('art', 'map-coast/map-coast.blend')))

bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
source = bpy.context.scene
kept = {}


def keep(objs, name, **kw):
    """Stands in for the exporter's export(): remembers the triangles of a piece instead of writing a file."""
    me = objs[0].data; me.calc_loop_triangles(); n = len(me.loop_triangles)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
    tri = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', tri)
    mat = np.empty(n, np.int32); me.loop_triangles.foreach_get('material_index', mat)
    kept[name] = (co.reshape(-1, 3), tri.reshape(-1, 3), mat, [m.name if m else '' for m in me.materials])


# ---- run the game's exporter with that in its place
work = OUT + '/exporter'; os.makedirs(work, exist_ok=True)
script = TOOLS + ('/export_race.py' if RACE else '/export_art.py')
sys.argv = [script, '--', *(['race_' + NAME, work] if RACE else ['map', work] + ([] if NAME == 'Coast' else [NAME]))]
code = open(script, encoding='utf8').read()
code = code[:code.rindex("\n{'race_rivals'" if RACE else "\n{'map': do_map")]
space = {'__name__': 'exporter', '__file__': script}
exec(compile(code, script, 'exec'), space)
space['export'] = space['bare'] = keep
space['do_track' if RACE else 'do_map']()
layout = json.load(open(space['out'] + '/layout.json', encoding='utf8'))

# ---- what stops a car: the same roles as in build_content.py and build_race.py
STOPS = ('ground', 'solid', 'track_solid') if RACE else ('ground', 'solid', 'tank', 'gate')
lent = OWN_MAP.get('tank_from')
pieces, tris, which, surf = [], [], [], []


def surface(paint):
    """How the import picks the physical material: the painted ground by its name, cedar is wood, everything else is dirt."""
    low = paint.lower()
    s = paint.split('_')[1].split('.')[0] if re.match('(Ground|Solid)_', paint) else 'Wood' if 'cedar' in low else 'Dirt'
    return SURFACES.index(s) if s in SURFACES else 0


def add(co, tri, kinds, name, role, matrix):
    m = np.asarray(matrix, float); p = co @ m[:3, :3].T + m[:3, 3]; t = p[tri]
    if np.linalg.det(m[:3, :3]) < 0: t = t[:, ::-1]
    size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); ok = size > 1e-7
    tris.append(t[ok].astype(np.float32)); surf.append(kinds[ok]); which.append(np.full(ok.sum(), len(pieces), np.int32))
    pieces.append(dict(name=name, role=role, at=[round(float(v), 2) for v in m[:3, 3]]))


def hull(points):
    """The convex piece that a tree's trunk collider is."""
    import bmesh
    bm = bmesh.new()
    for p in points: bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
    bm.verts.index_update(); mid = sum((v.co for v in bm.verts), bm.verts[:][0].co * 0) / len(bm.verts)
    out = [[v.index for v in f.verts] if (f.calc_center_median() - mid).dot(f.normal) > 0 else [v.index for v in f.verts][::-1] for f in bm.faces]
    co = np.array([v.co[:] for v in bm.verts]); bm.free(); return co, np.array(out)


def post(a, b, r, n=8):
    a, b = np.array(a, float), np.array(b, float); z = (b - a) / np.linalg.norm(b - a); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(z, x)
    return [(e + r * (np.cos(t) * x + np.sin(t) * y)).tolist() for e in (a, b) for t in np.arange(n) * 2 * np.pi / n]


info = {m['file']: m for m in layout['meshes'].values()}
plants = {p['mesh'] for p in layout['places'] if p['role'] == 'plant'}; trunks = {}
if plants:
    folders = OWN_MAP.get('plants_from', 'plants'); folders = folders if isinstance(folders, list) else [folders]
    for file in [f for d in folders for f in sorted(glob.glob(f'{ART}/{d}/*.blend'))]:
        with bpy.data.libraries.load(file) as (have, want): want.meshes = [n for n in have.meshes if n.startswith('UCX_') and n[4:].rsplit('_', 1)[0] in plants]
        for me in want.meshes: trunks.setdefault(re.sub(r'\.\d+$', '', me.name)[4:].rsplit('_', 1)[0], []).append(hull([v.co[:] for v in me.vertices]))
for p in layout['places']:
    role, name = p['role'], p['mesh']
    if role in STOPS and not (lent and role == 'tank'):
        co, tri, mat, paints = kept[name]; kinds = np.array([surface(x) for x in paints] or [0])
        add(co, tri, kinds[np.minimum(mat, len(kinds) - 1)], name, role, p['matrix'])
    elif role == 'palm':
        k = info[name]['trunk']; co, tri = hull(post(k['a'], k['b'], k['r'])); add(co, tri, np.zeros(len(tri), int), name, 'trunk', p['matrix'])
    elif role == 'plant':
        for co, tri in trunks.get(name, []): add(co, tri, np.zeros(len(tri), int), name, 'trunk', p['matrix'])
marks = layout['markers']
if lent:  # the finished tank of another map stands here
    other = json.load(open(f'{OUT}/{lent}.json')); raw = np.load(f'{OUT}/{lent}-tank.npz')
    move = np.eye(4); move[:3, 3] = [marks['Tank']['matrix'][i][3] - other['markers']['Tank']['matrix'][i][3] for i in range(3)]
    add(raw['tri'].reshape(-1, 3), np.arange(len(raw['tri']) * 3).reshape(-1, 3), raw['surf'], 'Water_tank', 'tank', move)
T, W, S = np.concatenate(tris), np.concatenate(which), np.concatenate(surf).astype(np.int32)
if NAME == 'Coast':
    pick = np.isin(W, [i for i, p in enumerate(pieces) if p['role'] == 'tank']); np.savez_compressed(f'{OUT}/Coast-tank.npz', tri=T[pick], surf=S[pick])
with open(f'{OUT}/{NAME}.bin', 'wb') as f:
    np.array([len(T)], np.int32).tofile(f); T.tofile(f); W.tofile(f); S.astype(np.int32).tofile(f)
ground = T[np.isin(W, [i for i, p in enumerate(pieces) if p['role'] == 'ground'])].reshape(-1, 3)
first = next(i for i, p in enumerate(pieces) if p['role'] == 'ground'); box = T[W == first].reshape(-1, 3); edge = RULES['edge_margin_m']
json.dump(dict(name=NAME, race=RACE, blend=os.path.relpath(blend, REPO), water=float(opt.get('water', RULES['water_level_m'])), pieces=pieces, markers=marks, route=layout.get('route'),
               geysers=[dict(at=[r[3] for r in p['matrix'][:3]], radius=p['trigger_radius_m']) for p in layout['places'] if p['role'] == 'geyser'], launch=RULES['geyser_launch_mps'], cannon=RULES.get('cannon'),
               low=ground.min(0).tolist() if RACE else [float(box[:, 0].min() + edge), float(box[:, 1].min() + edge), float(min(-15, box[:, 2].min() - 15))],
               high=ground.max(0).tolist() if RACE else [float(box[:, 0].max() - edge), float(box[:, 1].max() - edge), 200.]), open(f'{OUT}/{NAME}.json', 'w'))
roles = {}
for p, n in zip(pieces, np.bincount(W, minlength=len(pieces))): roles.setdefault(p['role'], [0, 0]); roles[p['role']][0] += 1; roles[p['role']][1] += int(n)
print('WORLD', NAME, len(T), 'triangles', roles)
