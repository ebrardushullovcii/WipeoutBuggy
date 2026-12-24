"""Pictures of the track. python source/render.py [view ...]     OUT=renders PCT=100 SPP=24
A view is a name below, or drive-<station> for what the player sees there, or map: straight down, with names and the heights along the road."""
import bpy, os, sys
sys.path[:0] = [os.path.abspath('source')]
from route import *
from mathutils import Vector as V
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('race-black-run.blend')); s = bpy.context.scene; pct = int(os.getenv('PCT', '100')); s.cycles.samples = int(os.getenv('SPP', '24')); s.cycles.device = 'CPU'; out = Path(os.getenv('OUT', 'renders')); out.mkdir(exist_ok=True)
P = lambda a, u=0, h=0: V([float(k) for k in cross(a, u)]) + V((0, 0, h)); Q = lambda i, l, u=0, h=0: V([float(k) for k in short(i, l, u)]) + V((0, 0, h)); yaw = lambda a: float(line(a)[2])
def fly(k, l, u, h): p = P(J[k] + l, u); return V((p.x, p.y, float(ramp_z(k, J[k], u)) + h)), yaw(J[k] + l), .05      # a car above a gap
on = lambda a, u=0, h=0, n=0: (P(a, u, h), yaw(a), n)
# name: camera, target, lens in mm, cars as (where, heading, nose up)
VIEW = {
    '1-start': (P(-36, -8, 8), P(70, -2, -2), 24, [on(-3, -3.5), on(-3, 3.5), on(-10, -3.5), on(-10, 3.5)]),
    '2-chalet-roofs': (Q(0, 26, 24, 15), Q(0, 105, 0, 0), 24, [(Q(0, 72, 2, .6), yaw(85), 0), (Q(0, 48, -2), yaw(85), 0)]),
    '3-frozen-waterfall': (P(J[1] + 31, -46, 15), P(J[1] + 6, 2, 0), 24, [fly(1, 14, 2, .6)]),
    '4-ice-loop': (P(over - 78, 34, 46), P(over + 40, -20, -14), 24, [on(over - 14, 2), on(under - 26, -1)]),
    '5-bob-run': (Q(1, 34, 0, 7), Q(1, 110, 0, -1), 24, [(Q(1, 62, 1), yaw(cuts[1][0]), 0)]),
    '6-ski-jump': (P(J[2] - 40, -13, 12), P(J[2] + 110, 4, -8), 22, [fly(2, 12, 2, 1.2), on(J[2] - 12, -3)]),
    '7-last-600-m': (P(UP + 18, -9, 11), P(UP + 330, 6, 14), 22, [on(UP + 44, 2)]),
    '8-in-the-sky': (P(lips[3] - 70, -34, 14), P(lips[4] + 20, 0, 4), 24, [on(lips[3] + 12, 1, 4.5), on(lips[3] - 24, -3)]),
    '9-finish': (P(L - 86, -14, 11), P(L + 40, 4, 0), 24, [on(L - 26, 3), on(L - 40, -3)]),
}
def car(p, t, n):
    """A plain box as long as a buggy, for scale."""
    for d, z in (((3.6, 2., .8), .75), ((1.5, 1.6, .8), 1.5)): bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = 'Photo car'; o.scale = d; o.rotation_mode = 'ZYX'; o.rotation_euler = (0, -n, t); o.location = p + V((0, 0, z)); m = bpy.data.materials.get('Photo red') or bpy.data.materials.new('Photo red'); m.diffuse_color = (.6, .06, .02, 1); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.6, .06, .02, 1); o.data.materials.append(m)
cam = bpy.data.objects.new('shot', bpy.data.cameras.new('shot')); s.collection.objects.link(cam); cam.data.clip_end = 9000; s.camera = cam; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 84
def shoot(path, w, h): s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, pct; s.render.filepath = str(path.resolve()); bpy.ops.render.render(write_still=True)
MID, WIDE = (315, -262), 2120                                              # middle and width of the picture from above, in metres
def label(path):
    im = Image.open(path).convert('RGB'); W, H = im.size; k = W / WIDE; pt = lambda x, y: ((float(x) - MID[0]) * k + W / 2, (MID[1] - float(y)) * k + H / 2); o = Image.new('RGB', (W, H + int(330 * k)), '#2b3036'); o.paste(im); d = ImageDraw.Draw(o); F = lambda z: ImageFont.load_default(int(z * k))
    a = np.arange(0, L, 3.); d.line([pt(*q) for q in np.c_[line(a)[0], line(a)[1]]], fill='#2b3036', width=int(6 * k))
    for i in (0, 1): l = np.arange(0, cutlen(i), 3.); x, y, _ = short(i, l); d.line([pt(*q) for q in zip(x, y)], fill='#2f7f95', width=int(7 * k))
    def tag(p, words, dx, dy, c):
        x, y = pt(*line(p)[:2]) if not isinstance(p, tuple) else pt(*p); X, Y = x + dx * k, y + dy * k; big, small = F(24), F(18); w = max([d.textlength(words[0], big)] + [d.textlength(t, small) for t in words[1:]]) + 22 * k; h = (34 + 22 * len(words[1:])) * k
        d.line([(x, y), (X, Y)], fill='white', width=int(3 * k)); d.ellipse([x - 7 * k, y - 7 * k, x + 7 * k, y + 7 * k], fill=c, outline='white', width=int(2 * k)); d.rounded_rectangle([X - w / 2, Y - h / 2, X + w / 2, Y + h / 2], 8 * k, fill=c, outline='white', width=int(2 * k)); y = Y - h / 2 + 17 * k; d.text((X, y), words[0], 'white', big, 'mm')
        for t in words[1:]: y += 23 * k; d.text((X, y), t, 'white', small, 'mm')
    dark, orange, teal, purple = '#2b3036', '#b5622a', '#2f7f95', '#6b4a86'; mid = lambda i: tuple(float(v) for v in short(i, cutlen(i) / 2)[:2])
    tag(0., ['START', 'at the ski valley'], -150, 40, dark); tag(mid(0), ['CHALET ROOFS', 'saves %d m' % round(cuts[0][1] - cuts[0][0] - cutlen(0))], 150, 70, teal); tag(mid(1), ['BOB RUN', 'saves %d m' % round(cuts[1][1] - cuts[1][0] - cutlen(1))], 190, 20, teal)
    for i, (n, dx, dy) in enumerate((('JUMP 1', -150, -20), ('JUMP 2, FROZEN WATERFALL', -210, -80), ('JUMP 3, SKI JUMP', -240, -10))): tag(J[i] + 8, [n, '%d m gap' % jumps[i][4]], dx, dy, orange)
    tag(over, ['ICE BRIDGE', 'over it, round, and under it'], 40, -125, dark); tag(UP + 200, ['THE LAST 600 m', 'all up, in the sky'], -220, 10, dark); tag(L, ['FINISH', 'on the moon'], 30, 110, dark)
    for j, b in enumerate(bridges): tag(b, ['DROP %d' % (j + 1)], (80, 130, 130)[j], (70, 0, 0)[j], purple)
    X = lambda a: W * .06 + a / L * W * .9; top, bot = H + 62 * k, H + 286 * k; Z = lambda z: bot - z / 140 * (bot - top); a = np.arange(0, L, 1.); z = grade(a)
    for p, _, _, _, gap in jumps: z = np.where((a > p) & (a < p + gap), grade(p + gap) - 9, z)
    d.text((X(0), H + 24 * k), 'HEIGHT ALONG THE ROAD', 'white', F(22), 'lm')
    for h in (0, 50, 100): d.line([(X(0), Z(h)), (X(L), Z(h))], fill='#59616a', width=max(1, int(1.5 * k))); d.text((X(0) - 8 * k, Z(h)), '%d m' % h, '#c4ccd3', F(17), 'rm')
    for a0, a1, c in ((0, UP, '#a9b4bc'), (UP, L - 1, '#e8b27c')): q = (a >= a0 - 1) & (a <= a1); d.polygon([(X(a0), bot)] + list(zip(X(a[q]), Z(z[q]))) + [(X(a[q][-1]), bot)], fill=c)
    for v in range(0, 2001, 500): d.text((X(v), bot + 20 * k), '%d m' % v, '#c4ccd3', F(17), 'mm')
    for n, p in enumerate(J, 1): d.text((X(p), Z(float(grade(p))) - 16 * k), 'JUMP %d' % n, 'white', F(17), 'mm')
    o.save(path, quality=84)
for name in sys.argv[1:] or ['map', *VIEW]:
    for o in [o for o in bpy.data.objects if o.name.startswith('Photo car')]: bpy.data.objects.remove(o)
    cam.data.type = 'ORTHO' if name == 'map' else 'PERSP'
    if name == 'map': cam.location = (*MID, 1500); cam.rotation_euler = (0, 0, 0); cam.data.ortho_scale = WIDE; shoot(out / 'plan.jpg', 1800, 1400); label(out / 'plan.jpg'); continue
    if name in VIEW: p, t, lens, cars = VIEW[name]
    else: a = float(name[6:]); p, t, lens, cars = P(a - 9, 0, 4.4), P(a + 22, 0, 1.2), 22, [on(a)]
    for c in cars: car(*c)
    cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; shoot(out / (name + '.jpg'), 1600, 900)
