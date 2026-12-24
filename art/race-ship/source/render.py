"""Pictures of the track. python source/render.py [view ...]   PCT=50 SPP=12 for a quick look. Writes work/shots/*.png
A view is a name below, or drive-<station>[@side] or cut0-<metres> / cut1-<metres> for what the player sees there."""
import bpy, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path[:0] = [str(HERE)]
from route import *
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'race-ship.blend')); s = bpy.context.scene; s.render.resolution_percentage = int(os.getenv('PCT', '100')); s.cycles.samples = int(os.getenv('SPP', '24')); s.render.image_settings.file_format = 'PNG'; OUT = ROOT / 'work/shots'; OUT.mkdir(parents=True, exist_ok=True)
P = lambda a, u=0, h=0: V([float(k) for k in cross(a, u)]) + V((0, 0, h)); Q = lambda i, l, u=0, h=0: V([float(k) for k in short(i, l, u)]) + V((0, 0, h)); yaw = lambda a: float(line(a)[2])
def air(k, l, u, h, n): p = P(J[k] + l, u); p.z = float(ramp_z(k, J[k], 0)) + h; return p, yaw(J[k]), n                     # a car over a gap: metres past the lip, height above it, nose up
def chase(p, t, more=()): f = V((cos(t), sin(t), 0)); return p - f * 9.6 + V((0, 0, 4.7)), p + f * 12 + V((0, 0, .9)), 17, [(p, t, 0), *more]                         # the game's own camera: 8.4 m back, 4.7 up, 90 degrees wide
def ahead(*q): return [(P(a, u), yaw(a), 0) for a, u in q]
VIEW = dict(
    start=chase(P(-10, 3.5), 0., ahead((-3, -3.5), (-3, 3.5), (-10, -3.5))),
    kitchen=chase(P(74, 2), yaw(74), ahead((98, 5))),
    ballroom=chase(air(0, 5, 0, 1.9, 0)[0], yaw(J[0]), [air(0, 15, -5, 1.2, -.08)]),
    chandelier=chase(P(bridges[0] - 24, -2), yaw(bridges[0] - 24), ahead((bridges[0] - 4, 5))),
    rooms=chase(Q(1, 56, 0), yaw(cuts[1][0]), [(Q(1, 82, 3), yaw(cuts[1][0]), 0)]),
    stairwell=chase(P(J[1] - 8, 2, 1), yaw(J[1]), [air(1, 15, -4, 1.3, -.05)]),
    slide=chase(P(SLIDE[0] + 26, 3), yaw(SLIDE[0] + 26), ahead((SLIDE[0] + 52, -2))),
    hole=chase(P(J[2] - 10, -2, .9), yaw(J[2]), [air(2, 9, 4, 1.6, 0)]),
    bow=chase(P(J[3] - 14, 2, .5), yaw(J[3]), [air(3, 9, -4, 1.6, 0)]),
    beach=(P(J[3] + 74, -34, 13), P(J[3] + 2, 6, 5), 24, [air(3, 12, 1, 1.6, 0), air(3, 24, -5, 0.2, -.1), (P(J[3] + 50, 4), yaw(J[3]), 0)]),
    corn=chase(P(at(20) + 6, 3), yaw(at(20) + 6), ahead((at(20) + 32, -3))),
    ship=(V((820, -470, 250)), V((300, -90, 0)), 32, []), inside=(V((250, -560, 420)), V((270, -100, 0)), 26, []))
buggy = None
def place(spots):
    global buggy
    if spots and buggy is None:
        with bpy.data.libraries.load(str((ROOT / '../hero-buggy/buggy.blend').resolve())) as (a, b): b.collections = ['HERO BUGGY']
        buggy = b.collections[0]
    for o in [o for o in s.objects if o.name.startswith('Photo buggy')]: bpy.data.objects.remove(o)
    for p, t, n in spots: o = bpy.data.objects.new('Photo buggy', None); o.instance_type = 'COLLECTION'; o.instance_collection = buggy; s.collection.objects.link(o); o.location = p; o.rotation_mode = 'ZXY'; o.rotation_euler = (-n, 0, t + pi / 2)
cam = bpy.data.objects.new('shot', bpy.data.cameras.new('shot')); s.collection.objects.link(cam); cam.data.clip_end = 9000; s.camera = cam
hide = lambda on: [setattr(o, 'hide_render', on) for o in s.objects if o.type == 'MESH' and (o.data.name.endswith(('roof', 'lamps')) or o.data.name.startswith('Sun deck'))]
for name in sys.argv[1:] or [*VIEW, 'map']:
    hide(name in ('inside', 'map')); cam.data.type = 'PERSP'; s.render.resolution_x, s.render.resolution_y = 1600, 900
    if name == 'map': place([]); cam.location = (460, -105, 900); cam.rotation_euler = (0, 0, 0); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1120; s.render.resolution_x, s.render.resolution_y = 2240, 760
    else:
        if name in VIEW: p, t, lens, spots = VIEW[name]
        elif name.startswith('drive-'): a, _, u = name[6:].partition('@'); a, u = float(a), float(u or 0); p, t, lens, spots = chase(P(a, u), yaw(a))
        else: i, l = int(name[3]), float(name[5:]); p, t, lens, spots = chase(Q(i, l), yaw(cuts[i][0]))
        place(spots); cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    s.render.filepath = str(OUT / (name + '.png')); bpy.ops.render.render(write_still=True)
