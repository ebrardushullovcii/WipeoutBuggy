"""The finished look of Final Boarding Call, on top of the plain race.

  python source/route.py && python source/land.py && python look/paint.py        the ground's colours, after a change of the route
  python look/look.py                                                            writes look/look.blend: road, pieces, plants and light, all in place

The plain race-airport.blend stays as it is. When the game's import opens it, look/place.py puts all of this in, in memory."""
from course import *
import tarmac
SAVE = Path(os.getenv('SAVE', str(HERE / 'look.blend')))
bpy.ops.wm.open_mainfile(filepath=str(RACE / 'race-airport.blend')); s = bpy.context.scene; db = bpy.data; plain = set(db.objects); plain_mesh = set(db.meshes)
for m in list(db.materials): m.name = 'plain ' + m.name
cols = {c.name[:2]: c for c in s.collection.children}; ground()


def put(name, me, M, c='07', size=1.):
    """c: the race's collection. 07 is drawn with shadows, 12 without, 08 are flags and lamps along the road."""
    o = db.objects.new(name, me); cols[c].objects.link(o); o.matrix_world = M @ Matrix.Scale(size, 4) if size != 1 else M; o['look'] = c
    if c == '07': o['solid'] = 0
    return o


if os.getenv('OLD_ROAD'):                                                                   # to try out pieces: the road takes a minute, so take it from an earlier look.blend
    with db.libraries.load(os.environ['OLD_ROAD']) as (a, b): b.objects = [n for n in a.objects if n.startswith(('Packed sand', 'Kick', 'Duty Free • board', 'Jet Bridge • board'))]
    for o in b.objects: cols['02'].objects.link(o)
else:
    for name, layers in tarmac.everything(): put(name, skin_mesh(name, layers), Matrix(), '02')
if not os.getenv('ROAD'): exec(compile((HERE / 'dress.py').read_text(encoding='utf8'), 'dress.py', 'exec'))
# ---- Save only what's new
keep = [o for o in db.objects if o.get('look')]
for o in plain: db.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
for f in list(db.fonts): db.fonts.remove(f)
for q in (db.meshes, db.objects):                                                           # the plain race had some of these names until now
    for x in list(q):
        if x.name[-4:-3] == '.' and x.name[-3:].isdigit() and x.name[:-4] not in q: x.name = x.name[:-4]
A = [o for o in keep if o.type == 'MESH']; T = {o.data: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in A}
print('LOOK', len(A), 'things of', len(T), 'kinds,', sum(T.values()), 'triangles to load,', sum(T[o.data] for o in A), 'in the world', {c: sum(o['look'] == c for o in A) for c in sorted({o['look'] for o in A})})
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(SAVE), compress=True); print('MB', round(SAVE.stat().st_size / 1e6, 1))
