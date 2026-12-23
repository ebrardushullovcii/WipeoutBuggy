"""The coast at any height of the sea, for pictures and checks. Reads the map and the walking grid and never changes them."""
import gzip
import os
import struct

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ART = os.path.normpath(os.path.join(ROOT, '..', '..', '..')); REPO = os.path.dirname(ART)
HIGH = 6.0                                  # the storm tide, in metres. The sea is normally at 0.02
# colours of the map's own water by depth, measured on 'Reef • tide'
DEEP = np.array([-.5, 0, .3, .6, 1, 2, 3, 4, 8]); DYE = np.array([(.80, .98, .96), (.673, .968, .917), (.173, .873, .732), (.036, .796, .662), (.002, .739, .634), (.001, .501, .571), (0, .248, .504), (0, .188, .485), (0, .198, .462)])


def grid():
    """Heights in metres, what is blocked, and the corner of the first cell. The format is in data/README.md."""
    b = gzip.open(REPO + '/data/ground-coast.bin.gz').read(); _, w, h, cell, x0, y0, _ = struct.unpack('<IIIIiiI', b[4:32]); n = w * h
    return np.frombuffer(b, '<i2', n, 32).reshape(h, w) / 100, np.frombuffer(b, 'u1', n, 32 + 2 * n).reshape(h, w), x0 / 100, y0 / 100


def sheet(level, H, x0, y0, swell=0.):
    """A sheet of water that ends just inside the shore, painted by depth like the map's own."""
    h, w = H.shape; use = np.zeros((h, w), bool); low = H < level + .4; use[:-1, :-1] = low[:-1, :-1] | low[1:, :-1] | low[:-1, 1:] | low[1:, 1:]; use[-1] = use[:, -1] = False
    j, i = np.nonzero(use); a = j * w + i; f = np.stack([a, a + 1, a + w + 1, a + w], 1); keep, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 4); y, x = keep // w, keep % w; d = level - H[y, x]
    z = level + swell * (np.sin(x * .11 + y * .07) + np.sin(x * .05 - y * .13 + 1)) * np.clip(d / 4, 0, 1)
    me = bpy.data.meshes.new('Storm tide'); me.from_pydata(np.c_[x + x0 + .5, y + y0 + .5, z].tolist(), [], f.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f))
    c = np.stack([np.interp(d, DEEP, DYE[:, k]) for k in range(3)] + [np.ones(len(d))], 1).astype(np.float32); me.color_attributes.new('Dye', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.ravel()); me.update(); return me


def flood(level=HIGH, swell=0.):
    """Raises the sea in the open map file: the water, and the four ships with it."""
    s = bpy.context.scene; H, B, x0, y0 = grid(); o = bpy.data.objects.new('Storm tide', sheet(level, H, x0, y0, swell)); s.collection.objects.link(o); O = bpy.data.objects; o.data.materials.append(O['Reef • tide'].data.materials[0])
    for n in ('Reef • tide', 'Reef breaks', 'Atoll • whitecaps'): O[n].hide_render = True
    O['Pelagic'].location.z += level - .3
    for q in O:
        if q.name.startswith('Reef runner'): q.location.z += level
        if q.name.startswith('Skerry • foam'): q.location.z += level
    return H, B, x0, y0


def camera(eye, to, lens, name='Shot'):
    from mathutils import Vector as V
    c = bpy.data.objects.new(name, bpy.data.cameras.new(name)); s = bpy.context.scene; s.collection.objects.link(c); c.location = eye; c.rotation_euler = (V(to) - V(eye)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 6000; s.camera = c; return c


def render(path, percent=50, samples=12, size=(1600, 900)):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = percent
    s.render.image_settings.file_format = 'JPEG' if path.endswith('.jpg') else 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True); print('OUT', path, flush=True)


if __name__ == '__main__':                  # python tide.py [percent] [samples]: the island from above at high water
    import sys
    a = [int(q) for q in sys.argv[1:]] + [50, 8][len(sys.argv) - 1:]; bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend'); flood(); s = bpy.context.scene; s.camera = bpy.data.objects['plan']; render(ROOT + '/work/tide-from-above.png', a[0], a[1], (1600, 1000))
