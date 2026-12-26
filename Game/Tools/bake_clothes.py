"""Turns the clothes for every map that has some into plain meshes for the crowd: python bake_clothes.py <ArtCache> <art folder>

Reads ArtCache/clothes/glb from export_clothes.py and writes ArtCache/clothes/<Kind>. They move with the coast's pictures of movements, so nothing the crowd already has is written again:
crowd.json only says in which order the bones are. Each point carries its three strongest bones, as bake_crowd.py explains.
"""
import io, json, os, shutil, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake_props as b
from clothes import FILES, KINDS, ON, PICTURES

cache, art = sys.argv[1:3]
out = os.path.join(cache, 'clothes'); about = next(p for p in (os.path.join(cache, 'crowd', 'crowd.json'), os.path.join(cache, '..', 'Content', 'Data', 'crowd.json')) if os.path.exists(p)); kinds = json.load(open(about))['kinds']


def picture(g, i): return Image.open(io.BytesIO(g.view(g.j['images'][g.j['textures'][g.j['materials'][i]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView'])[0])).convert('RGB')


def sheet(g, found):
    """One picture for everything on these meshes, side by side if there are several. Gives the picture and each material's place in it."""
    mats = list(dict.fromkeys(p['material'] for n in found for p in g.j['meshes'][n['mesh']]['primitives'])); pictures, places = [], {}
    for m in mats:
        im = picture(g, m); same = next((k for k, x in enumerate(pictures) if x.tobytes() == im.tobytes()), None)
        if same is None: same = len(pictures); pictures.append(im)
        places[m] = same
    size = max(im.size for im in pictures); whole = Image.new('RGB', (size[0] * len(pictures), size[1]))
    for k, im in enumerate(pictures): whole.paste(im if im.size == size else im.resize(size), (k * size[0], 0))
    return whole, places


def mesh(g, node, order, places, path):
    skin = g.j['skins'][0]; names = [g.nodes[i]['name'] for i in skin['joints']]
    if sorted(names) != sorted(order): raise SystemExit(f"{node['name']}: different skeleton: {sorted(set(names) ^ set(order))}")
    to = np.array([order.index(n) for n in names]); s = dict(at={}, tris=[], n=0); wide = max(places.values()) + 1
    for p in g.j['meshes'][node['mesh']]['primitives']:
        a = p['attributes']; j, w = to[g.get(a['JOINTS_0']).astype(int)], g.get(a['WEIGHTS_0']).astype(float); q = np.argsort(-w, 1)[:, :3]
        j, w = np.take_along_axis(j, q, 1), np.take_along_axis(w, q, 1); w /= w.sum(1, keepdims=True); uv = g.get(a['TEXCOORD_0']).astype(float)
        if wide > 1:
            if uv.min() < -.001 or uv.max() > 1.001: raise SystemExit(f"{node['name']}: its picture repeats")
            uv = np.stack([(uv[:, 0] + places[p['material']]) / wide, uv[:, 1]], 1)
        for key, v in dict(POSITION=g.get(a['POSITION']), NORMAL=g.get(a['NORMAL']), TEXCOORD_0=uv, TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1)).items(): s['at'].setdefault(key, []).append(np.asarray(v, np.float32))
        s['tris'].append(g.get(p['indices']).reshape(-1, 3).astype(int) + s['n']); s['n'] += len(j)
    b.save(path, dict(Crowd=s)); return sum(len(t) for t in s['tris'])


for kind, (file, looks) in KINDS.items():
    folder = os.path.join(out, kind); shutil.rmtree(folder, ignore_errors=True); os.makedirs(folder); order = kinds['Surfer' if kind == 'Gear' else kind]['bones']; wears = []
    for on in ON:
        name = f'{file}-{on.lower()}'
        if name not in FILES or not os.path.exists(os.path.join(out, 'glb', name + '.glb')): continue
        near = lambda c: os.path.join(os.path.dirname(FILES[name]), f'{name}-color-{c}.png').replace(os.sep, '/')
        PICTURES.update({f'Small{c.upper()}{on}': near(c) for c in 'bc' if file == 'small-surfer' and f'Small{c.upper()}{on}' not in PICTURES and os.path.exists(os.path.join(art, near(c)))})
        g = b.Glb(os.path.join(out, 'glb', name + '.glb')); shared = {}
        for look, start in looks.items():
            found = sorted((n for n in g.nodes if 'mesh' in n and n['name'].startswith(start + '_LOD')), key=lambda n: n['name'])
            # A work in progress may have just one look. Never renumber a distant mesh into a gap.
            if len(found) not in (3, 4) or any(not node['name'].startswith(f'{start}_LOD{i}') for i, node in enumerate(found)):
                print(f'{look}{on}: incomplete set of meshes, keeping the coast look')
                continue
            own = PICTURES.get(look + on)
            if (look in ('SmallB', 'SmallC') and not own) or (own and not os.path.isfile(os.path.join(art, own))):
                print(f'{look}{on}: missing picture, keeping the coast look')
                continue
            whole, places = sheet(g, found); key = own or whole.tobytes()
            if key not in shared:
                shared[key] = look + on; to = os.path.join(folder, f'T_{look}{on}_Base.png')
                if own: shutil.copy(os.path.join(art, own), to)
                else: whole.save(to)
            wears.append(dict(name=look + on, picture=shared[key])); print(look + on, 'wears', shared[key], [mesh(g, n, order, places, os.path.join(folder, f'{look}{on}_{l}.glb')) for l, n in enumerate(found)], 'triangles')
    json.dump(wears, open(os.path.join(folder, 'wears.json'), 'w'), indent=1)
