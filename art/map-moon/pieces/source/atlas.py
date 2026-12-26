"""One picture for all of the moon's own models. The models are painted in their points, in a layer called Dye. This unwraps them together, draws those colours into one shared picture and takes them out of the points."""
from math import ceil
import bpy, numpy as np
from mathutils import Vector


def srgb(c): c = np.clip(c, 0, 1); return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def paint(name, picture, rough=.45, glow=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough; i = t.nodes.new('ShaderNodeTexImage'); i.image = picture; t.links.new(i.outputs[0], p.inputs['Base Color'])
    if glow: t.links.new(i.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
    return m


def unwrap(objects, size, gap):
    """All of them together on one sheet, every metre as big as its detail needs: o['detail'] is 1 for something you see from close by."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.data.uv_layers.new(name='UVMap'); o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0, area_weight=.3)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in objects:
        u = o.data.uv_layers.active.data; a = np.empty(len(u) * 2, 'f'); u.foreach_get('uv', a); u.foreach_set('uv', a * o.get('detail', 1.))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=gap / size, margin_method='FRACTION', rotate=True); bpy.ops.object.mode_set(mode='OBJECT')


def draw(objects, size, back='3a4468'):
    """The colours of the points as a picture, with their edges drawn a few pixels further."""
    img = np.zeros((size, size, 3), 'f'); full = np.zeros((size, size), bool)
    for o in objects:
        me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); L = np.empty(n * 3, 'i'); me.loop_triangles.foreach_get('loops', L); q = np.empty(n * 3, 'i'); me.loop_triangles.foreach_get('vertices', q)
        uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers.active.data.foreach_get('uv', uv); d = me.color_attributes['Dye'].data; c = np.empty(len(d) * 4, 'f'); d.foreach_get('color', c); T = uv.reshape(-1, 2)[L].reshape(-1, 3, 2) * size - .5; C = srgb(c.reshape(-1, 4)[:, :3])[q].reshape(-1, 3, 3)
        for t, k in zip(T, C):
            x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int); (ax, ay), (bx, by), (cx, cy) = t; area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(area) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(max(x0, 0), min(x1, size - 1) + 1), np.arange(max(y0, 0), min(y1, size - 1) + 1)); w1 = ((X - ax) * (cy - ay) - (cx - ax) * (Y - ay)) / area; w2 = ((bx - ax) * (Y - ay) - (X - ax) * (by - ay)) / area; w = np.stack([1 - w1 - w2, w1, w2], -1)
            on = (w > -.02).all(-1); w = np.clip(w, 0, 1); w /= w.sum(-1, keepdims=True); img[Y[on], X[on]] = (w @ k)[on]; full[Y[on], X[on]] = True
    for _ in range(6):
        s = np.zeros_like(img); n = np.zeros((size, size), 'f')
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): f = np.roll(full, (dy, dx), (0, 1)); s += np.roll(img, (dy, dx), (0, 1)) * f[..., None]; n += f
        new = ~full & (n > 0); img[new] = s[new] / n[new][:, None]; full |= new
    img[~full] = np.array(list(bytes.fromhex(back))) / 255; return img


def share(objects, name, size=1024, gap=5, path=None, glow=1.6):
    """Gives everybody the shared picture. Whatever wore a paint with "glow" in its name shines by itself."""
    unwrap(objects, size, gap); a = draw(objects, size); i = bpy.data.images.new(name, size, size); i.pixels.foreach_set(np.dstack([a, np.ones((size, size), 'f')]).astype('f').ravel()); i.filepath_raw = path; i.file_format = 'PNG'; i.save(); i.pack()
    plain, lit = paint(name, i), paint(name + ' lit', i, .5, glow)
    for o in objects:
        me = o.data; shines = [('glow' in m.name or 'lit' in m.name) for m in me.materials]; k = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', k); on = np.array(shines or [False])[np.minimum(k, max(0, len(shines) - 1))]; me.materials.clear()
        for m, there in ((plain, not on.all()), (lit, on.any())): there and me.materials.append(m)
        me.polygons.foreach_set('material_index', (on & (not on.all())).astype('i')); me.color_attributes.remove(me.color_attributes['Dye'])
    return i
