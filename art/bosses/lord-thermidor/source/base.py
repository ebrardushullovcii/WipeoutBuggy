"""Shared set-up for Lord Thermidor. Sculpting, paint, clips and export come from the other bosses (../../source) and are never changed."""
import sys, os, site
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); BOSS = os.path.join(os.path.dirname(HOME), 'source')
import bpy
for p in site.getsitepackages() + [site.getusersitepackages()]:      # Blender as a Python module keeps openvdb in a folder of its own
    q = os.path.join(p, 'bpy', '%d.%d' % bpy.app.version[:2], 'python', 'lib', 'python%d.%d' % sys.version_info[:2], 'site-packages')
    if os.path.isdir(q): sys.path.append(q)
sys.path.insert(0, BOSS); sys.path.insert(0, HERE)
import tools, kit
from tools import *
HERE = os.path.dirname(os.path.abspath(__file__)); # tools.py has a HERE of its own
WORK = os.path.join(HOME, 'work'); os.makedirs(WORK, exist_ok=True)
FONT = os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
DRAFT = 'draft' in ARGS


def cpu(s, samples):
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False
kit.gpu = cpu


@classmethod
def _img(cls, name):
    """Own pictures first, then the ones the other bosses share."""
    if name not in cls.images or cls.images[name].name not in D.images:
        cls.images[name] = D.images.load(next(p for p in (os.path.join(q, name + '.png') for q in (os.path.join(HERE, 'maps'), os.path.join(BOSS, 'maps'))) if os.path.exists(p)))
    return cls.images[name]
kit.Paint.img = _img




# Texture room. The shared unwrap packs in rows of boxes, which leaves most of the picture empty with this many small parts.
def unwrap(obs, margin=.0012, angle=75):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    act = []; seen = set()
    for o in obs:
        if o.data.name in seen: continue
        seen.add(o.data.name); act.append(o); o.select_set(True)
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV')
    bpy.context.view_layer.objects.active = act[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(angle), island_margin=0, area_weight=.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in act:
        uv = o.data.uv_layers[0].data; a = np.empty(len(uv) * 2, np.float32); uv.foreach_get('uv', a); uv.foreach_set('uv', a * o.get('texel', 1))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', margin_method='FRACTION', margin=margin, shape_method='CONCAVE', scale=True); bpy.ops.object.mode_set(mode='OBJECT'); return act
kit.unwrap = unwrap


def spread(im, blank, n=8):
    """Colors grow n pixels out of their islands, but never over another one, which Blender's own margin does."""
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); full = (np.abs(a[..., :3] - np.array(blank)) > .004).any(-1)
    for _ in range(n):
        s = np.zeros_like(a[..., :3]); c = np.zeros((h, w), np.float32)
        for y, x in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): q = np.roll(full, (y, x), (0, 1)); s += np.roll(a[..., :3], (y, x), (0, 1)) * q[..., None]; c += q
        k = ~full & (c > 0); a[k, :3] = s[k] / c[k][:, None]; full |= k
    im.pixels.foreach_set(a.ravel()); im.update()
BLANK = {'color': (.2, .2, .2), 'orm': (.2, .2, .2), 'normal': (.5, .5, 1)}
exec(__import__('inspect').getsource(kit.bake_atlas).replace('margin=10, use_clear=False)', 'margin=0, use_clear=False); spread(im, BLANK[tag])'), kit.__dict__); kit.spread, kit.BLANK = spread, BLANK; bake_atlas = kit.bake_atlas
