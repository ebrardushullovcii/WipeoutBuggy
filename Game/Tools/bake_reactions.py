"""Adds what the car's weapons do to the enemies to the crowd's movements: spinning, dancing, hopping over hot ground. Runs after bake_crowd.py, as often as you like.

  python bake_reactions.py <ArtCache> <art folder> <folder with surfer-actions.glb and surfer-super.glb>

The clips are made for the same skeleton, so only rows are added to the picture of bone movements. The beach ball that surfers get stuffed into becomes a mesh of its own on those bones.
"""
import json, os, struct, sys
import numpy as np
import bake_props as b

cache, art, src = sys.argv[1:4]
crowd = os.path.join(cache, 'crowd'); new = os.path.join(crowd, 'crowd.json')
BASE = dict(Surfer='surfers/crowd/surfer-crowd.glb', TowerBreaker='surfers/animated/tower-breaker.glb')
MORE = dict(Surfer=['surfer-actions', 'surfer-super', 'surfer-cling', 'surfer-spare', 'surfer-gulped', 'surfer-boing', 'surfer-wrap', 'surfer-conga', 'surfer-juggled', 'surfer-huddled', 'surfer-wrapped', 'surfer-hop'], TowerBreaker=['breaker-actions', 'breaker-cling', 'breaker-conga'])
KEEPS_BOARD = {'Surfer_StadiumWave', 'Surfer_Hop'}
RENAME = {('surfer-wrap.glb', 'Surfer_Boing'): 'Surfer_Boing_Wrap'}  # two evolutions have a clip with the same name
ONCE = {'Surfer_Flushed', 'Surfer_Plop', 'Spare_Catch', 'Spare_Boo', 'Surfer_Boing_Wrap'}  # everything else goes round
# It's Catching, Hall of Mirrors and Finders Keepers
MORE['Surfer'] += ['surfer-achoo', 'surfer-mirror', 'surfer-robbed']
ONCE |= {'Surfer_Achoo', 'Surfer_Dazzled', 'Surfer_Robbed'}
# Slip and slide, Flamingo blender and Crab bombers
MORE['Surfer'] += ['surfer-bob', 'surfer-ballet', 'surfer-crab']
# Go With the Flow and Good Coach, Bad Coach
MORE['Surfer'] += ['surfer-flow', 'surfer-coach']
ONCE |= {'Surfer_DriftDown', 'Surfer_Bonk'}
# Tied into a hay bale by the lawnmower
MORE['Surfer'] += ['surfer-baled']
# Lunch break, and headfirst into a lake that isn't there
MORE['Surfer'] += ['surfer-lunch', 'surfer-dive']
ONCE |= {'Lunch_Sit', 'Lunch_GetUp', 'Mirage_Dive', 'Mirage_Out'}
# Big Phony: surfers tugging at Nana's Handbag (loops, without board)
MORE['Surfer'].append('surfer-tug')
# The other twelve merged towers. Eight of these moves are what the big enemies and bosses do there too, further down, so they share their names and the game treats everybody alike.
MORE['Surfer'] += ['surfer-guilty', 'surfer-shaken', 'surfer-scrubbed', 'surfer-lick', 'surfer-slush', 'surfer-hugged', 'surfer-charged', 'surfer-light', 'surfer-dunk', 'surfer-flume', 'surfer-wacky', 'surfer-jackpot']
RENAME.update({(f'surfer-{f}.glb', 'Surfer_' + c): c for f, all_ in dict(guilty=('Caught', 'Guilty'), shaken=('Shaken', 'Trapped'), scrubbed=('Scrubbed',), lick=('Lick', 'LickStuck', 'LickFree')).items() for c in all_})
ONCE |= {'Surfer_SlushCaught', 'Surfer_Charged', 'Surfer_LightZap', 'Surfer_Dunked', 'Surfer_Look', 'Surfer_Jackpot'}
KEEPS_BOARD |= {'Surfer_' + c for c in ('SlushCaught', 'SlushStuck', 'Hugged', 'Charged', 'Cling', 'LightWalk', 'LightFly', 'LightZap', 'BallThrow', 'Dunked', 'Look', 'Copycat', 'Jackpot')}
# These turn around the middle of the body, but the game puts everybody down by the feet. So they go up by so many metres, and by the lamp he flies a bit higher still. For Shaken the game does it by itself, in ACrowd::Draw()
LIFT = {('surfer-flume.glb', 'Surfer_FlumeRide'): .85, ('surfer-flume.glb', 'Surfer_FlumeOut'): .85, ('surfer-light.glb', 'Surfer_LightFly'): 1.35}
# In the art the wave carries him 1.3 m back within 20 frames. In the game FDunkTankAct does that, because he has to stay there when he gets up
BACK = {('surfer-dunk.glb', 'Surfer_Dunked'): (1.3, 20)}
# The other enemies drive karts of their own. All five drivers stand side by side in one file, each on his own skeleton. Where they have a board, it's part of the kart.
DRIVERS = dict(TowerBreaker='tower-breaker', CarHunter='car-hunter', KiteSurfer='kite-surfer', SmallSurfer='small-surfer', CrowdCarrier='crowd-carrier')
for kind in DRIVERS: MORE.setdefault(kind, []).append('enemy-karts')
KEEPS_BOARD |= {'Kart', 'KartWheelie', 'KartPitStop'}
# Putting on Tank Topps's shirt and being proud of it: five skeletons in one file again. The kite surfer only gets the shirt.
SHIRTS = dict(Surfer='rig_surfer', SmallSurfer='rig_small', TowerBreaker='rig_breaker', CarHunter='rig_hunter', CrowdCarrier='rig_carrier')
for kind in SHIRTS: MORE.setdefault(kind, []).append('team-shirts')
KEEPS_BOARD |= {'ShirtOn', 'ShirtProud'}; ONCE |= {'ShirtOn', 'ShirtProud'}
RIGS = {'enemy-karts.glb': DRIVERS, 'team-shirts.glb': SHIRTS}  # which skeleton belongs to whom
# What four merged towers do to the big enemies and the bosses. art/big-enemy-moves/source/export.py writes one file per skeleton, with nothing but clips the game wants.
AT_TOWERS = dict(DRIVERS, SurfVan='surf-van', BoardGiant='board-giant', KiteCaptain='kite-captain', SharkRider='shark-rider', SurferKing='surfer-king')
for kind, who in AT_TOWERS.items(): MORE.setdefault(kind, []).extend(f'{tower}-{who}' for tower in ('guilty', 'snow-globe', 'car-wash', 'free-samples'))
ONCE |= {'Caught', 'LickFree', 'Refuse'}
KEEPS_BOARD |= {'Caught', 'Guilty', 'Shaken', 'Trapped', 'Scrubbed', 'Lick', 'LickStuck', 'LickFree', 'Souvenir', 'Wash', 'Refuse'}
# Whistler's lifeguards: Muscle Beach carries off crowd carriers, and The Big Hunk wrestles bosses. The lifeguard's side of the first one is in bake_props.py.
MORE['CrowdCarrier'].append('carry-off-crowd-carrier')
for kind, who in AT_TOWERS.items():
    if kind not in DRIVERS: MORE[kind].append(f'wrestling-{who}')
# The bosses of the five new maps came with all four of these moves in their own files. So only the places are missing: bone, where it sits at rest (x, y, z in metres) and its size. The globe's origin is its foot, and the foam's lies between a beard and a heap on the head, about half a metre below the heap at size 1. wrestle: how far he stands from The Big Hunk.
FRESH = dict(LordThermidor=dict(foam=('chest', 0, -1.3, 6.5, 4.5), globe=('claw_L', 4.54, -.96, 8.58, 1.45), wrestle=7.5),
             BigBrenda=dict(foam=('head', 0, -4.1, 10.5, 3), globe=('root', 0, -1.7, 0, .8), wrestle=7),
             ExcessBaggage=dict(foam=('big_lid', 0, .88, 10.1, 5), globe=('big_arm3_L', 5.95, -1.7, 1.5, 1), wrestle=6.5, mid_foam=('mid_lid', .096, .174, 6.8, 3), mid_globe=('mid_body', 0, .45, 6.5, .5)),
             CuckooKlaus=dict(foam=('roof', 0, -.5, 11.4, 5.5), globe=('cuckoo', 0, -1.77, 11.6, .35), wrestle=6),
             PlanetGouda=dict(foam=('crown', 0, -.6, 10.4, 7), globe=('jaw', 0, -6, 5.75, .55), wrestle=8.5))
ONCE |= {'Grabbed', 'Tossed', 'Wrestled'}; KEEPS_BOARD |= {'Grabbed', 'Carried', 'Tossed', 'Flying', 'Wrestled'}


def read_exr(path):
    raw = open(path, 'rb').read(); i = raw.index(b'dataWindow\0box2i\0') + 17 + 4
    _, _, x, y = struct.unpack('<4i', raw[i:i + 16]); w, h = x + 1, y + 1; size = w * 8; at = len(raw) - h * (size + 8)
    return np.stack([np.frombuffer(raw, '<f2', w * 4, at + r * (size + 8) + 8).reshape(4, w)[[3, 2, 1, 0]].T for r in range(h)]).astype(np.float32)


def worn_on_bones(h, suit, order, names, folder, picture, file):
    """A mesh that surfers wear over everything, like the beach ball: it follows their bones, so the game draws it with the surfer's own place, clip and frame."""
    to = np.array([order.index(n) for n in names]); os.makedirs(folder, exist_ok=True); prims = {}
    for p in h.j['meshes'][h.nodes[h.by[suit]]['mesh']]['primitives']:
        at = p['attributes']; j, w = to[h.get(at['JOINTS_0']).astype(int)], h.get(at['WEIGHTS_0']).astype(float); q = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, q, 1), np.take_along_axis(w, q, 1); w /= w.sum(1, keepdims=True)
        s = prims.setdefault('Crowd', dict(at={}, tris=[], n=0))
        for key, v in dict(POSITION=h.get(at['POSITION']), NORMAL=h.get(at['NORMAL']), TEXCOORD_0=h.get(at['TEXCOORD_0']), TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1)).items(): s['at'].setdefault(key, []).append(np.asarray(v, np.float32))
        s['tris'].append(h.get(p['indices']).reshape(-1, 3).astype(int) + s['n']); s['n'] += len(j)
        m = h.j['materials'][p['material']]['pbrMetallicRoughness']; open(os.path.join(folder, picture), 'wb').write(h.view(h.j['images'][h.j['textures'][m['baseColorTexture']['index']]['source']]['bufferView'])[0])
    b.save(os.path.join(folder, file), prims)


# Popsicle of endless: the ice pop that stands. Last in the list, so every older row keeps its place in the picture
MORE['Surfer'].append('surfer-ice-pop')
ONCE |= {'Surfer_IcePop_Freeze', 'Surfer_IcePop_Bump'}
about = json.load(open(new)) if os.path.exists(new) else None
kinds = about['kinds'] if about else dict(Surfer=json.load(open(os.path.join(crowd, 'surfer_clips.json'))))
for kind, data in kinds.items():
    files = [f for f in (os.path.join(src, n + '.glb') for n in MORE.get(kind, ())) if os.path.exists(f)]
    if not files: continue
    sheet = os.path.join(crowd, kind, f'bones_{kind}.exr') if about else os.path.join(crowd, 'bones.exr')
    order = data.get('bones')  # the order bake_crowd.py used
    if not order: g = b.Glb(os.path.join(art, BASE[kind])); order = [g.nodes[i]['name'] for i in g.j['skins'][0]['joints']]
    own = {k: c for k, c in data['clips'].items() if not c.get('added')}
    count = sum(c['count'] for c in own.values()); rows = [read_exr(sheet)[:count]]; clips = dict(own)
    for f in files:
        h = b.Glb(f); rig = h.by[RIGS[os.path.basename(f)][kind]] if os.path.basename(f) in RIGS else None
        skin = next(s for s in h.j['skins'] if rig is None or s['joints'][0] in h.below(rig)); names = [h.nodes[i]['name'] for i in skin['joints']]; inv = h.get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        if rig is not None: rest = b.Clip(h, None, None); rest.span(set()); inv = inv @ rest.place(rig)[0]  # from the place in the row back to the middle
        gone = set(order) - set(names)  # some clips were made without the board
        if gone - {'board'} or set(names) - set(order): raise SystemExit(f'{f}: different skeleton {sorted(set(names) ^ set(order))}')
        for a in h.j['animations']:
            name = a['name'].split('|')[-1].strip(); name = RENAME.get((os.path.basename(f), name), name); which = (os.path.basename(f), name); c = b.Clip(h, a, rig); c.span({n for n, _ in ((ch['target']['node'], 0) for ch in a['channels'])})
            m = np.stack([c.place(skin['joints'][names.index(n)]) @ inv[names.index(n)] if n in names else np.tile(np.eye(4), (c.n, 1, 1)) for n in order], 1)
            out = np.zeros((c.n, len(order), 3, 4)); out[..., :3] = b.P3 @ m[..., :3, :3] @ b.P3; out[..., 3] = m[..., :3, 3] @ b.P3
            if 'board' in order and (gone or name not in KEEPS_BOARD):
                # Without their board: it shrinks to a point inside the body.
                k = skin['joints'][names.index('pelvis')]; i = order.index('board'); out[:, i, :, :3] = 0; out[:, i, :, 3] = c.place(k)[:, :3, 3] @ b.P3
            if which in LIFT: out[:, :, :, 3] += [0, LIFT[which], 0] @ b.P3
            if which in BACK: far, frames = BACK[which]; t = np.clip(np.arange(c.n) / frames, 0, 1); out[:, :, :, 3] += (far * t * t * (3 - 2 * t))[:, None, None] * ([0, 0, 1] @ b.P3)
            clips[name] = dict(start=count, count=c.n, fps=b.FPS, loop=name not in ONCE, added=True); rows.append(out.reshape(c.n, -1, 4)); count += c.n
        suit = next((n for n in h.by if n == 'Extra_BeachBall'), None)
        if suit: worn_on_bones(h, suit, order, names, os.path.join(cache, 'weapons', 'suit'), 'T_Suit_Base.png', 'Suit_0.glb')
        # The giant ice pop of Popsicle: three flavours, each from near and from far
        for flavour in ('Tropical', 'Melon', 'Lagoon'):
            for far, lod in (('', ''), ('_Far', '_LOD1')):
                if 'Extra_IcePop_' + flavour + lod in h.by: worn_on_bones(h, 'Extra_IcePop_' + flavour + lod, order, names, os.path.join(cache, 'weapons', 'pop'), 'T_Pop_Base.png', f'Pop_{flavour}{far}.glb')
    b.exr(sheet, np.concatenate(rows)); data['clips'] = clips
    print(kind, len(own), 'moves of its own,', len(clips) - len(own), 'reactions,', count, 'frames:', ', '.join(k for k, c in clips.items() if c.get('added')))
# The milkshake on a boss's head: where it sits at rest in the art (x, y, z in metres, its size, how far it nods), and then for every frame, in Unreal's axes and cm
HATS = dict(SurfVan=('chassis', 0, -1, 7.15, 2.3, 0), BoardGiant=('head', 0, -.35, 13.1, 2.35, -4), SharkRider=('head', 0, -3.9, 4.75, 1.9, 8), KiteCaptain=('head', 0, -.05, 5.2, .95, 0), SurferKing=('head', 0, .05, 16.5, 2, 0),
            LordThermidor=('head', 0, -.25, 9.72, 1.6, 0), BigBrenda=('comb', 0, -3.95, 12.05, 1.6, 0), ExcessBaggage=('big_lid', -2.9, .71, 12.72, 2, 0), PlanetGouda=('crown', 0, -.6, 14, 2.4, 0), RiggedRita=('head', 0, .3, 13.9, 1.9, 0), RedLightFred=('head', 0, .1, 14.1, 1.8, 0), Lefty=('head', 0, -.7, 13.9, 1.7, 0),
            CuckooKlaus=('case', 0, .07, 15.15, 2, 0))  # Klaus's never nods: the hands of his clock hang on this place
MIDDLE = dict(ExcessBaggage=('Mid_', 'mid_lid', -1.394, .422, 8.041, 1.4))  # In the clips that start like this, it sits somewhere else: the suitcase in the middle has a lid of its own
for kind, (bone, x, y, z, big, nod) in HATS.items():
    if kind not in kinds or bone not in kinds[kind].get('bones', ()): continue
    m = read_exr(os.path.join(crowd, kind, f'bones_{kind}.exr')).astype(float); m = m.reshape(len(m), -1, 3, 4)[:, kinds[kind]['bones'].index(bone)]; s, c = np.sin(-np.radians(nod)), np.cos(np.radians(nod))
    at = (m[:, :, :3] @ [x, -y, z] + m[:, :, 3]) * 100; turn = m[:, :, :3] @ [[1, 0, 0], [0, c, -s], [0, s, c]]
    size = np.full(len(m), float(big))
    if kind in MIDDLE:
        start, bone, x, y, z, big = MIDDLE[kind]; rows = np.concatenate([np.arange(c['start'], c['start'] + c['count']) for n, c in kinds[kind]['clips'].items() if n.startswith(start)])
        m = read_exr(os.path.join(crowd, kind, f'bones_{kind}.exr')).astype(float); m = m.reshape(len(m), -1, 3, 4)[rows, kinds[kind]['bones'].index(bone)]
        at[rows] = (m[:, :, :3] @ [x, -y, z] + m[:, :, 3]) * 100; turn[rows] = m[:, :, :3]; size[rows] = big
    kinds[kind]['hat'] = [round(float(v), 3) for p, r, s in zip(at, turn, size) for v in (*p, *b.to_quat(r), s)]
    print(kind, 'has a place for a hat in', len(size), 'frames')
# The merged towers again: how big everybody's globe is, how far he stands from the ice cream and a boss from The Big Hunk, in metres at size 1, and where the foam and the bosses' small globe sit in every frame of their clip, like the hats above
moves = json.load(open(os.path.join(art, 'big-enemy-moves', 'moves.json')))
for kind, f in FRESH.items():
    place = lambda p: dict(bone=p[0], at=p[1:4], turn=(0, 0, 0), scale=p[4])
    if 'free-samples' in moves: AT_TOWERS[kind] = kind; moves['car-wash']['foam'][kind] = place(f['foam']); moves['snow-globe']['souvenir_globe'][kind] = place(f['globe']); moves['wrestling']['away'][kind] = f['wrestle']
    # The middle suitcase washes and buys souvenirs too, in clips of its own.
    if 'free-samples' in moves and 'mid_foam' in f: moves['car-wash']['mid_foam'] = {kind: place(f['mid_foam'])}; moves['snow-globe']['mid_globe'] = {kind: place(f['mid_globe'])}
if 'free-samples' in moves:  # ordinary surfers, for whom these towers were made
    AT_TOWERS['Surfer'] = 'surfer'; moves['car-wash']['foam']['surfer'] = dict(bone='head', at=(0, -.09, 1.313), turn=(0, 0, 0), scale=1); moves['free-samples']['stands_from']['surfer'] = dict(sample_cone=1.93, big_phony=5.85)
for kind, who in AT_TOWERS.items():
    if kind not in kinds or 'bones' not in kinds[kind] or 'free-samples' not in moves: continue
    data = kinds[kind]; far = moves['free-samples']['stands_from'].get(who, {})
    data['towers'] = dict(globe=moves['snow-globe']['globe_scale'].get(who, 1), cone=far.get('sample_cone', 0), phony=far.get('big_phony', 0), wrestle=moves['wrestling']['away'].get(who, 0)); data['wears'] = {}
    for thing, clip, where in (('Foam', 'Scrubbed', moves['car-wash']['foam']), ('Foam', 'Wash', moves['car-wash']['foam']), ('Globe', 'Souvenir', moves['snow-globe']['souvenir_globe']),
                               ('MidFoam', 'Mid_Wash', moves['car-wash'].get('mid_foam', {})), ('MidGlobe', 'Mid_Souvenir', moves['snow-globe'].get('mid_globe', {}))):
        if clip not in data['clips'] or who not in where: continue
        c, on = data['clips'][clip], where[who]; m = read_exr(os.path.join(crowd, kind, f'bones_{kind}.exr')).astype(float)[c['start']:c['start'] + c['count']]; m = m.reshape(len(m), -1, 3, 4)[:, data['bones'].index(on['bone'])]
        (sx, cx), (sy, cy), (sz, cz) = ((np.sin(a), np.cos(a)) for a in np.radians(on['turn'])); flip = np.diag([1, -1, 1])
        sits = flip @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]] @ [[1, 0, 0], [0, cx, -sx], [0, sx, cx]] @ flip  # Blender's X, Y, Z order in Unreal's axes
        at = (m[:, :, :3] @ (flip @ on['at']) + m[:, :, 3]) * 100; turn = m[:, :, :3] @ sits
        data['wears'][thing] = dict(clip=clip, at=[round(float(v), 3) for p, r in zip(at, turn) for v in (*p, *b.to_quat(r), on['scale'])])
    print(kind, 'at the merged towers:', data['towers'], ', '.join(f"{t} in {w['clip']}" for t, w in data['wears'].items()))
json.dump(about or kinds['Surfer'], open(new if about else os.path.join(crowd, 'surfer_clips.json'), 'w'), indent=1)
