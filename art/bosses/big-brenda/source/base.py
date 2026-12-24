"""Shared set-up for Big Brenda. Sculpting, paint, baking and clips come from the other bosses (../../source)."""
import sys, os, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); BOSS = os.path.join(os.path.dirname(ROOT), 'source'); ART = os.path.dirname(os.path.dirname(ROOT)); WORK = os.path.join(ROOT, 'work'); os.makedirs(WORK, exist_ok=True)
import bpy
for p in list(sys.path):      # Blender as a Python module keeps openvdb in a folder of its own
    q = os.path.join(p, 'bpy', '%d.%d' % bpy.app.version[:2], 'python', 'lib', 'python%d.%d' % sys.version_info[:2], 'site-packages')
    if os.path.isdir(q): sys.path.append(q)
sys.path.insert(1, BOSS)
import kit
from kit import *
from tools import put, coords, st, rig, world_clip, about, export, caster, lighter
ROOT = os.path.dirname(HERE)      # the kit has a ROOT of its own
KIT_MAPS = kit.MAPS; kit.MAPS = WORK; OWN = os.path.join(HERE, 'maps'); D = bpy.data
kit.unwrap.__defaults__ = (.0035, 62)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]


def img(cls, name):
    if name not in cls.images or cls.images[name].name not in bpy.data.images:
        p = os.path.join(OWN, name + '.png'); cls.images[name] = bpy.data.images.load(p if os.path.exists(p) else os.path.join(KIT_MAPS, name + '.png'))
    return cls.images[name]


kit.Paint.img = classmethod(img)


def cpu(s, samples): s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False


kit.gpu = cpu


def three(W):
    """Keep the three strongest weights per vertex and normalise."""
    names = list(W); A = np.stack([np.broadcast_to(W[n], np.shape(next(iter(W.values())))) for n in names], 1).astype(float)
    if A.shape[1] > 3: A = np.where(A < np.sort(A, 1)[:, -3][:, None], 0, A)
    A = np.where(A < .01, 0, A); A /= A.sum(1, keepdims=True); return {n: A[:, i] for i, n in enumerate(names) if A[:, i].any()}


def tag(o, name, w): o.name = o.data.name = name; return put(o, w)
