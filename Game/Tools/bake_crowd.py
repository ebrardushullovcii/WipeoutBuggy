"""Turns the animated surfers into plain meshes plus one small picture of bone movements, so hundreds can be drawn at once.

  python bake_crowd.py <output folder> [<Kind>:]<Look>=<file.glb>[+<lighter.glb>...][#start of its mesh names][@other picture.png] ...
  With #*2 one mesh is made of every part that belongs to damage step 2: the ones with a 2 in the S code of their name.

A kind is one sort of enemy. All its looks share the skeleton and the clips of the first one. Each point of a mesh carries its three strongest bones in extra UV sets:
UV1 = bones 1 and 2, UV2 = their weights, UV3 = bone 3 and its weight. In bones_<Kind>.exr every row is one frame, and every bone takes three pixels: the
top three rows of its matrix in Unreal's axes, with the movement in metres.
"""
import json, os, shutil, struct, sys
import numpy as np

LOOPS = {'Run', 'Idle', 'Slide', 'Ride', 'Cheer', 'Fly', 'Fall', 'Shuffle', 'Tumble', 'Drive', 'Walk', 'Doors_Drop_Loop', 'Block_Loop', 'Stunned'}  # everything else plays once
FPS = 30
TYPES = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
WIDTH = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


class Glb:
    def __init__(self, path):
        b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
        self.j = json.loads(b[20:20 + n]); self.bin = b[28 + n:]

    def view(self, i):
        v = self.j['bufferViews'][i]; a = v.get('byteOffset', 0); return self.bin[a:a + v['byteLength']], v.get('byteStride')

    def get(self, i):
        a = self.j['accessors'][i]; raw, stride = self.view(a['bufferView']); t = np.dtype('<' + TYPES[a['componentType']]); w = WIDTH[a['type']]; o = a.get('byteOffset', 0)
        if stride and stride != t.itemsize * w: out = np.stack([np.frombuffer(raw, t, w, o + k * stride) for k in range(a['count'])])
        else: out = np.frombuffer(raw, t, a['count'] * w, o).reshape(a['count'], w)
        return out / np.iinfo(t).max if a.get('normalized') else out


def quat(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def sample(times, values, at, turn):
    times = times[:, 0]; k = np.clip(np.searchsorted(times, at, 'right') - 1, 0, len(times) - 1); n = np.minimum(k + 1, len(times) - 1)
    f = np.where(n > k, (at - times[k]) / np.maximum(times[n] - times[k], 1e-9), 0)[:, None].clip(0, 1); a, b = values[k], values[n]
    if turn:
        b = np.where((a * b).sum(1, keepdims=True) < 0, -b, b); v = a + (b - a) * f; return v / np.linalg.norm(v, axis=1, keepdims=True)
    return a + (b - a) * f


def bones(g, order):
    """Skinning matrices of every bone for every frame of every clip, in glTF's axes."""
    nodes = g.j['nodes']; skin = g.j['skins'][0]; joints = skin['joints']; inv = g.get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    names = [nodes[i]['name'] for i in joints]; up = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}
    if order is None: order = names
    if sorted(order) != sorted(names): raise SystemExit(f'different skeleton: {sorted(set(order) ^ set(names))}')
    frames, clips = [], {}
    for anim in g.j['animations']:
        name = anim['name'].split('|')[-1].strip(); loop = name in LOOPS
        ch = {(c['target']['node'], c['target']['path']): anim['samplers'][c['sampler']] for c in anim['channels']}
        first = min(g.get(s['input']).min() for s in ch.values()); last = max(g.get(s['input']).max() for s in ch.values())
        n = int(round((last - first) * FPS)) + 1; at = first + np.arange(n) / FPS; made = {}
        def world(i):
            if i in made: return made[i]
            x = nodes[i]; m = np.tile(np.eye(4), (n, 1, 1))
            if 'matrix' in x: m[:] = np.array(x['matrix']).reshape(4, 4).T
            else:
                val = {}
                for path, base in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1])):
                    s = ch.get((i, path)); val[path] = sample(g.get(s['input']), g.get(s['output']).astype(float), at, path == 'rotation') if s else np.tile(np.array(x.get(path, base), float), (n, 1))
                m[:, :3, :3] = quat(val['rotation']) * val['scale'][:, None, :]; m[:, :3, 3] = val['translation']
            made[i] = world(up[i]) @ m if i in up else m
            return made[i]
        clips[name] = dict(start=sum(len(f) for f in frames), count=n, fps=FPS, loop=bool(loop))
        frames.append(np.stack([world(joints[names.index(b)]) @ inv[names.index(b)] for b in order], 1))
    return order, names, np.concatenate(frames), clips


def spot(g, mat):
    """Where the picture has the colour of a plain material, so everything can share the one picture."""
    import io
    from PIL import Image
    tex = next(m['pbrMetallicRoughness']['baseColorTexture']['index'] for m in g.j['materials'] if 'baseColorTexture' in m.get('pbrMetallicRoughness', {}))
    im = Image.open(io.BytesIO(g.view(g.j['images'][g.j['textures'][tex]['source']]['bufferView'])[0])).convert('RGB'); im = np.asarray(im.resize((256, 256), Image.BOX)).astype(float) / 255
    lin = np.array((mat['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1]))[:3]); want = np.where(lin < .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)
    d = ((im - want) ** 2).sum(-1); y, x = np.unravel_index(d.argmin(), d.shape); print('  ', mat['name'], 'uses the colour at', x, y, 'off by', round(float(d.min() ** .5), 3)); return np.array([(x + .5) / 256, (y + .5) / 256])


def exr(path, rgba):
    """A plain uncompressed half-float EXR."""
    h, w, _ = rgba.shape; half = rgba.astype('<f2')
    attr = lambda n, t, d: n.encode() + b'\0' + t.encode() + b'\0' + struct.pack('<i', len(d)) + d
    chans = b''.join(c.encode() + b'\0' + struct.pack('<iBBBBii', 1, 0, 0, 0, 0, 1, 1) for c in 'ABGR') + b'\0'
    box = struct.pack('<4i', 0, 0, w - 1, h - 1)
    head = struct.pack('<ii', 20000630, 2) + attr('channels', 'chlist', chans) + attr('compression', 'compression', b'\0') + attr('dataWindow', 'box2i', box) + attr('displayWindow', 'box2i', box) \
        + attr('lineOrder', 'lineOrder', b'\0') + attr('pixelAspectRatio', 'float', struct.pack('<f', 1)) + attr('screenWindowCenter', 'v2f', struct.pack('<2f', 0, 0)) + attr('screenWindowWidth', 'float', struct.pack('<f', 1)) + b'\0'
    size = w * 8; at = len(head) + 8 * h
    with open(path, 'wb') as f:
        f.write(head); f.write(b''.join(struct.pack('<Q', at + y * (size + 8)) for y in range(h)))
        for y in range(h): f.write(struct.pack('<ii', y, size) + half[y][:, [3, 2, 1, 0]].T.tobytes())


def save_glb(path, arrays, tris):
    views, acc, data = [], [], b''
    def add(a, kind, target):
        nonlocal data
        raw = a.tobytes(); data += b'\0' * (-len(data) % 4); views.append(dict(buffer=0, byteOffset=len(data), byteLength=len(raw), target=target)); data += raw
        e = dict(bufferView=len(views) - 1, componentType=5126 if a.dtype == np.float32 else 5125, count=len(a) if kind != 'SCALAR' else a.size, type=kind)
        if len(acc) == 0: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        acc.append(e); return len(acc) - 1
    at = {k: add(np.ascontiguousarray(v, np.float32), 'VEC3' if v.shape[1] == 3 else 'VEC2', 34962) for k, v in arrays.items()}
    idx = add(tris.astype(np.uint32).ravel(), 'SCALAR', 34963); data += b'\0' * (-len(data) % 4)
    n = os.path.basename(path)[:-4]
    j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=n)], materials=[dict(name='Crowd')], meshes=[dict(name=n, primitives=[dict(attributes=at, indices=idx, material=0)])], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(data))])
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(data)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(data), b'BIN\0') + data)


out = os.path.join(sys.argv[1], 'crowd'); os.makedirs(out, exist_ok=True)
kinds, order, files, pictures = {}, {}, {}, {}
for arg in sys.argv[2:]:
    label, path = arg.split('=', 1); kind, look = label.split(':') if ':' in label else ('Surfer', label)
    path, _, other = path.partition('@'); path, _, only = path.partition('#'); path, *lighter = path.split('+'); g = files.setdefault(path, None) or Glb(path); files[path] = g
    folder = os.path.join(out, kind); os.makedirs(folder, exist_ok=True)
    first = kind not in kinds; o, names, frames, clips = bones(g, order.get(kind))
    if first:
        order[kind] = o; kinds[kind] = dict(looks=[], clips=clips, bones=o)
        P = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float)  # glTF is Y up, Unreal is Z up and mirrored
        m = np.zeros((*frames.shape[:2], 3, 4)); m[..., :3] = P @ frames[..., :3, :3] @ P; m[..., 3] = frames[..., :3, 3] @ P
        exr(os.path.join(folder, f'bones_{kind}.exr'), m.reshape(len(m), -1, 4)); print(kind, 'bones', m.shape, 'largest move', round(float(np.abs(m[..., 3]).max()), 2), 'm |', ', '.join(f"{n} {c['count']}" for n, c in clips.items()))
    if only.startswith('*'): lods = [(g, only, [n['mesh'] for n in g.j['nodes'] if 'mesh' in n and only[1] in n['name'].split('_')[1]])]
    else: lods = [(g, n['name'], [n['mesh']]) for n in sorted((n for n in g.j['nodes'] if 'mesh' in n and n['name'].startswith(only)), key=lambda n: n['name'])]
    for p in lighter: h = Glb(p); lods += [(h, n['name'], [n['mesh']]) for n in h.j['nodes'] if 'mesh' in n]
    for l, (h, label, mi) in enumerate(lods):
        nodes = h.j['nodes']; to = np.array([order[kind].index(nodes[i]['name']) for i in h.j['skins'][0]['joints']]); arr = {}; tris = []; base = 0
        for p in (p for i in mi for p in h.j['meshes'][i]['primitives']):
            a = p['attributes']; j, w = to[h.get(a['JOINTS_0']).astype(int)], h.get(a['WEIGHTS_0']).astype(float)
            k = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, k, 1), np.take_along_axis(w, k, 1); w /= w.sum(1, keepdims=True)
            uv = h.get(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(j), 2)); mat = h.j['materials'][p.get('material', 0)]
            if 'baseColorTexture' not in mat.get('pbrMetallicRoughness', {}): uv = np.tile(spot(h, mat), (len(j), 1))
            for key, v in dict(POSITION=h.get(a['POSITION']), NORMAL=h.get(a['NORMAL']), TEXCOORD_0=uv, TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1)).items(): arr.setdefault(key, []).append(np.asarray(v, np.float32))
            tris.append(h.get(p['indices']).reshape(-1, 3).astype(int) + base); base += len(j)
        save_glb(os.path.join(folder, f'{look}_{l}.glb'), {k: np.concatenate(v) for k, v in arr.items()}, np.concatenate(tris)); print(' ', look, label, base, 'points', sum(map(len, tris)), 'triangles')
    if other: shutil.copy(other, os.path.join(folder, f'T_{look}_Base.png'))
    elif path not in pictures:
        pictures[path] = look; mat = g.j['materials'][0]['pbrMetallicRoughness']
        if 'baseColorTexture' in mat: open(os.path.join(folder, f'T_{look}_Base.png'), 'wb').write(g.view(g.j['images'][g.j['textures'][mat['baseColorTexture']['index']]['source']]['bufferView'])[0])
    kinds[kind]['looks'].append(dict(name=look, picture=look if other else pictures[path], lods=len(lods)))
json.dump(dict(kinds=kinds), open(os.path.join(out, 'crowd.json'), 'w'), indent=1)
