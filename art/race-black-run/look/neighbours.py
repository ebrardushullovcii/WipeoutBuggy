"""Takes the colours of both neighbours, and where the moon's landmarks stand, so the race shows the real maps at both ends.

  python look/neighbours.py <painted ski valley .blend> [../map-moon/moon-look.blend]        writes data/neighbours-look.npz
Only when one of the maps was painted anew."""
import json, sys
from pathlib import Path
import bpy, numpy as np
sys.path[:0] = ['source']
from land import N, map_coordinates
SKI = sys.argv[1]; MOON = sys.argv[2] if len(sys.argv) > 2 else '../map-moon/moon-look.blend'; out = {}
def colours(name, gx, gy):
    """Colours of a ground of square cells at the points of a coarser grid, as they'd stand in a hex code."""
    me = bpy.data.objects[name].data; n = len(me.vertices); co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); c = np.empty(n * 4, 'f'); me.color_attributes['Dye'].data.foreach_get('color', c); c = c.reshape(-1, 4)[:, :3]
    x, y = np.unique(np.round(co[:, 0], 2)), np.unique(np.round(co[:, 1], 2)); im = np.zeros((len(y), len(x), 3)); im[np.searchsorted(y, np.round(co[:, 1], 2)), np.searchsorted(x, np.round(co[:, 0], 2))] = c
    q = [np.interp(v, g, np.arange(len(g))) for v, g in ((gy, y), (gx, x))]; j, i = np.meshgrid(*q, indexing='ij'); return (np.clip(np.stack([map_coordinates(im[..., k], [j, i], order=1) for k in range(3)], -1), 0, 1) ** (1 / 2.2) * 255 + .5).astype('u1')
bpy.ops.wm.open_mainfile(filepath=str(Path(MOON).resolve())); out['moon'] = colours('Moon • ground', N['moon_x'], N['moon_y'])
kinds = {'Swan rocket': 'swan', 'Lever': 'lever', 'Lever arm': 'arm', 'Ski jumper': 'jumper', 'Dust puff 0': 'puff0', 'Dust puff 1': 'puff1', 'Dust puff 2': 'puff2', 'Kicker': 'kicker'}
out['things'] = json.dumps([[kinds[o.data.name], [[round(float(v), 4) for v in r] for r in o.matrix_world]] for o in bpy.data.objects if o.type == 'MESH' and o.data.name in kinds])
bpy.ops.wm.open_mainfile(filepath=str(Path(SKI).resolve())); out['ski'] = colours('Ski valley • ground', N['ski_x'], N['ski_y'])
np.savez_compressed('data/neighbours-look.npz', **out); print('NEIGHBOURS', {k: getattr(v, 'shape', len(v)) for k, v in out.items()}, len(json.loads(out['things'])), 'things', round(Path('data/neighbours-look.npz').stat().st_size / 1e3), 'kB')
