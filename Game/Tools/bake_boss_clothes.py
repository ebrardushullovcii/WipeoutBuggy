"""Turns the bosses who come back halfway in new clothes into plain meshes for the crowd: python bake_boss_clothes.py <ArtCache>

Reads ArtCache/boss-clothes/glb from export_boss_clothes.py and writes ArtCache/boss-clothes/<Kind>, one model for every damage step and distance. The boss keeps his moves, his pictures and his paints, unless boss_clothes.py gives him his picture in new colours, so crowd.json isn't changed, only read:
it says in which order his bones are and what his pictures are called. The form of a point is explained in bake_crowd.py. What is see-through gets the paint Crowd_glass, with its colour and how solid it is in the points.
"""
import io, json, os, re, shutil, struct, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake_props as b
from boss_clothes import BOSSES

cache = sys.argv[1]; out = os.path.join(cache, 'boss-clothes')
about = next(p for p in (os.path.join(cache, 'crowd', 'crowd.json'), os.path.join(cache, '..', 'Content', 'Data', 'crowd.json')) if os.path.exists(p)); kinds = json.load(open(about))['kinds']


def color_of(mat): return mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')


def main_picture(g):
    """The boss's own picture, small, for finding colours in it: the one that most of his parts show."""
    uses = {}
    for m in g.j['meshes']:
        for p in m['primitives']:
            t = color_of(g.j['materials'][p['material']])
            if t: k = g.j['textures'][t['index']]['source']; uses[k] = uses.get(k, 0) + 1
    i = max(uses, key=uses.get); im = Image.open(io.BytesIO(g.view(g.j['images'][i]['bufferView'])[0])).convert('RGB'); return i, np.asarray(im.resize((256, 256), Image.BOX)).astype(float) / 255


def spot(small, mat, told):
    """Where the boss's picture has the colour of a plain material."""
    lin = np.array(mat['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1])[:3]); want = np.where(lin < .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)
    d = ((small - want) ** 2).sum(-1); y, x = np.unravel_index(d.argmin(), d.shape); told[mat['name']] = round(float(d.min() ** .5), 3); return np.array([(x + .5) / 256, (y + .5) / 256])


def save(path, prims):
    """prims: for every paint its numbers per point and its triangles. bake_props.save() has no place for four numbers."""
    views, acc, data, made = [], [], b'', []
    def add(a, kind, target):
        nonlocal data
        raw = a.tobytes(); data += b'\0' * (-len(data) % 4); views.append(dict(buffer=0, byteOffset=len(data), byteLength=len(raw), target=target)); data += raw
        e = dict(bufferView=len(views) - 1, componentType=5126 if a.dtype == np.float32 else 5125, count=a.size if kind == 'SCALAR' else len(a), type=kind)
        if kind == 'VEC3': e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        acc.append(e); return len(acc) - 1
    for i, s in enumerate(prims.values()):
        at = {k: add(np.ascontiguousarray(np.concatenate(v), np.float32), f'VEC{v[0].shape[1]}', 34962) for k, v in s['at'].items()}
        made.append(dict(attributes=at, indices=add(np.concatenate(s['tris']).astype(np.uint32).ravel(), 'SCALAR', 34963), material=i))
    data += b'\0' * (-len(data) % 4); n = os.path.basename(path)[:-4]
    j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=n)], materials=[dict(name=m) for m in prims], meshes=[dict(name=n, primitives=made)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(data))])
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(data)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(data), b'BIN\0') + data)


folders = set()
for name, how in BOSSES.items():
    src = os.path.join(out, 'glb', name + '.glb')
    if not os.path.exists(src): continue
    kind = kinds.get(how['kind'])
    if not kind: raise SystemExit(f"{name}: {how['kind']} isn't in the crowd yet. Run Import-Bosses.ps1 or Import-Art.ps1 -Only crowd first")
    folder = os.path.join(out, how['kind'])
    if folder not in folders: shutil.rmtree(folder, ignore_errors=True); os.makedirs(folder); folders.add(folder); wears = []
    g = b.Glb(src); names = [g.nodes[i]['name'] for i in g.j['skins'][0]['joints']]; order = kind['bones']; own, small = main_picture(g); told = {}
    if sorted(names) != sorted(order): raise SystemExit(f'{name}: different skeleton: {sorted(set(names) ^ set(order))}')
    to = np.array([order.index(n) for n in names])
    for look in kind['looks']:
        step = look['name'][len(how['look']):]
        if not look['name'].startswith(how['look']) or step not in '0123': continue
        parts = {}
        for n in g.nodes:
            if 'mesh' not in n: continue
            code = re.match(r'[^_]+_(D\d_)?([^_]+)', n['name'])
            if not code[1] and step in code[2]: parts.setdefault(int((re.search(r'_LOD(\d)$', n['name']) or [0, 0])[1]), []).append(n['mesh'])
        paints = dict(Crowd=look['picture'], **look.get('more', {}))
        for level in sorted(parts):
            prims = {}
            for p in (p for i in parts[level] for p in g.j['meshes'][i]['primitives']):
                a = p['attributes']; mat = g.j['materials'][p['material']]; t = color_of(mat); glass = mat['name'].endswith(' glass'); slot = 'Crowd'
                j, w = to[g.get(a['JOINTS_0']).astype(int)], g.get(a['WEIGHTS_0']).astype(float); q = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, q, 1), np.take_along_axis(w, q, 1); w /= w.sum(1, keepdims=True)
                if glass: slot, uv = 'Crowd_glass', np.zeros((len(j), 2))
                elif t: uv = g.get(a['TEXCOORD_0']); slot += '' if g.j['textures'][t['index']]['source'] == own else '_' + re.findall(r'\w+', mat['name'])[-1]
                else: uv = np.tile(spot(small, mat, told), (len(j), 1))
                if not glass and slot not in paints: raise SystemExit(f"{name}: {mat['name']} has a picture that {look['name']} doesn't have")
                s = prims.setdefault(slot, dict(at={}, tris=[], n=0)); d = dict(POSITION=g.get(a['POSITION']), NORMAL=g.get(a['NORMAL']), TEXCOORD_0=uv, TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1))
                if glass and ('COLOR_0' not in a or g.get(a['COLOR_0']).shape[1] != 4): raise SystemExit(f'{name}: the glass has no colour with four numbers in its points')
                if slot != 'Crowd' and 'COLOR_0' in a: d['COLOR_0'] = g.get(a['COLOR_0'])
                for k, v in d.items(): s['at'].setdefault(k, []).append(np.asarray(v, np.float32))
                s['tris'].append(g.get(p['indices']).reshape(-1, 3).astype(int) + s['n']); s['n'] += len(j)
            save(os.path.join(folder, f"{look['name']}{how['on']}_{level}.glb"), prims); print(look['name'] + how['on'], level, {k: sum(len(t) for t in s['tris']) for k, s in prims.items()}, 'triangles')
        wear = dict(name=look['name'] + how['on'], paints=paints)
        if how.get('picture'):      # his own picture in new colours: a paint like his with that picture in it
            wear['like'] = {look['picture'] + how['on']: look['picture']}; paints['Crowd'] = look['picture'] + how['on']; sheet = os.path.join(folder, f"T_{paints['Crowd']}_Base.png")
            if not os.path.exists(sheet): Image.open(io.BytesIO(g.view(g.j['images'][own]['bufferView'])[0])).convert('RGB').save(sheet)
        wears.append(wear)
    print(name, 'colours are off by', told); json.dump(wears, open(os.path.join(folder, 'wears.json'), 'w'), indent=1)
