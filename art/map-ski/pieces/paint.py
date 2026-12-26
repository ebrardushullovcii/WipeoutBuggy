"""The one paint that all the valley's own pieces share: ski-colours.png and the material "Ski pieces".

The game keeps no colours in the points, so every piece finds its colours in one small picture. dress(mesh) takes the painted layer (Dye) that the modelling tools leave behind and turns it into places in the picture:

- the left part has a column for each colour, from dark at the bottom to bright at the top, so painted shadows stay soft,
- the strip on the right is snow, from the deepest blue fold to the lit top.

colours.json remembers which column is which. It only grows, so pieces that are made already keep their colours."""
import json
from pathlib import Path
import bpy, numpy as np

HERE = Path(__file__).resolve().parent
COLUMNS, WIDE, TALL, DARK, BRIGHT = 60, 8, 128, .35, 1.25
hexed = lambda h: np.array(list(bytes.fromhex(h))) / 255.
SNOW_UP = [(0, '5c93dc'), (.33, '8fb4e6'), (.66, 'c3d7f2'), (1, 'f4f6fb')]     # deepest fold, underside, shade, lit
KEPT = HERE / 'colours.json'
columns = [np.array(c) for c in json.loads(KEPT.read_text())] if KEPT.exists() else []


def snow_at(t): return np.array([np.interp(t, [a for a, _ in SNOW_UP], [hexed(h)[k] for _, h in SNOW_UP]) for k in range(3)]).T


LINE = np.linspace(0, 1, 201); ON_SNOW = snow_at(LINE)


def as_snow(c):
    d = np.abs(ON_SNOW - c).max(1); i = int(d.argmin()); return LINE[i], d[i]


def column(c):
    """The column with this hue, and how bright it is there. A new one if none is close enough."""
    best = None
    for i, k in enumerate(columns):
        s = float(np.clip(c @ k / (k @ k), DARK, BRIGHT)); d = np.abs(k * s - c).max()
        if best is None or d < best[2]: best = i, s, d
    if best and best[2] < .035: return best[:2]
    if len(columns) >= COLUMNS: return best[:2]
    columns.append(np.round(c, 3)); return len(columns) - 1, 1.


def dress(me):
    """Colours from the layer Dye to places in the picture. A face whose corners differ stays in one column, or on the snow."""
    dye = np.zeros(len(me.loops) * 4, 'f'); me.color_attributes['Dye'].data.foreach_get('color', dye); dye = np.clip(dye.reshape(-1, 4)[:, :3], 0, 1) ** (1 / 2.2)
    uv = np.zeros((len(me.loops), 2), 'f'); full = COLUMNS * WIDE + 32; known = {}
    for p in me.polygons:
        L = list(p.loop_indices); C = dye[L]; key = tuple(np.round(C, 2).ravel())
        if key not in known:
            snow = [as_snow(c) for c in C]
            if max(d for _, d in snow) < .05: known[key] = [((COLUMNS * WIDE + 16) / full, .02 + .96 * t) for t, _ in snow]
            else:
                i, _ = column(C[C.sum(1).argmax()]); k = columns[i]
                known[key] = [((i + .5) * WIDE / full, (np.clip(c @ k / (k @ k), DARK, BRIGHT) - DARK) / (BRIGHT - DARK) * .96 + .02) for c in C]
        uv[L] = known[key]
    layer = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); layer.data.foreach_set('uv', uv.ravel())
    me.materials.clear(); me.materials.append(material()); return me


def picture():
    full = COLUMNS * WIDE + 32; a = np.ones((TALL, full, 4), 'f'); up = np.clip((np.linspace(0, 1, TALL) - .02) / .96, 0, 1)
    for i, k in enumerate(columns): a[:, i * WIDE:(i + 1) * WIDE, :3] = np.clip(k[None] * (DARK + (BRIGHT - DARK) * up)[:, None], 0, 1)[:, None]
    a[:, COLUMNS * WIDE:, :3] = snow_at(up)[:, None]; return a


def material():
    m = bpy.data.materials.get('Ski pieces')
    if m: return m
    m = bpy.data.materials.new('Ski pieces'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .5
    full = COLUMNS * WIDE + 32; i = bpy.data.images.new('ski-colours', full, TALL); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = i; m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); return m


def finish():
    """Writes the picture with every colour that was asked for, and packs it into the open file. Call it before saving."""
    KEPT.write_text('[' + ',\n '.join(json.dumps([round(float(v), 3) for v in c]) for c in columns) + ']\n'); i = bpy.data.images.get('ski-colours')
    if i is None: return
    i.pixels.foreach_set(picture().ravel()); i.filepath_raw = str(HERE / 'ski-colours.png'); i.file_format = 'PNG'; i.save(); i.source = 'FILE'; i.filepath = str(HERE / 'ski-colours.png'); i.reload(); i.pack(); print(len(columns), 'of', COLUMNS, 'colours in ski-colours.png')
