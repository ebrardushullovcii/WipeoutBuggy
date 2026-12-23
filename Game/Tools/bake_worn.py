"""What the surfers wear because of the car's effects: wet socks, up to three notes and cactus spines. And the shirts of Tank Topps's team. Runs after bake_reactions.py, as often as you like.

  python bake_worn.py <ArtCache> <art folder> <folder with effect-charms.glb>

They become meshes on the surfers' own bones, like the beach ball in bake_reactions.py, so they play every clip without a movement of their own.
"""
import json, os, sys
import numpy as np
import bake_props as b

# From "On the surfers" in art/effect-charms/README.md: the piece, its bone, its place in metres and turn in degrees (x, y) in the pose the surfer was built in, and its size. Blender's axes.
HANGS = dict(Note1=('Note_KickMe', 'chest', (0, .112, 1.17), (-4, 7), 1), Note2=('Note_KickMe', 'pelvis', (.05, .165, .86), (4, -12), .8), Note3=('Note_KickMe', 'board', (.60, -.222, 1.42), (0, 9), 1),
             Spines=('Spines', 'pelvis', (.04, .12, .70), (8, 0), 1.5))
SURFER = 'surfers/crowd/surfer-crowd.glb'
# Tank Topps's team, from art/shirt-tower: the crowd's name for each kind and the one in team-shirts.blend. Every shirt lies on the kind's own bones.
TEAM = dict(Surfer='surfer', SmallSurfer='small', TowerBreaker='breaker', CarHunter='hunter', KiteSurfer='kite', CrowdCarrier='carrier')
AXES = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)  # Blender to glTF


def turned(x, y):
    x, y = np.radians((x, y)); a, c = np.eye(3), np.eye(3)
    a[1:, 1:] = [[np.cos(x), -np.sin(x)], [np.sin(x), np.cos(x)]]; c[::2, ::2] = [[np.cos(y), np.sin(y)], [-np.sin(y), np.cos(y)]]
    return c @ a


def skeleton(g, skin):
    return {g.nodes[i]['name']: m for i, m in zip(skin['joints'], g.get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1))}


def put(prims, g, p, v, n, j, w):
    s = prims.setdefault('Crowd', dict(at={}, tris=[], n=0))
    for key, a in dict(POSITION=v, NORMAL=n / np.linalg.norm(n, axis=1, keepdims=True), TEXCOORD_0=g.get(p['attributes']['TEXCOORD_0']), TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1)).items(): s['at'].setdefault(key, []).append(np.asarray(a, np.float32))
    s['tris'].append(g.get(p['indices']).reshape(-1, 3).astype(int) + s['n']); s['n'] += len(v)


def shirts(cache, art, src):
    """Team_Shirt_<kind>_0 to _2 for the three distances, Captain_Set_<kind>_0, and Shirt_Shrunk_<kind>_0, which sits on one bone. All of them on the bones of bake_crowd.py, in its order."""
    file, about = os.path.join(src, 'team-shirts.glb'), os.path.join(cache, 'crowd', 'crowd.json')
    if not os.path.exists(file) or not os.path.exists(about): print('missing team-shirts'); return
    g = b.Glb(file); kinds = json.load(open(about))['kinds']; where = json.load(open(os.path.join(art, 'shirt-tower', 'team-shirts.json'), encoding='utf8'))['shrunk']; out = os.path.join(cache, 'weapons', 'shirts'); os.makedirs(out, exist_ok=True); made = {}
    for kind, short in TEAM.items():
        order = kinds.get(kind, {}).get('bones')
        if not order: continue
        for new, old in {**{f'Team_Shirt_{kind}_{i}': f'Team_Shirt_{short}_LOD{i}' for i in range(3)}, f'Captain_Set_{kind}_0': f'Captain_Set_{short}'}.items():
            if old not in g.by: continue  # the kite surfer is never captain
            x = g.nodes[g.by[old]]; names = list(skeleton(g, g.j['skins'][x['skin']])); made[new] = {}
            for p in g.j['meshes'][x['mesh']]['primitives']:
                at = p['attributes']; j, w = g.get(at['JOINTS_0']).astype(int), g.get(at['WEIGHTS_0']).astype(float); q = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, q, 1), np.take_along_axis(w, q, 1); w /= w.sum(1, keepdims=True); j = np.where(w > 1e-4, j, j[:, :1])
                lost = {names[i] for i in np.unique(j)} - set(order)
                if lost: raise SystemExit(f'{old}: {kind} has no {sorted(lost)}')
                put(made[new], g, p, g.get(at['POSITION']), g.get(at['NORMAL']), np.array([order.index(n) if n in order else 0 for n in names])[j], w)
        s = where[short]; new = f'Shirt_Shrunk_{kind}_0'; made[new] = {}
        for p in g.j['meshes'][g.nodes[g.by['Shirt_Shrunk']]['mesh']]['primitives']:
            v = g.get(p['attributes']['POSITION']) * s['width'] + AXES @ np.array(s['at'], float); put(made[new], g, p, v, g.get(p['attributes']['NORMAL']), np.full((len(v), 3), order.index(s['bone'])), np.tile([1., 0, 0], (len(v), 1)))
    for name, prims in made.items(): b.save(os.path.join(out, name + '.glb'), prims)
    m = g.j['materials'][g.j['meshes'][g.nodes[g.by['Shirt_Shrunk']]['mesh']]['primitives'][0]['material']]['pbrMetallicRoughness']
    open(os.path.join(out, 'T_Shirts_Base.png'), 'wb').write(g.view(g.j['images'][g.j['textures'][m['baseColorTexture']['index']]['source']]['bufferView'])[0])
    print('The team wears', len(made), 'pieces:', ', '.join(f"{n} ({sum(len(t) for t in p['Crowd']['tris'])} triangles)" for n, p in made.items()))


def small_surprises(cache, src):
    """The sandwich, whole and with a bite out of it, and the inspector's hard hat: <name>_0 to _2 for the three distances, on the surfer's bones."""
    about = os.path.join(cache, 'crowd', 'crowd.json'); out = os.path.join(cache, 'weapons', 'lunch-and-hats')
    order = json.load(open(about))['kinds']['Surfer'].get('bones') if os.path.exists(about) else None
    for file, names in (('surfer-lunch', ('Sandwich', 'SandwichBite')), ('surfer-hat', ('HardHat',))):
        path = os.path.join(src, file + '.glb')
        if not order or not os.path.exists(path): print('missing', file); continue
        os.makedirs(out, exist_ok=True); g = b.Glb(path)
        for name in names:
            for i in range(3):
                x = g.nodes[g.by[f'{name}_LOD{i}']]; bones = list(skeleton(g, g.j['skins'][x['skin']])); prims = {}
                for p in g.j['meshes'][x['mesh']]['primitives']:
                    at = p['attributes']; j, w = g.get(at['JOINTS_0']).astype(int), g.get(at['WEIGHTS_0']).astype(float); q = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, q, 1), np.take_along_axis(w, q, 1); w /= w.sum(1, keepdims=True); j = np.where(w > 1e-4, j, j[:, :1])
                    put(prims, g, p, g.get(at['POSITION']), g.get(at['NORMAL']), np.array([order.index(n) for n in bones])[j], w)
                b.save(os.path.join(out, f'{name}_{i}.glb'), prims)
        m = g.j['materials'][g.j['meshes'][x['mesh']]['primitives'][0]['material']]['pbrMetallicRoughness']
        open(os.path.join(out, f'T_{file}_Base.png'), 'wb').write(g.view(g.j['images'][g.j['textures'][m['baseColorTexture']['index']]['source']]['bufferView'])[0])
        print('The surfers also have', ', '.join(names))


if __name__ == '__main__':
    cache, art, src = sys.argv[1:4]
    shirts(cache, art, src)
    small_surprises(cache, src)
    file = os.path.join(src, 'effect-charms.glb')
    if not os.path.exists(file): print('missing effect-charms'); raise SystemExit
    base = b.Glb(os.path.join(art, SURFER)); own = skeleton(base, base.j['skins'][0]); about = os.path.join(cache, 'crowd', 'crowd.json')
    order = (json.load(open(about))['kinds']['Surfer'].get('bones') if os.path.exists(about) else None) or list(own)  # the order bake_crowd.py used
    g = b.Glb(file); out = os.path.join(cache, 'weapons', 'worn'); os.makedirs(out, exist_ok=True); made = dict(Socks={})
    for name in ('Sock_L', 'Sock_R'):
        x = g.nodes[g.by[name]]; skin = g.j['skins'][x['skin']]; bind = skeleton(g, skin); names = list(bind)
        # The same place on each bone, even if the two skeletons should rest a little differently.
        fit = np.stack([np.linalg.inv(own[n]) @ bind[n] if n in own else np.eye(4) for n in names])
        for p in g.j['meshes'][x['mesh']]['primitives']:
            at = p['attributes']; j, w = g.get(at['JOINTS_0']).astype(int), g.get(at['WEIGHTS_0']).astype(float); q = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, q, 1), np.take_along_axis(w, q, 1); w /= w.sum(1, keepdims=True); j = np.where(w > 1e-4, j, j[:, :1])
            lost = {names[i] for i in np.unique(j)} - set(order)
            if lost: raise SystemExit(f'{name}: the surfer has no {sorted(lost)}')
            m = (fit[j] * w[..., None, None]).sum(1); v = np.einsum('vij,vj->vi', m[:, :3, :3], g.get(at['POSITION'])) + m[:, :3, 3]; n = np.einsum('vij,vj->vi', m[:, :3, :3], g.get(at['NORMAL']))
            put(made['Socks'], g, p, v, n, np.array([order.index(k) if k in order else 0 for k in names])[j], w)
    for name, (piece, bone, place, turn, size) in HANGS.items():
        if bone not in order: raise SystemExit(f'{name}: the surfer has no {bone}')
        made[name] = {}; r = AXES @ turned(*turn) @ AXES.T; t = AXES @ np.array(place, float)
        for p in g.j['meshes'][g.nodes[g.by[piece]]['mesh']]['primitives']:
            v = g.get(p['attributes']['POSITION']) @ r.T * size + t; k = len(v)
            put(made[name], g, p, v, g.get(p['attributes']['NORMAL']) @ r.T, np.full((k, 3), order.index(bone)), np.tile([1., 0, 0], (k, 1)))
    for name, prims in made.items(): b.save(os.path.join(out, f'Worn_{name}.glb'), prims)
    m = g.j['materials'][g.j['meshes'][g.nodes[g.by['Spines']]['mesh']]['primitives'][0]['material']]['pbrMetallicRoughness']
    open(os.path.join(out, 'T_Worn_Base.png'), 'wb').write(g.view(g.j['images'][g.j['textures'][m['baseColorTexture']['index']]['source']]['bufferView'])[0])
    print('The surfers wear', ', '.join(f"{n} ({sum(len(t) for t in p['Crowd']['tris'])} triangles)" for n, p in made.items()))
