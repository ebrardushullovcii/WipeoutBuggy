"""The weapons for the page: every piece the game names, standing still, small and with its colours in the corners. python weapons.py <repo> <out folder> [only these pieces]

Which pieces there are comes from the game's own importer, Game/Tools/bake_props.py and export_weapons.py.
"""
import bpy, ast, json, os, re, sys
import numpy as np
repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); only = set(sys.argv[3:]); art = os.path.join(repo, 'art'); tools = os.path.join(repo, 'Game', 'Tools'); sys.path.insert(0, tools)
import bake_props
code = open(os.path.join(tools, 'export_weapons.py'), encoding='utf-8').read(); start = code.index('FILES = {'); end = code.index('\ndef drive()')
space = dict(os=os, re=re, np=np, art=art, sys=sys, __file__=os.path.join(tools, 'export_weapons.py'), out=out); exec(code[start:end], space); FILES = space['FILES']
MOST = 700; pictures = {}


def picture(img):
    if img.name not in pictures:
        w, h = img.size; px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); pictures[img.name] = px.reshape(h, w, 4)
    return pictures[img.name]


def base(mat):
    """A plain colour, a picture or a painted layer, whatever the colour comes from."""
    if not mat or not mat.node_tree: return (.7, .7, .7), None, None
    b = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) or next((n for n in mat.node_tree.nodes if n.type == 'EMISSION'), None)
    if not b: return tuple(mat.diffuse_color[:3]), None, None
    s = b.inputs.get('Base Color') or b.inputs[0]; glow = b.inputs.get('Emission Color')
    if glow and b.inputs['Emission Strength'].default_value > .5 and not s.is_linked and (glow.is_linked or sum(s.default_value[:3]) < .1): s = glow
    seen, todo = set(), [s]
    while todo:
        k = todo.pop(0)
        for l in k.links:
            n = l.from_node
            if n in seen: continue
            seen.add(n)
            if n.type == 'TEX_IMAGE' and n.image: return None, n.image, None
            if n.type in ('VERTEX_COLOR', 'ATTRIBUTE'): return None, None, getattr(n, 'layer_name', '') or getattr(n, 'attribute_name', '')
            todo += list(n.inputs)
    return tuple(s.default_value[:3]), None, None


def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def mesh(o, root_inv, share):
    d = o.modifiers.new('Less', 'DECIMATE'); d.ratio = share
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); M = np.array(root_inv @ o.matrix_world)
    V = np.array([v.co for v in me.vertices]).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; uv = me.uv_layers.active; P, C = [], []; kinds = [base(m) for m in me.materials] or [((.7, .7, .7), None, None)]
    for t in me.loop_triangles:
        plain, img, layer = kinds[min(t.material_index, len(kinds) - 1)]; col = me.color_attributes.get(layer) if layer else me.color_attributes.active_color if layer == '' else None
        for l, v in zip(t.loops, t.vertices):
            x, y, z = V[v]; P.append((-y, z, -x))
            if img and uv and img.size[0]:
                a, b = uv.data[l].uv; px = picture(img); c = px[int(b % 1 * px.shape[0]) % px.shape[0], int(a % 1 * px.shape[1]) % px.shape[1], :3]; c = c if img.colorspace_settings.name == 'sRGB' else srgb(c)
            elif col: c = srgb(np.array(col.data[l if col.domain == 'CORNER' else v].color[:3]))
            else: c = srgb(np.array(plain or (.7, .7, .7)))
            C.append(c)
    flip = np.linalg.det(M[:3, :3]) > 0; P, C = np.array(P, float).reshape(-1, 3, 3), np.array(C, float).reshape(-1, 3, 3)
    e.to_mesh_clear(); o.modifiers.remove(d); return P, C


index, blob, at = {}, [], 0
for file, pieces in bake_props.PIECES.items():
    wanted = {n: p for n, p in pieces.items() if not only or n in only}
    path = os.path.join(art, FILES.get(file, '-') + '.blend')
    if not wanted or not os.path.exists(path): continue
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False); pictures.clear()
    for c in bpy.data.collections: c.hide_viewport = False
    for o in bpy.data.objects:
        o.hide_viewport = False
        if o.type == 'ARMATURE': o.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    for name, p in wanted.items():
        root = bpy.data.objects.get(p.get('root', name).lstrip('^')) or bpy.data.objects.get(name)
        if not root: print('no root', file, name); continue
        below = [root, *root.children_recursive]; ms = [o for o in below if o.type == 'MESH' and len(o.data.polygons)]
        ms = [o for o in ms if (not p.get('only') or any(o.name.startswith(k) for k in p['only'])) and not any(o.name.startswith(k) for k in p.get('but', ())) and not o.get('icon_only')]
        stem = lambda o: re.sub(r'_LOD\d$', '', o.name); best = {}
        for o in ms:
            k = int(o.name[-1]) if re.search(r'_LOD\d$', o.name) else 0; had = best.get(stem(o))
            if not had or abs(k - 1) < abs(had[0] - 1): best[stem(o)] = k, o
        ms = [o for _, o in best.values()]
        if not ms: print('nothing', file, name); continue
        inv = root.matrix_world.inverted() if not p.get('root', '').startswith('^') else root.matrix_world.inverted()
        total = sum(sum(len(f.vertices) - 2 for f in o.data.polygons) for o in ms); parts = [mesh(o, inv, min(1, MOST / max(1, total))) for o in ms if o.name in bpy.context.view_layer.objects]
        if not parts: continue
        P, C = np.concatenate([a for a, _ in parts]), np.concatenate([c for _, c in parts])
        if not len(P): continue
        size = float(abs(P).max()) or 1; b = np.round(P / size * 32767).astype('<i2').tobytes() + np.round(np.clip(C, 0, 1) * 255).astype('u1').tobytes(); b += b'\0' * (-len(b) % 4)
        index[name] = [at, len(P) * 3, round(size, 4)]; at += len(b); blob.append(b)
json.dump(index, open(os.path.join(out, 'weapons.json'), 'w'), separators=(',', ':')); open(os.path.join(out, 'weapons.bin'), 'wb').write(b''.join(blob)); print(len(index), 'pieces', round(at / 1e6, 2), 'MB')
