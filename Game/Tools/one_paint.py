"""One paint for a whole model: turns GLB files with many materials into files with a single one, plus the pictures and numbers that paint needs.

  python one_paint.py <folder with .glb files> <output folder> [size of the pictures, 1024] [folder with lighter versions, <name>_L1.glb and so on]

Every material becomes a number. It travels in the second set of texture coordinates (u = number of the look, v = number of its picture),
so the look stays the same and one draw call is enough for each piece. build_one_paint.py makes the paint out of looks.json.
Needs numpy and Pillow, no Blender.
"""
import io, json, os, struct, sys
import numpy as np
from PIL import Image

KIND = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read(path):
    raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]
    return json.loads(raw[20:20 + n]), raw[28 + n:]


def numbers(j, data, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = KIND[a['componentType']]; w = WIDE[a['type']]
    if v.get('byteStride', 0) not in (0, w * t().nbytes): raise SystemExit('packed together, not supported')
    return np.frombuffer(data, t, a['count'] * w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)


def picture(j, data, tex, size, mode='RGB'):
    im = j['images'][j['textures'][tex['index']]['source']]; v = j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0)
    p = Image.open(io.BytesIO(data[o:o + v['byteLength']])).convert(mode)
    return p if p.size == (size, size) else p.resize((size, size), Image.LANCZOS)


def look(m, layer):
    """A material as plain numbers. A picture that's missing is white, so the number stands for it."""
    p = m.get('pbrMetallicRoughness', {}); e = m.get('extensions', {}); c = e.get('KHR_materials_clearcoat', {})
    glow = e.get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1)
    if m.get('alphaMode', 'OPAQUE') != 'OPAQUE' or 'emissiveTexture' in m or 'KHR_materials_transmission' in e: raise SystemExit(f'{m["name"]} is see-through or has a glowing picture. One paint cannot do that')
    return dict(name=m['name'], color=p.get('baseColorFactor', [1, 1, 1, 1])[:3], metal=p.get('metallicFactor', 1), rough=p.get('roughnessFactor', 1),
                coat=c.get('clearcoatFactor', 0), coat_rough=c.get('clearcoatRoughnessFactor', 0), glow=[round(x * glow, 6) for x in m.get('emissiveFactor', [0, 0, 0])], picture=layer)


def write(path, name, pos, nor, uv, which, tris):
    """One primitive, one material."""
    parts = [(pos.astype('<f4'), 'VEC3', 5126, 34962), (nor.astype('<f4'), 'VEC3', 5126, 34962), (uv.astype('<f4'), 'VEC2', 5126, 34962), (which.astype('<f4'), 'VEC2', 5126, 34962), (tris.astype('<u4').reshape(-1, 1), 'SCALAR', 5125, 34963)]
    data = b''; views, acc = [], []
    for a, kind, t, target in parts:
        views.append(dict(buffer=0, byteOffset=len(data), byteLength=a.nbytes, target=target)); acc.append(dict(bufferView=len(views) - 1, componentType=t, count=len(a), type=kind)); data += a.tobytes()
    acc[0].update(min=pos.min(0).tolist(), max=pos.max(0).tolist())
    j = dict(asset=dict(version='2.0', generator='one_paint.py'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], materials=[dict(name='OnePaint', doubleSided=True)],
             meshes=[dict(name=name, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2, TEXCOORD_1=3), indices=4, material=0)])], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(data))])
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(data)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(data), 0x004E4942) + data)


def main(src, out, size=1024, far=None):
    """The full models come first, because the lighter versions only bring the names of their materials along."""
    os.makedirs(out, exist_ok=True); looks, layers, before = {}, {}, 0
    files = [os.path.join(d, x) for d in map(os.path.normpath, filter(None, (src, far))) for x in sorted(os.listdir(d)) if x.endswith('.glb')]
    for path in files:
        f = os.path.basename(path)
        j, data = read(path); got = [[], [], [], [], []]; start = 0
        if len(j['meshes']) != 1: raise SystemExit(f'{f} has more than one mesh')
        for p in j['meshes'][0]['primitives']:
            m = j['materials'][p['material']]; a = p['attributes']; before += os.path.dirname(path) == os.path.normpath(src)
            if m['name'] not in looks:
                if os.path.dirname(path) != os.path.normpath(src): raise SystemExit(f'{f} has {m["name"]}, which the full models don\'t have. Make the lighter versions again with bake_far.py')
                b = m.get('pbrMetallicRoughness', {}); layer = 0
                if 'baseColorTexture' in b or 'normalTexture' in m or 'metallicRoughnessTexture' in b:
                    # Pictures that only differ in the material's name are kept once.
                    col = picture(j, data, b['baseColorTexture'], size) if 'baseColorTexture' in b else Image.new('RGB', (size, size), 'white')
                    nor = picture(j, data, m['normalTexture'], size) if 'normalTexture' in m else Image.new('RGB', (size, size), (128, 128, 255))
                    mr = picture(j, data, b['metallicRoughnessTexture'], size) if 'metallicRoughnessTexture' in b else Image.new('RGB', (size, size), 'white')
                    (nx, ny, _), (_, rough, metal) = nor.split(), mr.split(); rest = Image.merge('RGBA', (nx, ny, metal, rough))
                    layer = layers.setdefault((col.tobytes(), rest.tobytes()), len(layers) + 1)
                    col.save(os.path.join(out, f'color_{layer:02}.png')); rest.save(os.path.join(out, f'rest_{layer:02}.png'))
                looks[m['name']] = (len(looks), look(m, layer))
            n, l = looks[m['name']]; pos = numbers(j, data, a['POSITION']); uv = numbers(j, data, a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(pos), 2), np.float32)
            for g, v in zip(got, (pos, numbers(j, data, a['NORMAL']), uv, np.tile(np.float32([n, l['picture']]), (len(pos), 1)), numbers(j, data, p['indices']).astype(np.uint32) + start)): g.append(v)
            start += len(pos)
        write(os.path.join(out, f), f[:-4], *(np.concatenate(g) for g in got))
    # Layer 0 belongs to every look without a picture: white, flat, and its numbers count.
    Image.new('RGB', (size, size), 'white').save(os.path.join(out, 'color_00.png')); Image.new('RGBA', (size, size), (128, 128, 255, 255)).save(os.path.join(out, 'rest_00.png'))
    json.dump(dict(looks=[l for _, l in looks.values()], layers=len(layers) + 1, size=size), open(os.path.join(out, 'looks.json'), 'w'), indent=1)
    print('ONE PAINT', len(looks), 'looks,', len(layers) + 1, 'pictures,', before, 'draw calls before,', len([x for x in os.listdir(src) if x.endswith('.glb')]), 'after')


if __name__ == '__main__': main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1024, sys.argv[4] if len(sys.argv) > 4 else None)
