"""Adds the newer enemies to the crowd: the rubber surfer, the leader, the chain's movements and the gear of the tough ones. Runs after bake_crowd.py and bake_reactions.py, as often as you like.

  python bake_enemies.py <ArtCache> <folder with the GLB files of export_enemies.py>

They all have the crowd's bones. So the rubber surfer and the leader know every movement a surfer knows, including what the weapons do to them, and only run and go down their own way.
The chain's movements are more rows in the surfers' picture. The gear becomes meshes that are drawn on top of a surfer, like the beach ball.
"""
import io, json, os, sys
import numpy as np
from PIL import Image
import bake_props as b

cache, src = sys.argv[1:3]
crowd = os.path.join(cache, 'crowd'); new = os.path.join(crowd, 'crowd.json'); about = json.load(open(new)); kinds = about['kinds']; surfer = kinds['Surfer']; order = surfer['bones']
LOOPS = {'Rubber_Run', 'Rubber_Pump', 'Leader_March', 'Chain_Run', 'Chain_Sway', 'Chain_Kick', 'Chain_Weak', 'Chain_Sway_Tight', 'Chain_Weak_Tight'}
# File, names the game knows its movements by, and its looks: name, mesh, and what else is in its picture
OWN = dict(RubberSurfer=('rubber', dict(Rubber_Run='Run', Rubber_Deflate='Wipeout'), [('Rubber', 'surfer-rubber')]),
           SurferLeader=('leader', dict(Leader_March='Run', Leader_Beaten='Wipeout'), [('Leader', 'chest-leader'), ('LeaderBare', 'surfer-leader')]))
MARK = 'enemies'


def read_exr(path):
    """What bake_props.exr() writes."""
    raw = open(path, 'rb').read(); at = raw.index(b'dataWindow\0box2i\0') + 17 + 4; _, _, x, y = np.frombuffer(raw, '<i4', 4, at); w, h = int(x) + 1, int(y) + 1; size = w * 8; first = len(raw) - h * (size + 8)
    return np.frombuffer(raw, np.uint8, h * (size + 8), first).reshape(h, -1)[:, 8:].copy().view('<f2').reshape(h, 4, w)[:, [3, 2, 1, 0]].transpose(0, 2, 1).astype(np.float32)


def movements(g):
    """Every clip of a file as rows for the picture, with the bones in the crowd's order."""
    skin = g.j['skins'][0]; names = [g.nodes[i]['name'] for i in skin['joints']]; inv = g.get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    if sorted(names) != sorted(order): raise SystemExit(f'different skeleton: {sorted(set(names) ^ set(order))}')
    out = {}
    for a in g.j['animations']:
        c = b.Clip(g, a, None); c.span({ch['target']['node'] for ch in a['channels']}); m = np.stack([c.place(skin['joints'][names.index(n)]) @ inv[names.index(n)] for n in order], 1)
        r = np.zeros((c.n, len(order), 3, 4)); r[..., :3] = b.P3 @ m[..., :3, :3] @ b.P3; r[..., 3] = m[..., :3, 3] @ b.P3
        out[a['name'].split('|')[-1].strip()] = r.reshape(c.n, -1, 4).astype(np.float32)
    return out


def append(rows, clips, more, names={}):
    """Puts movements at the end of a picture."""
    count = sum(len(r) for r in rows)
    for name, r in sorted(more.items()):
        clips[names.get(name, name)] = dict(start=count, count=len(r), fps=b.FPS, loop=name in LOOPS, added=MARK); rows.append(r); count += len(r)


def picture(g, i): return Image.open(io.BytesIO(g.view(g.j['images'][g.j['textures'][g.j['materials'][i]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView'])[0])).convert('RGB')


def mesh(g, start, folder, look, atlas=()):
    """All its versions, from close up to far away. With an atlas, each material's part of the picture lies beside the others."""
    skin = g.j['skins'][0]; to = np.array([order.index(g.nodes[i]['name']) for i in skin['joints']]); found = sorted((n for n in g.nodes if 'mesh' in n and n['name'].startswith(start + '_LOD')), key=lambda n: n['name'])
    if len(found) != 4: raise SystemExit(f'{start}: {len(found)} versions instead of 4')
    for l, n in enumerate(found):
        s = dict(at={}, tris=[], n=0)
        for p in g.j['meshes'][n['mesh']]['primitives']:
            a = p['attributes']; j, w = to[g.get(a['JOINTS_0']).astype(int)], g.get(a['WEIGHTS_0']).astype(float); q = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, q, 1), np.take_along_axis(w, q, 1); w /= w.sum(1, keepdims=True)
            uv = g.get(a['TEXCOORD_0']).astype(float)
            if uv.min() < -.001 or uv.max() > 1.001: raise SystemExit(f"{n['name']}: its picture repeats")
            if len(atlas) > 1: uv = np.stack([(uv[:, 0] + atlas.index(p['material'])) / len(atlas), uv[:, 1]], 1)
            for key, v in dict(POSITION=g.get(a['POSITION']), NORMAL=g.get(a['NORMAL']), TEXCOORD_0=uv, TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1)).items(): s['at'].setdefault(key, []).append(np.asarray(v, np.float32))
            s['tris'].append(g.get(p['indices']).reshape(-1, 3).astype(int) + s['n']); s['n'] += len(j)
        b.save(os.path.join(folder, f'{look}_{l}.glb'), dict(Crowd=s))


# The surfers' own rows and what the weapons do to them. Whatever this script added before is written again.
sheet = os.path.join(crowd, 'Surfer', 'bones_Surfer.exr'); clips = {k: c for k, c in surfer['clips'].items() if c.get('added') != MARK}; base = read_exr(sheet)[:max(c['start'] + c['count'] for c in clips.values())]
for kind, (file, names, looks) in OWN.items():
    g = b.Glb(os.path.join(src, file + '.glb')); folder = os.path.join(crowd, kind); os.makedirs(folder, exist_ok=True)
    mine = {k: dict(c) for k, c in clips.items() if k != 'Run' and not k.startswith('Wipeout')}; rows = [base]; append(rows, mine, movements(g), names); rows = np.concatenate(rows)
    b.exr(os.path.join(folder, f'bones_{kind}.exr'), rows); about_looks = []
    for look, start in looks:
        n = next(x for x in g.nodes if x.get('name', '').startswith(start + '_LOD0')); mats = []
        for p in g.j['meshes'][n['mesh']]['primitives']:
            if p['material'] not in mats: mats.append(p['material'])
        # Materials that share a picture share its place too.
        pictures = []; places = []
        for m in mats:
            im = picture(g, m); same = next((k for k, x in enumerate(pictures) if x.tobytes() == im.tobytes()), None)
            if same is None: same = len(pictures); pictures.append(im)
            places.append(same)
        size = max(im.size for im in pictures); whole = Image.new('RGB', (size[0] * len(pictures), size[1]))
        for k, im in enumerate(pictures): whole.paste(im if im.size == size else im.resize(size), (k * size[0], 0))
        whole.save(os.path.join(folder, f'T_{look}_Base.png'))
        for x in {id(p): p for v in g.nodes if v.get('name', '').startswith(start + '_LOD') and 'mesh' in v for p in g.j['meshes'][v['mesh']]['primitives']}.values(): x['material'] = places[mats.index(x['material'])]
        mesh(g, start, folder, look, tuple(range(len(pictures)))); about_looks.append(dict(name=look, picture=look, lods=4))
    kinds[kind] = dict(looks=about_looks, clips=mine, bones=order); print(kind, len(rows), 'frames,', [l['name'] for l in about_looks], ', '.join(sorted(k for k, c in mine.items() if c.get('added') == MARK)))

rows = [base]; append(rows, clips, movements(b.Glb(os.path.join(src, 'chain.glb')))); rows = np.concatenate(rows); b.exr(sheet, rows); surfer['clips'] = clips
print('Surfer', len(rows), 'frames,', ', '.join(k for k, c in clips.items() if c.get('added') == MARK))

# The desert has gear of its own, for when that map is in the game.
g = b.Glb(os.path.join(src, 'tough-coast.glb')); folder = os.path.join(crowd, 'Gear'); os.makedirs(folder, exist_ok=True); picture(g, 0).save(os.path.join(folder, 'T_Gear_Base.png')); mesh(g, 'tough1', folder, 'Gear1')
for look in surfer['looks']: mesh(g, 'tough2-' + look['name'].lower(), folder, 'Gear2_' + look['name'])
print('Gear', len(os.listdir(folder)) - 1, 'meshes')
json.dump(about, open(new, 'w'), indent=1)
