"""Lists models that are the same shape under different names.

Two parts that wear the same model with the same paint go to the graphics card as one order. Two models of the same shape need one each.
So twins with the same paint are orders spent for nothing, unless they are Nanite. "other paint" marks twins that can't go together as they are.
MIRRORED pairs are the same shape seen in a mirror, like a left and a right wheel.

Run it inside the Unreal editor with -ExecutePythonScript. It only reads. The lines start with "WB:".
WB_TWINS_ROOT=/Game/Art/Race is where it looks. WB_TWINS_MOST=20000 leaves out models with more triangles, which take long to compare.
"""
import collections
import hashlib
import os
import unreal as ue

ROOT = os.environ.get('WB_TWINS_ROOT', '/Game/Art/Race')
MOST = int(os.environ.get('WB_TWINS_MOST', '20000'))
EAL = ue.EditorAssetLibrary
paths = EAL.list_assets(ROOT, recursive=True)
groups = collections.defaultdict(list); n = 0
for path in sorted(paths):
    name = path.split('/')[-1].split('.')[0]
    a = EAL.load_asset(path)
    if not isinstance(a, ue.StaticMesh): continue
    tris = a.get_num_triangles(0)
    if tris > MOST: continue
    d = a.get_static_mesh_description(0)
    if not d: continue
    cnt = d.get_vertex_count(); pts = []
    for i in range(cnt):
        v = d.get_vertex_position(ue.VertexID(i)); pts.append((round(v.x, 2), round(v.y, 2), round(v.z, 2)))
    sign = lambda q: hashlib.md5(repr(sorted(q)).encode()).hexdigest()[:10]
    h = sign(pts); hm = {sign([(-x, y, z) for x, y, z in pts]), sign([(x, -y, z) for x, y, z in pts])}
    mats = tuple(m.material_interface.get_name() if m.material_interface else '-' for m in a.get_editor_property('static_materials'))
    groups[h].append((path.rsplit('/', 1)[0].replace(ROOT + '/', ''), name, tris, mats, hm)); n += 1
ue.log(f'WB: {n} models hashed')
for h, g in groups.items():
    if len(g) > 1: ue.log(f'WB: SAME SHAPE {len(g)}x {g[0][2]} tris: ' + ', '.join(f'{x[0]}/{x[1]}{"" if x[3] == g[0][3] else " (other paint)"}' for x in g))
for h, g in groups.items():
    for other in sorted(g[0][4] & set(groups)):
        if h < other: ue.log(f'WB: MIRRORED {g[0][0]}/{g[0][1]} <-> {groups[other][0][0]}/{groups[other][0][1]}')
