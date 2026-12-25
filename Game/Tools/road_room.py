"""What stands over a race's main road, from the game's own export. Run it after export_race.py, with Blender or its Python module:
  blender -b -P road_room.py -- <ArtCache>/race_<Track> <art folder of the race>/source [metres, 4 if left out]

Casts a ray down on every square metre of the road, from that many metres above it, onto everything the game makes solid.
A hit more than 0.25 m above the road is in a car's way. A shortcut's floor must never be in this list, see "The forks" in the races' READMEs.
The tracks' own clearance checks leave out the driving surface, which the shortcuts' floors belong to, so they can't see this."""
import bpy, json, os, sys, logging, numpy as np
from mathutils.bvhtree import BVHTree
logging.disable(logging.INFO)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
folder, src = os.path.abspath(args[0]), os.path.abspath(args[1]); HIGH = float(args[2]) if len(args) > 2 else 4.
sys.path.insert(0, src); os.chdir(os.path.dirname(src)); import route as R
lay = json.load(open(folder + '/layout.json')); geo = {}; bpy.ops.wm.read_factory_settings(use_empty=True)
want = {p['mesh'] for p in lay['places'] if p['role'] in ('solid', 'track_solid')}
for name, i in lay['meshes'].items():
    if i['file'] not in want or i['file'] in geo: continue
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (folder, i['file'])); new = [o for o in bpy.data.objects if o not in before]; me = next(o for o in new if o.type == 'MESH').data
    co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', t); geo[i['file']] = co[t.reshape(-1, 3)]
    for o in new: bpy.data.objects.remove(o)
T, who, names = [], [], []
for p in lay['places']:
    if p['role'] in ('solid', 'track_solid'): M = np.array(p['matrix']); t = geo[p['mesh']] @ M[:3, :3].T + M[:3, 3]; T.append(t); who += [len(names)] * len(t); names.append(p['mesh'])
T = np.vstack(T); tree = BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(T))])
found = {}
for s in np.arange(0., R.L, 1.):
    half = float(R.racing(s)) + 1.5
    for u in np.arange(-half, half + .01, 1.):
        x, y, z = (float(v) for v in R.cross(s, u)); top = z + HIGH; lowest = None
        for _ in range(6):
            hit = tree.ray_cast((x, y, top), (0, 0, -1), top - z - .25)
            if hit[0] is None: break
            lowest = (hit[0].z - z, names[who[hit[2]]]); top = hit[0].z - .01
        if lowest: found.setdefault(lowest[1], []).append((s, u, lowest[0]))
print('%d solid triangles of %d pieces. Over the road, from 0.25 to %.1f m above it:' % (len(T), len(names), HIGH))
for n, f in sorted(found.items()):
    f = np.array(f); runs = np.split(f, np.flatnonzero(np.diff(f[:, 0]) > 3) + 1)
    for r in runs: print('  %-34s station %4.0f to %4.0f, %5.1f to %5.1f m beside the middle, lowest %.2f m, highest %.2f m, %d square metres' % (n, r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max(), r[:, 2].min(), r[:, 2].max(), len(r)))
if not found: print('  nothing')
