"""Pictures from the owner's camera: 8.4 m behind the car, 4.7 m up, 90 degrees wide. python source/render.py [view ...]     PCT, SPP and OUT are optional

Views are the names in VIEW, or drive-<station>, or map. Lanes in the corn are laid flat for each picture, as if cars had come through."""
import os, sys
sys.path[:0] = [os.path.abspath('source')]
from route import *
import bpy
from land import PATCH
from mathutils import Matrix, Vector as V
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('race-corn.blend')); s = bpy.context.scene; db = bpy.data; q = np.load('work/land.npz'); Z = q['z'].astype(float); gx0, gy0 = float(q['x'][0, 0]), float(q['y'][0, 0]); OUT = os.path.abspath(os.getenv('OUT', 'renders')); os.makedirs(OUT, exist_ok=True)
cells = np.empty(len(db.objects['Corn cells'].data.vertices) * 3, 'f'); db.objects['Corn cells'].data.vertices.foreach_get('co', cells); cells = cells.reshape(-1, 3); db.objects['Corn patch • one of them'].hide_render = True
with db.libraries.load(os.path.abspath('../map-corn/plants/corn.blend')) as (a, b): b.meshes = ['Corn_LOD0', 'Corn_LOD1', 'Corn_LOD2', 'CornFlat_LOD0']
PLANT = dict(zip(('near', 'middle', 'far', 'flat'), b.meshes))
with db.libraries.load(os.path.abspath('../hero-buggy/buggy.blend')) as (a, b): b.collections = ['HERO BUGGY']
buggy = b.collections[0]; cam = db.objects.new('shot', db.cameras.new('shot')); s.collection.objects.link(cam); cam.data.clip_end = 5000; s.camera = cam


def ht(x, y): i, j = (x - gx0) / 1.5, (y - gy0) / 1.5; a, b = int(i), int(j); r, t = i - a, j - b; return (1 - t) * (Z[b, a] * (1 - r) + Z[b, a + 1] * r) + t * (Z[b + 1, a] * (1 - r) + Z[b + 1, a + 1] * r)


def corn(lanes, eye):
    """lanes: (shortcut, sideways) that somebody has driven all the way through."""
    flat = np.zeros(len(cells), bool); d = np.hypot(cells[:, 0] - eye[0], cells[:, 1] - eye[1])
    for i, side in lanes:
        l = np.arange(0, cutlen(i), 1.); x, y, _ = short(i, l, side + .8 * np.sin(l / 19))
        for a, b in zip(x, y): flat |= np.hypot(cells[:, 0] - a, cells[:, 1] - b) < 3
    for o in [o for o in db.objects if o.name.startswith('Photo corn')]: db.objects.remove(o)
    for n, k in (('near', ~flat & (d < 35)), ('middle', ~flat & (d >= 35) & (d < 110)), ('far', ~flat & (d >= 110)), ('flat', flat)):
        if k.any(): m = db.meshes.new(n); m.vertices.add(int(k.sum())); m.vertices.foreach_set('co', cells[k].ravel()); o = db.objects.new('Photo corn ' + n, m); s.collection.objects.link(o); o.instance_type = 'VERTS'; o.show_instancer_for_render = False; c = db.objects.new('Photo corn plant ' + n, PLANT[n]); s.collection.objects.link(c); c.parent = o; c.visible_shadow = False


def car(x, y, z, t, nose=0.): o = db.objects.new('Photo buggy', None); o.instance_type = 'COLLECTION'; o.instance_collection = buggy; s.collection.objects.link(o); o.location = (x, y, z); o.rotation_mode = 'ZXY'; o.rotation_euler = (-nose, 0, t + pi / 2)
def road(a, u=0.): x, y, z = (float(v) for v in cross(a, u)); return x, y, z, float(line(a)[2])
def lane(i, l, u=0.): x, y, z = (float(v) for v in short(i, l, u)); return x, y, z, float(line(cuts[i][0])[2])


BOTH = [(0, 0.), (1, 0.)]
# name: the player's car, how high it is and how far its nose points up, other cars, lanes that are flat, look up by, hide the block on the way out
VIEW = {'1-start': (road(-24, 0), 0, 0, [road(-3, -3.5), road(-3, 3.5), road(-10, -3.5), road(-10, 3.5), road(-17, -3.5), road(-17, 3.5)], [], 1.6, 0),
        '2-shortcut-lap-1': (road(cuts[0][0] - 9, -2), 0, 0, [], [], 1.2, 0), '3-shortcut-lap-2': (road(cuts[0][0] - 9, -2), 0, 0, [], BOTH, 1.2, 0),
        '4-in-a-flat-lane': (lane(0, 52), 0, 0, [lane(0, 78, 1)], BOTH, 1.2, 0), '5-in-standing-corn': (lane(0, 52), 0, 0, [], [], 1.2, 0),
        '6-barn': (lane(1, 46), 0, .03, [], BOTH, 1.4, 0), '7-tractor-jump': (road(J[0] - 34, 0), 0, 0, [road(J[0] - 14, -4)], [], 1.8, 0),
        '8-way-out-lap-1': (road(LAP0 + SPLIT - 14, 1), 0, 0, [], [], 1.4, 0), '9-way-out-lap-2': (road(LAP0 + SPLIT - 14, 1), 0, 0, [], [], 1.4, 1), '10-finish': (road(L - 62, 1), 0, 0, [], [], 1.8, 1)}
s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.render.resolution_percentage = int(os.getenv('PCT', '100')); s.cycles.samples = int(os.getenv('SPP', '16'))
for name in sys.argv[1:] or [*VIEW, 'map']:
    for o in [o for o in db.objects if o.name.startswith('Photo buggy')]: db.objects.remove(o)
    if name == 'map': corn([(0, 0.), (1, 0.)], (9000, 0)); cam.location = (176, 92, 900); cam.rotation_euler = (0, 0, 0); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 760; s.render.resolution_x, s.render.resolution_y = 1700, 1240
    else:
        me, up, nose, others, lanes, look, gone = VIEW.get(name) or (road(float(name[6:])), 0, 0, [], [], 1.4, 0); x, y, z, t = me; car(x, y, z + up, t, nose); [car(*o) for o in others]; db.objects['Lap 1 • way out closed'].hide_render = bool(gone); ex, ey = x - 8.4 * cos(t), y - 8.4 * sin(t); eye = V((ex, ey, max(z + 4.7, ht(ex, ey) + 1.6))); corn(lanes, eye)
        cam.data.type = 'PERSP'; cam.data.lens = 18; cam.location = eye; cam.rotation_euler = (V((x + 11 * cos(t), y + 11 * sin(t), z + look)) - eye).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x, s.render.resolution_y = 1600, 900
    s.render.filepath = os.path.join(OUT, name + '.jpg'); bpy.ops.render.render(write_still=True); print('picture', name, flush=True)
