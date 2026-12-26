"""One small paint for everything that only the cruise ship shows. The game takes no colours from points, so every face gets its place on a picture that holds every colour there is.
All models of the map share it, so they also share their paint in the game. Used by the scripts beside each model."""
import os, struct, zlib
import bpy, numpy as np
N, CELL = 32, 4      # 32 steps of red, green and blue, each colour 4 x 4 pixels, so that the game's compression can't mix two of them
W, H = N * 8 * CELL, N * 4 * CELL
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


def picture(path):
    """Written by hand, so that the same bytes come out on every computer and the game imports it once."""
    px = np.zeros((N * 4, N * 8, 3), np.uint8); ramp = np.round(np.arange(N) * 255 / (N - 1)).astype(np.uint8)
    for i in range(N): y, x = i // 8 * N, i % 8 * N; px[y:y + N, x:x + N] = np.stack(np.broadcast_arrays(ramp[None, :], ramp[:, None], ramp[i]), -1)
    px = px.repeat(CELL, 0).repeat(CELL, 1); raw = b''.join(b'\0' + r.tobytes() for r in px); part = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    data = b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>2I5B', W, H, 8, 2, 0, 0, 0)) + part(b'IDAT', zlib.compress(raw, 9)) + part(b'IEND', b'')
    if not os.path.exists(path) or open(path, 'rb').read() != data: open(path, 'wb').write(data)
def place(rgb):
    """Where a colour lies on the picture. rgb: n x 3, linear."""
    r, g, b = np.round(srgb(np.clip(rgb, 0, 1)) * (N - 1)).astype(int).T; return np.stack([((b % 8) * N + r + .5) * CELL / W, 1 - ((b // 8) * N + g + .5) * CELL / H], -1)


HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'ship-paint.png')
def look(name, rough=.45, glow=0., alpha=1.):
    """A material on that picture. The same name gives the same paint in the game, whatever file it comes from."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    picture(FILE); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(FILE, check_existing=True); t.interpolation = 'Closest'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = 0
    if glow: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    return m


def wear(me, looks, layer='Dye'):
    """Swaps a mesh's painted points for that picture. looks: for every material slot a material, or one for solid faces and one for see-through ones."""
    col = np.empty(len(me.vertices) * 4, np.float32); me.color_attributes[layer].data.foreach_get('color', col); col = col.reshape(-1, 4); n = len(me.polygons)
    slot = np.empty(n, int); me.polygons.foreach_get('material_index', slot); mean = np.array([col[list(p.vertices)].mean(0) for p in me.polygons]); uv = place(mean[:, :3]); mats, idx = [], []
    for i in range(n): m = looks[slot[i]]; m = m if not isinstance(m, tuple) else m[int(mean[i, 3] < .9)]; m in mats or mats.append(m); idx.append(mats.index(m))
    me.materials.clear(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', idx); [me.uv_layers.remove(l) for l in list(me.uv_layers)]; u = me.uv_layers.new(name='UV').data
    me.color_attributes.remove(me.color_attributes[layer])
    for i, p in enumerate(me.polygons):
        for l in p.loop_indices: u[l].uv = uv[i]
    me.update()


def export(path, objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=False, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=False,
                              export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True); print('GLB', os.path.basename(path), os.path.getsize(path) // 1024, 'KB')
