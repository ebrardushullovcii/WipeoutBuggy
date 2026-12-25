"""Makes one draw order out of two: the painted and the glowing part of a weapon use the same pictures, only one of them shines. Unreal still draws them one after the other.

  python join_paints.py <folder that bake_props.py wrote>

bake_props.py does this by itself. Run it alone to join what's baked already, then import with Import-Weapons.ps1 -Step import.
Every piece comes out in "joined" next to "pieces", with both parts under the material of the painted one. The glowing part's picture coordinates are shifted by SHIFT whole pictures,
where the picture looks exactly the same, and the material in build_weapons.py adds GlowMore to the glow of everything over there. Nothing else about a model changes.
"""
import collections, glob, json, os, struct, sys
import numpy as np

SHIFT = 8  # whole pictures to the right


def read(path):
    with open(path, 'rb') as f: b = f.read()
    n = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def used(j): return [m['name'] for m in j['materials']]


def glow(s): return min(s['glow'], 5)


def twins(notes, pieces):
    """Which material takes in which other one: the same in everything but its glow. When several fit, the one that shares the most models with it. notes: materials.json, pieces: the materials of every piece."""
    def same(name):
        s, low = notes[name], name.lower()
        if s.get('see') or not s.get('base') or any(w in low for w in ('glass', 'water', 'wind', 'splash')): return None  # these get other looks in build_weapons.py
        return s['base'], s.get('orm'), tuple(round(c, 4) for c in s['color']), round(s['rough'], 4), round(s['metal'], 4)
    count = collections.defaultdict(collections.Counter)
    for names in pieces:
        for a in names:
            for b in names:
                if a != b and same(a) and same(a) == same(b) and (glow(notes[a]), a) < (glow(notes[b]), b): count[a][b] += 1
    return {a: min(c, key=lambda b: (-c[b], b)) for a, c in sorted(count.items())}


def corners(j, data):
    """The largest picture coordinate to the right or left, for every material of a piece."""
    out = {}
    for p in j['meshes'][0]['primitives']:
        a = j['accessors'][p['attributes']['TEXCOORD_0']]; uv = np.frombuffer(data, '<f4', a['count'] * 2, j['bufferViews'][a['bufferView']]['byteOffset'])
        out[used(j)[p['material']]] = float(np.abs(uv[::2]).max())
    return out


def join(path, out, pairs):
    """Writes the piece again. Returns how many parts it lost."""
    j, data = read(path); names = used(j); parts = []
    def get(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = dict(SCALAR=1, VEC2=2, VEC3=3)[a['type']]
        return np.frombuffer(data, {5126: '<f4', 5125: '<u4'}[a['componentType']], a['count'] * w, v['byteOffset']).reshape(a['count'], w)
    for p in j['meshes'][0]['primitives']: parts.append([names[p['material']], {k: get(i) for k, i in p['attributes'].items()}, get(p['indices'])])
    lost = 0
    for host, lit in pairs.items():
        a, b = (next((p for p in parts if p[0] == n), None) for n in (host, lit))
        if not a or not b: continue
        over = dict(b[1]); over['TEXCOORD_0'] = over['TEXCOORD_0'] + np.float32([SHIFT, 0])
        a[2] = np.concatenate([a[2], b[2] + len(a[1]['POSITION'])]); a[1] = {k: np.concatenate([v, over[k]]) for k, v in a[1].items()}
        parts = [p for p in parts if p is not b]; lost += 1
    views, acc, raw = [], [], b''
    def add(x, kind, target):
        nonlocal raw
        views.append(dict(buffer=0, byteOffset=len(raw), byteLength=x.nbytes, target=target)); raw += x.tobytes()
        e = dict(bufferView=len(views) - 1, componentType=5126 if x.dtype == np.float32 else 5125, count=len(x), type=kind)
        if kind == 'VEC3': e.update(min=x.min(0).tolist(), max=x.max(0).tolist())
        acc.append(e); return len(acc) - 1
    prims = [dict(attributes={k: add(np.ascontiguousarray(v), f'VEC{v.shape[1]}', 34962) for k, v in at.items()}, indices=add(np.ascontiguousarray(t), 'SCALAR', 34963), material=i) for i, (_, at, t) in enumerate(parts)]
    j.update(materials=[dict(name=p[0]) for p in parts], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(raw))]); j['meshes'][0]['primitives'] = prims
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    with open(out, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(raw)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(raw), b'BIN\0') + raw)
    return lost


def folder(baked):
    """All pieces of a folder. lit.json says how much the joined part shines, for every material that took one in."""
    files = sorted(glob.glob(os.path.join(baked, 'pieces', '*.glb'))); out = os.path.join(baked, 'joined'); os.makedirs(out, exist_ok=True)
    with open(os.path.join(baked, 'materials.json')) as f: notes = json.load(f)
    wide = [corners(*read(f)) for f in files]; lost = []
    far = {n for w in wide for n, u in w.items() if u > SHIFT / 2 - 1}  # a picture repeated this often reaches where only the shining parts may be
    pairs = {a: b for a, b in twins(notes, wide).items() if a not in far and b not in far}
    for old in set(os.listdir(out)) - {os.path.basename(f) for f in files}: os.remove(os.path.join(out, old))
    for f in files: lost.append(join(f, os.path.join(out, os.path.basename(f)), pairs))
    with open(os.path.join(out, 'lit.json'), 'w') as f:
        json.dump({a: glow(notes[b]) for a, b in pairs.items()}, f, indent=0)
    print('joined', sum(lost), 'glowing parts in', sum(map(bool, lost)), 'of', len(files), 'pieces:', ', '.join(f'{b} into {a}' for a, b in pairs.items()))


if __name__ == '__main__': folder(sys.argv[1])
