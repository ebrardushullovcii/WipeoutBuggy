"""Pictures of the finished look, with the real buggy and the real tank, from the game's camera: 8.4 m behind the car, 4.7 m up, 90 degrees wide.

  python look/photo.py [view ...]        PCT, SPP and OUT are optional

The arrows on the belts and the red buttons are drawn by the game itself, so the pictures get them, too. The painted chests stay out, because the game drops real ones."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'source')]; os.chdir(HERE.parent)
from tools import *
import design
bpy.ops.wm.open_mainfile(filepath=str(Path('map-airport.blend').resolve())); s = bpy.context.scene; db = bpy.data; plan = json.loads(Path('work/map.json').read_text()); X0, X1, Y0, Y1 = plan['extent']; L = Land(np.load('work/map.npz')['z'], X0, Y0); ht = lambda x, y: L.z(min(max(x, X0), X1 - .01), min(max(y, Y0), Y1 - .01))
line = lambda i: np.array(plan['belts'][i]['line'])[:, :2]; turn = lambda q, k: degrees(atan2(*(q[k + 6] - q[k])[::-1])); st = plan['stairs']
# name: car x, y, heading, look up by
CAR = {'1-start': (0, -40, 90, 2.4), '2-riding-a-belt': (*line(0)[70], turn(line(0), 70), 1.2), '3-hall-and-button': (-132, 62, 148, 1.2), '4-terminal': (-2, 66, 88, 3.4), '5-terminal-roofs': (-58, 160, 4, .6), '6-runway': (268, -132, 180, 1.6), '7-parked-plane': (66, -42, 34, 2.), '8-boarding-stairs': (228, -66, 90, 3.4), '9-suitcases': (-238, 164, 17, 1.4),
       '10-engine-test': (-226, -110, 215, 3.), '11-flight-9': (22, -122, 188, 2.6), '12-hall-b': (170, 98, 22, 2.), '13-gate-out': (-236, -44, 180, 3.), '14-tower': (52, 58, 42, 6.), '15-south-planes': (-62, -176, 222, 1.2), '16-landing': (120, 0, 10, 1.5)}
AIR = {'overview': ((-90, -560, 290), (0, -20, 0), 30), 'belt-from-above': ((-250, 30, 78), (-172, 96, 6), 24), 'terminal-from-above': ((-60, 40, 75), (0, 175, 8), 26), 'plan': ((0, 0, 700), None, 0), 'plane-from-above': ((60, -70, 48), (104, -16, 8), 26), 'suitcases-from-above': ((-235, 120, 50), (-158, 190, 8), 26), 'building-view': ((60, -40, 95), (60, 40, 5), 24)}
want = sys.argv[1:] or [*CAR, *AIR]
with db.libraries.load(str((ART / 'hero-buggy/buggy.blend').resolve())) as (a, b): b.collections = ['HERO BUGGY']
car = db.objects.new('Photo car', None); s.collection.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = db.collections['HERO BUGGY']; cam = db.objects.new('Photo camera', db.cameras.new('Photo camera')); s.collection.objects.link(cam); cam.data.clip_end = 6000; s.camera = cam
with db.libraries.load(str((ART / 'water-tank/water-tank.blend').resolve())) as (a, b): b.objects = [n for n in a.objects if n.startswith('HT_') and '0' in n.split('_')[1] and 'Blink' not in n]
root = db.objects.new('Photo tank', None); s.collection.objects.link(root); root.location = (0, 0, plan['tank'])
for o in b.objects:
    if o.type == 'MESH' and not o.name.startswith('HT_S0123_UCX'): s.collection.objects.link(o)
for o in b.objects:
    if o.parent is None: o.parent = root
for o in s.objects:
    if o.name.startswith(('Garage', 'Tank ', 'Cache', 'Engine test • spring')) and o.type == 'MESH' or o.name.endswith(' Solid'): o.hide_render = True
B = Batch(1); R = plan['press']
for b in plan['belts']:                                                                      # what the game draws: arrows every 8 m, and the button
    w = Way(b['line'])
    for a in np.arange(3, w.length - 2, 8.):
        for k in (-1, 1): P = [w(a + u, k * v) for u, v in ((.55, .1), (-.75, 3.5), (-1.4, 3.1), (-.1, -.25))]; B.add([(x, y, ht(x, y) + .16) for x, y in P], [[0, 1, 2, 3]], 'f4c430', False, None, 0, (*P[0], -50))
    x, y, z = b['button']; B.lathe([(R, 0), (R, .22)], 28, '2a2f3c', at(x, y, ht(x, y))); B.lathe([(R * .8, .2), (R * .8, .48), (R * .72, .55)], 28, 'e8231c', at(x, y, ht(x, y)))
o = db.objects.new('Photo game parts', mesh('Photo game parts', dict(paint=B))); s.collection.objects.link(o)
s.cycles.samples = int(os.getenv('SPP', '16')); s.render.resolution_percentage = int(os.getenv('PCT', '100')); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90; s.cycles.max_bounces = 4; FLOWN = tuple(db.objects['Flight 9 • float'].location)
for n in want:
    s.render.resolution_x, s.render.resolution_y = (1700, 1450) if n == 'plan' else (1600, 900); cam.data.type = 'ORTHO' if n == 'plan' else 'PERSP'
    if n in CAR:
        x, y, deg, up = CAR[n]; q = radians(deg); c_, s_ = cos(q), sin(q); h = [ht(x + c_ * t - s_ * w, y + s_ * t + c_ * w) for t in (1.05, -1.05) for w in (-1, 1)]; car.hide_render = False; car.location = (x, y, sum(h) / 4 + .05)
        car.rotation_euler = (Matrix.Rotation(q + pi / 2, 3, 'Z') @ Matrix.Rotation(-atan((h[0] + h[1] - h[2] - h[3]) / 4.2), 3, 'X') @ Matrix.Rotation(-atan((h[1] + h[3] - h[0] - h[2]) / 4), 3, 'Y')).to_euler()
        ex, ey = x - 8.4 * c_, y - 8.4 * s_; cam.location = (ex, ey, max(ht(x, y) + 4.7, ht(ex, ey) + 1.6)); look = V((x + 11 * c_, y + 11 * s_, ht(x, y) + up)); cam.data.lens = 18
    else:
        eye, look, lens = AIR[n]; car.hide_render = True; cam.location = eye
        if look: cam.data.lens = lens; look = V(look)
        else: cam.data.ortho_scale = 680
    db.objects['Flight 9 • float'].location = FLOWN if n not in ('11-flight-9', 'flight-9-from-above') else plan['flight9'][:2] + [plan['flight9'][6]]
    cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler() if look else (0, 0, 0)
    s.render.filepath = str(Path(os.getenv('OUT', 'work/look'), n + '.jpg').resolve()); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
