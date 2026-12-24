"""Adds the newer enemies to the crowd: the rubber surfer, the leader, the chain's movements and the gear of the tough ones. Runs after bake_crowd.py and bake_reactions.py, as often as you like.

  python bake_enemies.py <ArtCache> <folder with the GLB files of export_enemies.py>

They all have the crowd's bones. So the rubber surfer and the leader know every movement a surfer knows, including what the weapons do to them, and only run and go down their own way.
The chain's movements are more rows in the surfers' picture. The gear becomes meshes that are drawn on top of a surfer, like the beach ball.
Then come the enemies with a job of their own, from JOBS: their body and movements, and what they carry as meshes on the same bones. A new model is one more line there. Without its file it is left out.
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
# Files (coast, desert, dam), their bodies, how the game calls their movements, and what they carry. In the game a body is called Kind and map, and a thing Kind_Thing_Map, see ThingNames in SpecialEnemies.cpp.
# Everything else in the file keeps its name, and so do the movements every surfer knows. halves: somebody with a left and a right half, whose movements end in _L and _R.
# loose: what hangs on the bone "board" becomes a thing called Goods, so the game can take it away. plain: the crowd's own movements that he needs without it, called Plain_Run and so on.
JOBS = dict(WorriedMum=dict(file='worried-mum', body=['surfer-mum'], names=dict(Mum_Run='Run', Mum_Attack='Attack', Mum_Hit='Hit', Mum_Down='Wipeout'), carries=dict(Stuff='mum-stuff', HoldsWings='mum-holds-wings', HoldsPot='mum-holds-pot', Wears='mum-wears')),
            MelonDad=dict(file='melon-dad', body=['surfer-dad'], names=dict(Dad_Run='Run', Dad_Hit='Hit', Dad_Down='Wipeout'), carries=dict(Goods='basket', GoodsChest='basket_chest', Stuff='basket_melons', StuffChest='basket_melons_chest', Melon='melon_hand', Wink='wink')),
            # His end keeps the last sack until it bursts, and he gets up with a spoon in his fist.
            Beachcomber=dict(file='beachcomber', body=['surfer-beachcomber'], names=dict(Comb_Run='Run', Comb_Attack='Attack', Comb_Hit_A='Hit', Comb_Burst='Wipeout'),
                             carries=dict(Sack1='sack_1', Sack2='sack_2', Sack3='sack_3', Sack4='sack_4', SackBurst='sack_burst', SpoonNeck='spoon_neck', SpoonHand='spoon_hand', Lamp='lamp_on'), loose=True),
            BalloonSeller=dict(file='balloon-seller', body=['surfer-seller'], names=dict(Float_Fly='Run', Float_Kick='Attack', Float_Land='Wipeout'),
                               carries=dict(Hat='seller-hat', HatLoose='seller-hat-loose', Sign='seller-sign', **{f'Balloon{i}': f'balloon_{i}' for i in range(1, 9)})),
            TireRoller=dict(file='tire', body=['surfer-tire'], names=dict(Tire_Roll='Run', Tire_Hit='Hit', Tire_Crash='Attack', Tire_Down='Wipeout'), carries=dict(Spiral='surfer-tire-dizzy'), loose=True, plain=('Run', 'Hit', 'Attack')),
            Lullaby=dict(file='lullaby', body=['surfer-lullaby'], names=dict(Sing_Run='Run', Sing_Attack='Attack', Sing_Hit='Hit', Sing_Down='Wipeout')),
            Builder=dict(file='builder', body=['builder'], names=dict(Build_Run='Run', Build_Attack='Attack', Build_Hit_A='Hit', Build_Down='Wipeout')),
            Twins=dict(file='twins', body=['twin-left', 'twin-right'], names=dict(Twin_Run='Run', Twin_Fight='Idle', Twin_Attack='Attack', Twin_Hit_A='Hit', Twin_Down='Wipeout'), halves='twins-crowd-clips'),
            # Hidden, he has a hit and an attack of his own. Without the cardboard he uses the crowd's.
            Sneak=dict(file='sneak', body=['surfer-sneak'], names=dict(Sneak_Run='Run', Sneak_Down='Wipeout'), carries=dict(Goods='sneak-cutout')),
            # also: thrown off the car she does the same as when she is beaten.
            Hitchhiker=dict(file='hitchhiker', body=['surfer-hitchhiker'], names=dict(Hitch_Run='Run', Hitch_Idle='Idle', Hitch_Attack='Attack', Hitch_Hit='Hit', Hitch_Cheer='Cheer', Hitch_Slide='Slide', Hitch_GetUp='GetUp', Hitch_Off='Wipeout'), also=dict(Hitch_Off='Wipeout')))
LOOPS |= {'Comb_Run', 'Comb_Flee', 'Float_Fly', 'Float_One', 'Float_Fall', 'Float_Run', 'Tire_Roll', 'Tire_Hit', 'Tire_Dizzy', 'Mum_Run', 'Dad_Run', 'Dad_Aim', 'Sing_Run', 'Sing_Song', 'Build_Run', 'Build_Dig', 'Twin_Run', 'Twin_Fight', 'Twin_DragLeft', 'Twin_DragRight',
          'Sneak_Run', 'Sneak_Freeze', 'Sneak_Shiver', 'Sneak_Shame', 'Hitch_Run', 'Hitch_Idle', 'Hitch_Wave', 'Hitch_Ride_A', 'Hitch_Ride_B'}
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


def mesh(g, start, folder, look, atlas=(), board=None):
    """All its versions, from close up to far away. With an atlas, each material's part of the picture lies beside the others. board: only what hangs on that bone (True), or only the rest (False)."""
    skin = g.j['skins'][0]; to = np.array([order.index(g.nodes[i]['name']) for i in skin['joints']]); found = sorted((n for n in g.nodes if 'mesh' in n and n['name'].startswith(start + '_LOD')), key=lambda n: n['name'])
    if len(found) not in (2, 3, 4): raise SystemExit(f'{start}: {len(found)} versions instead of 4')  # small things have fewer
    if not atlas:
        for old in range(len(found), 4):
            if os.path.exists(os.path.join(folder, f'{look}_{old}.glb')): os.remove(os.path.join(folder, f'{look}_{old}.glb'))
    for l, n in enumerate(found):
        s = dict(at={}, tris=[], n=0)
        for p in g.j['meshes'][n['mesh']]['primitives']:
            a = p['attributes']; j, w = to[g.get(a['JOINTS_0']).astype(int)], g.get(a['WEIGHTS_0']).astype(float); q = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, q, 1), np.take_along_axis(w, q, 1); w /= w.sum(1, keepdims=True)
            uv = g.get(a['TEXCOORD_0']).astype(float)
            if len(atlas) > 1 and (uv.min() < -.001 or uv.max() > 1.001): raise SystemExit(f"{n['name']}: its picture repeats")
            if len(atlas) > 1: uv = np.stack([(uv[:, 0] + atlas.index(p['material'])) / len(atlas), uv[:, 1]], 1)
            for key, v in dict(POSITION=g.get(a['POSITION']), NORMAL=g.get(a['NORMAL']), TEXCOORD_0=uv, TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1)).items(): s['at'].setdefault(key, []).append(np.asarray(v, np.float32))
            t = g.get(p['indices']).reshape(-1, 3).astype(int)
            if board is not None: t = t[(np.where(j == order.index('board'), w, 0).sum(1) > .999)[t].all(1) == board]
            s['tris'].append(t + s['n']); s['n'] += len(j)
        if board is not None:
            # Only the points that are left.
            t = np.concatenate(s['tris']); used, t = np.unique(t, return_inverse=True); s['at'] = {k: [np.concatenate(v)[used]] for k, v in s['at'].items()}; s['tris'] = [t.reshape(-1, 3)]; s['n'] = len(used)
        b.save(os.path.join(folder, f'{look}_{l}.glb'), dict(Crowd=s))


# How far from the ice cream they stand and so on: they're as big as a surfer
TOWERS = {k: surfer[k] for k in ('towers',) if k in surfer}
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
    kinds[kind] = dict(looks=about_looks, clips=mine, bones=order, **TOWERS); print(kind, len(rows), 'frames,', [l['name'] for l in about_looks], ', '.join(sorted(k for k, c in mine.items() if c.get('added') == MARK)))

rows = [base]; append(rows, clips, movements(b.Glb(os.path.join(src, 'chain.glb')))); rows = np.concatenate(rows); b.exr(sheet, rows); surfer['clips'] = clips
print('Surfer', len(rows), 'frames,', ', '.join(k for k, c in clips.items() if c.get('added') == MARK))

# The desert has gear of its own, for when that map is in the game.
g = b.Glb(os.path.join(src, 'tough-coast.glb')); folder = os.path.join(crowd, 'Gear'); os.makedirs(folder, exist_ok=True); picture(g, 0).save(os.path.join(folder, 'T_Gear_Base.png')); mesh(g, 'tough1', folder, 'Gear1')
for look in surfer['looks']: mesh(g, 'tough2-' + look['name'].lower(), folder, 'Gear2_' + look['name'])
print('Gear', len(os.listdir(folder)) - 1, 'meshes')

for kind, job in JOBS.items():
    files = [(m, os.path.join(src, f"{job['file']}-{m.lower() or 'coast'}.glb")) for m in ('', 'Desert', 'Dam')]
    if not all(os.path.exists(f) for _, f in files) or ('halves' in job and not os.path.exists(os.path.join(src, job['halves'] + '.glb'))): print(kind, 'has no model yet'); kinds.pop(kind, None); continue
    first = b.Glb(files[0][1]); own = movements(first); names = job['names']; folder = os.path.join(crowd, kind); os.makedirs(folder, exist_ok=True); used = set(names.values())
    if 'halves' in job:
        # Nobody else moves like them, so everything comes twice: first all left halves, then all right ones in the same order.
        everyone = movements(b.Glb(os.path.join(src, job['halves'] + '.glb'))); mine = {}; rows = []
        for side in 'LR':
            half = {n[:-2]: r for n, r in everyone.items() if n.endswith('_' + side) and n[:-2] not in used and not any(n.startswith(u + '_') for u in used - {'Run', 'Idle', 'Attack', 'Hit'})}; half |= {n[:-2]: r for n, r in own.items() if n.endswith('_' + side)}
            if side == 'L': append(rows, mine, half, names); left = [len(half[n]) for n in sorted(half)]; count = sum(left)
            else:
                if [len(half[n]) for n in sorted(half)] != left: raise SystemExit(f'{kind}: the two halves differ')
                append(rows, {}, half); mine['Right'] = dict(start=count, count=1, fps=b.FPS, loop=False, added=MARK)
        for n, c in mine.items():
            if n in clips: c['loop'] = clips[n]['loop']
    else:
        mine = {k: dict(c) for k, c in clips.items() if c.get('added') != MARK and k not in used and not (k.startswith('Wipeout') and 'Wipeout' in used)}; rows = [base]; append(rows, mine, own, names)
    for n in job.get('plain', ()): mine['Plain_' + n] = dict(clips[n], added=MARK)
    for n in names:
        if n in LOOPS: mine[names[n]]['loop'] = True
    for n, same in job.get('also', {}).items(): mine[n] = dict(mine[same])
    rows = np.concatenate(rows); b.exr(os.path.join(folder, f'bones_{kind}.exr'), rows); about_looks = []; worn = []
    for on, f in files:
        g = first if not on else b.Glb(f)
        for body in job['body']:
            look = kind + (body.split('-')[-1].title() if len(job['body']) > 1 else '') + on; about_looks.append(dict(name=look, picture=kind + on, lods=4)); mesh(g, body, folder, look, board=False if 'loose' in job else None)
        for thing, start in job.get('carries', {}).items(): name = f'{kind}_{thing}' + (f'_{on}' if on else ''); mesh(g, start, folder, name); worn.append(dict(name=name, picture=kind + on))
        if 'loose' in job: name = f'{kind}_Goods' + (f'_{on}' if on else ''); mesh(g, job['body'][0], folder, name, board=True); worn.append(dict(name=name, picture=kind + on))
        picture(g, 0).save(os.path.join(folder, f'T_{kind}{on}_Base.png'))
    kinds[kind] = dict(looks=about_looks, clips=mine, bones=order, worn=worn, **TOWERS); print(kind, len(rows), 'frames,', [l['name'] for l in about_looks], len(worn), 'things,', ', '.join(sorted(k for k, c in mine.items() if c.get('added') == MARK)))
json.dump(about, open(new, 'w'), indent=1)
