"""Everything that moves, for the page: the crowd, the bosses and the weapons with the game's own movements. python models.py <repo> <baked crowd> <baked weapons> <out folder>

The two baked folders come from the game's own importer: bake_crowd.py, bake_reactions.py and bake_enemies.py write the first, bake_props.py the second. See docs/harness.md.
Models get lighter here, and every second frame goes: the page fills in between. A movement that several share is in the file once.
The harness counts frames by its own lists in harness/art, so each clip says where it starts there and where it is here.
"""
import io, json, os, re, struct, sys
import numpy as np
import meshoptimizer
from PIL import Image
repo, crowd, _, out = map(os.path.abspath, sys.argv[1:5]); props = sys.argv[3].split(os.pathsep); art = os.path.join(repo, 'harness', 'art')
TYPES = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; WIDTH = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
# Only on maps that this mode doesn't have.
LEAVE = re.compile(r'^(Find_|Hat_|BossKart)')
KINDS = dict(Surfer=0, CarHunter=0, SmallSurfer=0, SurfVan=1, BoardGiant=1, SharkRider=1, SurferKing=1, RubberSurfer=0, SurferLeader=0, WorriedMum=0, MelonDad=0, Beachcomber=0, BalloonSeller=0, TireRoller=0, Lullaby=0, Builder=0, Twins=0, Hitchhiker=0,
             Sneak=0, TowerBreaker=0, KiteSurfer=0, CrowdCarrier=0, KiteCaptain=1, LordThermidor=1, BigBrenda=1, ExcessBaggage=1, CuckooKlaus=1, PlanetGouda=1, RiggedRita=1, RedLightFred=1, Lefty=1)
T = np.array([[0, 1, 0], [0, 0, 1], [-1, 0, 0]], float)  # Unreal's axes to the page's
G = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)  # glTF's to the page's


def exr(path):
    raw = open(path, 'rb').read(); at = raw.index(b'dataWindow\0box2i\0') + 21; _, _, x, y = np.frombuffer(raw, '<i4', 4, at); w, h = int(x) + 1, int(y) + 1; size = w * 8; first = len(raw) - h * (size + 8)
    return np.frombuffer(raw, np.uint8, h * (size + 8), first).reshape(h, -1)[:, 8:].copy().view('<f2').reshape(h, 4, w)[:, [3, 2, 1, 0]].transpose(0, 2, 1).astype(np.float32).reshape(h, w // 3, 3, 4)


def glb(path):
    """Points, normals, uv, bones, weights and triangles per material."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); data = b[28 + n:]; parts = []
    def get(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = WIDTH[a['type']]; d = np.dtype('<' + TYPES[a['componentType']]); return np.frombuffer(data, d, a['count'] * w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for p in j['meshes'][0]['primitives']:
        a = p['attributes']; q, r, s = (get(a[f'TEXCOORD_{i}']) for i in (1, 2, 3))
        parts.append((j['materials'][p['material']]['name'], get(a['POSITION']) @ G.T, get(a['NORMAL']) @ G.T, get(a['TEXCOORD_0']), np.column_stack([q, s[:, :1]]).round().astype(int), np.column_stack([r, s[:, 1:]]), get(p['indices']).reshape(-1, 3).astype(np.uint32)))
    return parts


def lighter(parts, most):
    total = sum(len(p[6]) for p in parts)
    if total <= most: return parts
    done = []
    for name, P, N, U, J, W, I in parts:
        want = max(12, int(len(I) * most / total)) * 3; V = np.ascontiguousarray(P, np.float32); I = np.ascontiguousarray(I.reshape(-1), np.uint32); to = np.zeros(len(I), np.uint32)
        if want < len(I):
            k = meshoptimizer.simplify(to, I, V, target_index_count=want, target_error=.08); new = to[:k]
            if k > want * 1.6: k = meshoptimizer.simplify_sloppy(to, I, V, target_index_count=want, target_error=.2); new = to[:k] if k else new
            I = new.copy()
        if not len(I): continue
        used, I = np.unique(I, return_inverse=True); done.append((name, P[used], N[used], U[used], J[used], W[used], I.reshape(-1, 3)))
    return done


blob, at = [], 0
def put(a):
    global at
    b = a.tobytes(); b += b'\0' * (-len(b) % 4); here = at; blob.append(b); at += len(b); return here


moves, texel, known = [], 0, {}
def movement(rows):
    """Bones per frame, one after the other. Returns where it starts, counted in pixels, and how many frames it has."""
    global texel
    keep = sorted({*range(0, len(rows), 2), len(rows) - 1}) if len(rows) > 2 else [0]; m = rows[keep]; o = np.empty_like(m); o[..., :3] = T @ m[..., :3] @ T.T; o[..., 3] = m[..., 3] @ T.T; b = o.astype('<f2'); key = (b.shape, b.tobytes())
    if key not in known: known[key] = texel; moves.append(b.reshape(-1, 4)); texel += b.shape[0] * b.shape[1] * 3
    return known[key], len(keep)


pictures, sheet = {}, []
def picture(path, size):
    if path not in pictures:
        im = Image.open(path); im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') and im.convert('RGBA').getextrema()[3][0] < 250 else 'RGB'); k = min(1, size / max(im.size)); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS); f = io.BytesIO(); im.save(f, 'WEBP', quality=84, method=6)
        pictures[path] = len(sheet); b = f.getvalue(); sheet.append([put(np.frombuffer(b, 'u1')), len(b)])
    return pictures[path]


def mesh(parts, material):
    """One version of a model: where its numbers start, how many points and corners, how large, and which corners have which material."""
    P, N, U, J, W = (np.concatenate([p[i] for p in parts]) for i in range(1, 6)); size = float(np.abs(P).max()) or 1; far = float(max(np.abs(U).max(), 1)); I, groups, n, k = [], [], 0, 0
    for p in parts: I.append(p[6] + n); groups.append([material(p[0]), k * 3, len(p[6]) * 3]); n += len(p[1]); k += len(p[6])
    w = np.round(W / np.maximum(W.sum(1, keepdims=True), 1e-6) * 255).astype('u1'); I = np.concatenate(I).astype('<u2' if n < 65536 else '<u4')
    a = put(np.round(P / size * 32767).astype('<i2')); put(np.round(U / far * 32767).astype('<i2')); put(np.round(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6) * 127).astype('i1')); put(J.astype('u1')); put(w); put(I); return [a, n, k * 3, round(size, 5), round(far, 4), groups]


paints = []; paint_of = {}
def paint(key, **k):
    if key not in paint_of: paint_of[key] = len(paints); paints.append(k)
    return paint_of[key]


models = {}
about = json.load(open(os.path.join(crowd, 'crowd.json')))['kinds']; theirs = json.load(open(os.path.join(art, 'crowd.json')))['kinds']
def crowd_model(name, folder, picture_file, clips, bones, big, more={}):
    lods = [glb(os.path.join(folder, f'{name}_{l}.glb')) for l in range(4) if os.path.exists(os.path.join(folder, f'{name}_{l}.glb'))]
    pick = lambda want: next((l for l in lods if sum(len(p[6]) for p in l) <= want * 1.5), lods[-1])
    def material(m):
        f = more.get(m, picture_file); return paint(f, pic=picture(os.path.join(folder, f'T_{f}_Base.png'), 1024), lit=1)
    if name.startswith('Gear') or big < 0: levels = [(pick(900), 900), (pick(300), 260)]
    elif big: levels = [(lods[0], 13000), (lods[0], 2600)]
    else: levels = [(pick(4000), 2600), (pick(1200), 900), (lods[-1], 340)]
    models[name + '_0'] = dict(lods=[mesh(lighter(l, n), material) for l, n in levels], bones=bones, clips=clips)
for kind, big in KINDS.items():
    if kind not in about: print('no', kind); continue
    k = about[kind]; folder = os.path.join(crowd, kind); rows = exr(os.path.join(folder, f'bones_{kind}.exr')); mine, old = k['clips'], theirs[kind]['clips']; clips = []; bones = len(k['bones'])
    if rows.shape[1] != bones: raise SystemExit(f'{kind}: {rows.shape} for {bones} bones')
    right = 'Right' in old and 'Right' in mine
    for name, o in old.items():
        m = mine.get(name) or mine.get('Run') or next(iter(mine.values()))
        if name == 'Right': continue
        for add in (0, 1) if right else (0,): a = m['start'] + add * (mine['Right']['start'] if right else 0); clips.append([o['start'] + add * (old['Right']['start'] if right else 0), o['count'], *movement(rows[a:a + m['count']])])
    for l in k['looks']:
        if re.search('Desert$|Dam$', l['name']): continue
        crowd_model(l['name'], folder, l['picture'], clips, bones, big, l.get('more', {}))
    for l in k.get('worn', []):  # what they carry and lose
        if re.search('_(Desert|Dam|Ship|Snow|Corn|Airport)$', l['name']) or not os.path.exists(os.path.join(folder, l['name'] + '_0.glb')): continue
        crowd_model(l['name'], folder, l['picture'], clips, bones, -1, l.get('more', {}))
    if kind == 'Surfer':
        gear = os.path.join(crowd, 'Gear')
        for f in sorted(os.listdir(gear)):
            if f.endswith('_0.glb'): crowd_model(f[:-6], gear, 'Gear', clips, bones, 0)
        for f, look in (('Sandwich', 'surfer-lunch'), ('SandwichBite', 'surfer-lunch'), ('HardHat', 'surfer-hat')):
            if os.path.exists(os.path.join(crowd, 'Hats', f + '_0.glb')): crowd_model(f, os.path.join(crowd, 'Hats'), look, clips, bones, -1)
print(len(models), 'in the crowd,', round(at / 1e6, 1), 'MB,', texel, 'pixels of movement')

lists = {}
for f in sorted(os.listdir(art)):
    if f.endswith('.json') and f != 'crowd.json':
        for n, p in (json.load(open(os.path.join(art, f))).get('pieces') or {}).items() if isinstance(json.load(open(os.path.join(art, f))), dict) else (): lists.setdefault(n, p)
for props in props:
    mine = json.load(open(os.path.join(props, 'props.json')))['pieces']; looks = json.load(open(os.path.join(props, 'materials.json'))); rows = exr(os.path.join(props, 'props.exr'))
    def prop_material(m):
        v = looks[m]; b = v.get('base') or v.get('glow_map'); key = dict(color=[round(c, 3) for c in v['color']])
        if b: key['pic'] = picture(os.path.join(props, 'pictures', b + '.png'), 768 if re.search('Paint|color', b) else 384)
        if v['see']: key['see'] = 1
        if v['glow'] >= .5 or not v.get('base') and v.get('glow_map'): key['glow'] = min(1, round(v['glow'], 2)); key['color'] = [1, 1, 1, v['color'][3]] if b else key['color']
        return paint(m, **key)
    for name, p in mine.items():
        if LEAVE.search(name) or name not in lists: continue
        parts = lighter(glb(os.path.join(props, 'pieces', name + '.glb')), 1100); used = np.unique(np.concatenate([p[4][p[5] > 0] for p in parts])); parts = [(*p[:4], np.where(p[5] > 0, np.searchsorted(used, p[4]).clip(0, len(used) - 1), 0), *p[5:]) for p in parts]; clips = []
        for c, (start, count, *_) in lists[name]['clips'].items():
            a, n = (p['clips'].get(c) or next(iter(p['clips'].values())))[:2]; clips.append([start, count, *movement(rows[a:a + n][:, used])])
        models[name] = dict(lods=[mesh(parts, prop_material)], bones=len(used), clips=clips)
m = np.concatenate(moves); head = dict(models=models, paints=paints, pictures=sheet, moves=[put(m), texel])
open(os.path.join(out, 'models.bin'), 'wb').write(b''.join(blob)); json.dump(head, open(os.path.join(out, 'models.json'), 'w'), separators=(',', ':'))
print(len(models), 'models,', len(sheet), 'pictures', round(sum(s[1] for s in sheet) / 1e6, 1), 'MB, movement', round(m.nbytes / 1e6, 1), 'MB, all', round(at / 1e6, 1), 'MB')
