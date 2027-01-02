"""Everything that stands on Road Trip's land, for the page: the models of data/trip_scenery.csv and data/trip_places.csv from the maps' own files, small and with their colours in the corners. python scenery.py <repo> <out folder>

A sight gets about 1,800 triangles, a house 700, a tree 260, and a sign as much as its letters need. The pieces of one model are joined, stand on the ground in their middle like in TripGround.cpp, and are one metre to the metre. A map that's missing is skipped.
"""
import bpy, csv, json, os, re, sys, unicodedata
import numpy as np
repo, out = map(os.path.abspath, sys.argv[1:3]); FILES = {'Map': 'map-coast/map-coast', 'Plants': 'map-coast/map-coast', 'Moon': 'map-moon/moon-look', 'Redwater': 'map-redwater/redwater-look', 'Dam': 'map-dam/map-dam', 'Ship': 'map-ship/map-ship', 'Corn': 'map-corn/corn-look', 'Airport': 'map-airport/map-airport', 'Ski': 'map-ski/ski-look'}
MOST = {'Prop': 1500, 'Giant': 2600, 'Sight': 1800, 'Big': 700, 'Small': 260, 'Field': 36, 'Tuft': 70, 'Bed': 90, 'Row': 200}
slug = lambda n: re.sub(r'[^A-Za-z0-9]+', '_', unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode()).strip('_')
rows = [r for r in csv.DictReader(open(os.path.join(repo, 'data', 'trip_scenery.csv'), encoding='utf-8'))]
# The parts of data/trip_places.csv come after them, in the order TripScenery.cpp numbers them: the same model in the same size counts once.
def key(r, kind):
    folder, pieces = '', []
    for part in r['Models'].split('+'):
        path, _, high = part.partition('^')
        if '/' in path: folder = os.path.dirname(path) + '/'
        else: path = folder + path
        pieces.append(path)
    return kind, r['Zone'], tuple(pieces), float(r['Scale'] or 0), float(r['Solid'] or 0), float(r['Sink'] or 0), float(r.get('PostX') or 0), float(r.get('PostY') or 0)
known = {key(r, r['Kind']) for r in rows if not float(r['PerTile'] or 0)}
for r in [r for f in ('trip_places.csv', 'trip_sights.csv') for r in csv.DictReader(open(os.path.join(repo, 'data', f), encoding='utf-8'))]:
    kind = 'Big' if float(r['Big'] or 0) else 'Small'
    if key(r, kind) not in known: known.add(key(r, kind)); rows.append({**r, 'Kind': kind})
todo = {}
for k, r in enumerate(rows):
    folder = ''
    for i, part in enumerate(r['Models'].split('+')):
        path, _, high = part.partition('^')
        if '/' in path: folder = os.path.dirname(path)
        name = os.path.basename(path); home = folder.split('/')[1] if folder.startswith('Maps/') else folder.split('/')[0]
        # A land of its own is a folder with a GLB for every model.
        todo.setdefault(FILES[home] if folder.split('/')[0] != 'Trip' else 'road-trip/new-lands/glb/' + folder.split('/')[1], []).append((k, i, name, float(high or 0)))
# The gates of data/trip_exits.csv and what the events of data/trip_shows.csv roll over the land. They go by the model's name and stay where they are in their file.
PROPS = {'map-ski/events/events': ['Avalanche_Front_A', 'Avalanche_Front_B', 'Avalanche_Lump', 'Avalanche_Catch'], 'map-moon/pieces/moon-pieces': ['Moon_popcorn'], 'map-ship/pieces/ice-cube/ice-cube': ['Ice_Cube_1', 'Ice_Inside'],
         'map-airport/map-airport': ['Flight_9_float'], 'map-ski/map-ski': ['Snowman_head_float', 'Snowman_head'], 'map-redwater/redwater-look': ['Rubber_duck']}
for r in csv.DictReader(open(os.path.join(repo, 'data', 'trip_exits.csv'), encoding='utf-8')):
    if '/' in r['Part']: PROPS.setdefault(FILES[r['Part'].split('/')[1] if r['Part'].startswith('Maps/') else 'Map'], []).append(r['Part'].split('/')[-1])
# The big things of the lands with a folder of their own can move (data/trip_toys.csv), so the game places their pieces one by one.
for r in rows:
    if r['Kind'] in ('Sight', 'Giant') and r['Models'].startswith('Trip/'): PROPS.setdefault('road-trip/new-lands/glb/' + r['Models'].split('/')[1], []).extend(os.path.basename(m.partition('^')[0]) for m in r['Models'].split('+'))
for file, names in PROPS.items():
    for name in dict.fromkeys(names): todo.setdefault(file, []).append((len(rows), 0, name, 0.)); rows.append({'Name': name, 'Kind': 'Prop'})
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055)
got = {}
for file, wanted in todo.items():
    path = os.path.join(repo, 'art', file); own = os.path.isdir(path) and 'new-lands' in file; path += '' if own else '.blend'
    if not os.path.exists(path): print('no file', file); continue
    if own:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for name in sorted({w[2] for w in wanted}):
            if not os.path.exists(os.path.join(path, name + '.glb')): continue
            bpy.ops.import_scene.gltf(filepath=os.path.join(path, name + '.glb')); new = [o for o in bpy.context.selected_objects if o.type == 'MESH']
            bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); bpy.ops.object.transform_apply(); bpy.context.object.data.name = name
    else: bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    by = {}
    for m in bpy.data.meshes: by.setdefault(slug(m.name), m)
    scene = bpy.data.scenes.new('Bake'); bpy.context.window.scene = scene
    for k, i, name, high in wanted:
        kind = rows[k]['Kind']; me = by.get('Corn_LOD1' if name == 'Corn_LOD0' else name)
        if not me: print('no model', name, 'in', file); continue
        share = max(MOST[kind] * (1 if i == 0 else .6), 6000 if re.search('sign|poster', name, re.I) else 0); me = me.copy(); o = bpy.data.objects.new('x', me); scene.collection.objects.link(o)
        low = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', low); low = low.reshape(-1, 3)
        me.calc_loop_triangles(); n = len(me.loop_triangles)
        if n > share: d = o.modifiers.new('Less', 'DECIMATE'); d.ratio = share / n
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); dye = e.color_attributes.get('Dye') or e.color_attributes.active_color; P, C = [], []
        for t in e.loop_triangles:
            for l, v in zip(t.loops, t.vertices): P.append(e.vertices[v].co[:]); C.append(dye.data[l if dye.domain == 'CORNER' else v].color[:3] if dye else (.7, .7, .7))
        P, C = np.array(P).reshape(-1, 3, 3), np.array(C).reshape(-1, 3, 3)
        if len(P) > share * 1.4:  # many loose boards can't get simpler, so the smallest ones go
            big = np.argsort(-np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1))[:int(share * 1.4)]; P, C = P[big], C[big]
        got.setdefault(k, []).append((i, high, low.min(0), low.max(0), P.reshape(-1, 3), C.reshape(-1, 3))); bpy.data.objects.remove(o)
index, blob, at = [], [], 0
for k, r in enumerate(rows):
    parts = sorted(got.get(k, []), key=lambda p: p[0])
    if not parts: index.append([r['Name'], r['Kind'], 0, 0, 1]); continue
    lo, hi = parts[0][2], parts[0][3]; mid, size = (lo + hi) / 2, hi - lo; foot = np.array([mid[0] if abs(mid[0]) > size[0] / 2 or abs(mid[1]) > size[1] / 2 else 0, mid[1] if abs(mid[0]) > size[0] / 2 or abs(mid[1]) > size[1] / 2 else 0, lo[2]])
    if r['Kind'] == 'Prop': foot = np.zeros(3)
    P = np.concatenate([p[4] - foot + [0, 0, p[1]] for p in parts]); C = np.concatenate([p[5] for p in parts])
    P = np.stack([-P[:, 1], P[:, 2], -P[:, 0]], 1)  # Blender (x, y, z) is (x, -y, z) in the game, and the page draws (y, z, -x) of that
    big = float(abs(P).max()); b = np.round(P / big * 32767).astype('<i2').tobytes() + np.round(np.clip(srgb(C), 0, 1) * 255).astype('u1').tobytes(); b += b'\0' * (-len(b) % 4)
    index.append([r['Name'], r['Kind'], at, len(P), round(big, 4)]); at += len(b); blob.append(b); print(r['Name'], len(P) // 3, 'triangles', [round(float(x), 1) for x in np.ptp(P, 0)])
json.dump(index, open(os.path.join(out, 'scenery.json'), 'w'), separators=(',', ':')); open(os.path.join(out, 'scenery.bin'), 'wb').write(b''.join(blob)); print(len(index), 'models', round(at / 1e6, 2), 'MB')
