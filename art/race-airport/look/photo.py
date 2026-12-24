"""Pictures of the finished race with the real buggy, from the game's camera: 8.4 m behind the car, 4.7 m up, 90 degrees wide.

  python look/photo.py [view ...]        PCT, SPP, OUT and LOOK are optional

A view is one of the names below, air:(metre, left, up);(metre, left, up);lens from anywhere, or a place on the road such as 420 or 420@-5 (5 m to the right), or cut0-60 and cut1-60 on the shortcuts.
The arrows on the belts are drawn by the game, so the pictures get them, too."""
from course import *
import place as P_
bpy.ops.wm.open_mainfile(filepath=str(RACE / 'race-airport.blend')); P_.place(os.getenv('LOOK', str(HERE / 'look.blend'))); s = bpy.context.scene; db = bpy.data
# name: metre, to the left, look up by
CAR = {'1-check-in': (-24, 3.5, 2.6), '2-duty-free': ('cut0', 52, 0, 1.6), '3-garden-road': (200, 2, 1.4), '4-no-liquids': (446, 3, 1.4), '5-baggage-sorter': (690, -4, 1.6), '6-oversize-baggage': (852, 2, -2.5), '7-carousel': (1000, -5, 1.2), '8-wrong-way': (1180, 5, 1.4), '9-jet-bridge': ('cut1', 62, 0, 1.6), '10-over-a-plane': (1618, 3, 1.),
       '11-first-snow': (1700, 2, 1.8), '12-winter': (1830, -2, 1.8), '13-last-jump': (1918, 2, -3.5), '14-runway': (2050, 3, 1.4), '15-the-plane': (2150, -3, 2.6), '16-aboard': (2222, 2, 2.6)}
with db.libraries.load(str((ART / 'hero-buggy/buggy.blend').resolve())) as (a, b): b.collections = ['HERO BUGGY']
car = db.objects.new('Photo car', None); s.collection.objects.link(car); car.instance_type = 'COLLECTION'; car.instance_collection = db.collections['HERO BUGGY']; cam = db.objects.new('Photo camera', db.cameras.new('Photo camera')); s.collection.objects.link(cam); cam.data.clip_end = 9000; s.camera = cam
B = Batch(1)                                                                                 # the game's arrows, every 6 m
for _, b0, b1, u0, u1, v in R.belts:
    e = 1 if v > 0 else -1; w = -(u0 + u1) / 2; h = min((u1 - u0) / 2 - 1., 2.6)
    for a in np.arange(b0 + 3, b1 - 2, 6.):
        for k in (-1, 1): Q = [(a + e * p, w + k * o) for p, o in ((.7, .0), (-.9, h), (-1.7, h - .1), (-.1, 0))]; B.add([(*(float(c) for c in road_point(p, o)[:2]), float(R.surface(p, -o)) + .16) for p, o in Q], [[0, 1, 2, 3]], 'f4c430' if v > 0 else 'f2452c', False, None, 0, (0, 0, -500))
o = db.objects.new('Photo arrows', mesh('Photo arrows', dict(paint=B))); s.collection.objects.link(o)
for q in s.objects:                                                                          # the plane as it waits before the call
    if q.name.startswith('Flight 10'): q.matrix_world = place(R.PLANE) @ rot('Z', -90)
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = int(os.getenv('SPP', '16')); s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1600, 900; s.render.resolution_percentage = int(os.getenv('PCT', '100')); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.cycles.max_bounces = 4
out = Path(os.getenv('OUT', str(RACE / 'work/look'))); out.mkdir(parents=True, exist_ok=True)
for n in sys.argv[1:] or [*CAR]:
    if n.startswith('air:'): eye, aim, lens = (eval(q) for q in n[4:].split(';')); E_ = place(*eye); T_ = place(*aim); cam.location = E_.translation; look = T_.translation; car.hide_render = True; cam.data.lens = lens; n = 'air-%d' % eye[0]
    else:
        v = CAR.get(n)
        if v is None and n.startswith('cut'): v = (n[:4], float(n[5:]), 0, 1.6)
        elif v is None: a_, _, w_ = n.partition('@'); v = (float(a_), float(w_ or 0), 1.6)
        if v[0] in ('cut0', 'cut1'): f = cut_point(int(v[0][3])); v = v[1:]
        else: f = road_point
        a, w, up = v; q = lambda a, w, h=0.: V((*(float(k) for k in f(np.array(float(a)), np.array(float(w)))[:3]),)) + V((0, 0, h)); m = q(a, w); fw = (q(a + 1.05, w) - q(a - 1.05, w)).normalized(); lf = (q(a, w + 1) - q(a, w - 1)).normalized(); up_ = fw.cross(lf)
        fly = [p for p, j in zip(R.J, R.jumps) if p < a < p + 60 and f is road_point]; h = max(0, float(R.grade(fly[0])) + .5 - m.z) if fly else 2. if f is road_point and a > R.PLANE + 14 and a < R.PLANE + 46 else 0
        car.hide_render = False; car.matrix_world = Matrix.Translation(m + V((0, 0, .05 + h))) @ Matrix((-lf, fw, up_)).transposed().to_4x4() @ rot('Z', 180); t = fw.copy(); t.z = 0; t.normalize(); cam.location = m - t * 8.4 + V((0, 0, 4.7 + h)); look = m + t * 11 + V((0, 0, up + h)); cam.data.lens = 18
    cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = str(out / (n + '.jpg')); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
