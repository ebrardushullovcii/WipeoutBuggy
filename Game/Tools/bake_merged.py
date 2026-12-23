"""Turns the merged towers into plain meshes plus one picture of all their movements, the way bake_props.py does it for the weapons.

  python bake_merged.py <folder with the GLB files> <output folder>

What is different from the weapons:
- every tower has lighter versions for the distance, and all of them share the same bones, so one set of frames moves them all.
- the part that aims (Riptide on the slushie machine, the lamp of the speed trap) becomes a piece of its own, so the game can turn it on top of its clip.
- the picture holds full numbers instead of half ones, because a tower is 25 m high and half numbers are only good to 2 cm up there.
merged.json lists the models with their clips, their pieces, and where named places such as the riders of the snow globe are in every frame.
A new merged tower is one line in MODELS and one in FILES in export_merged.py.
"""
import json, os, re, shutil, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bake_props import FPS, P3, Clip, Glb, materials, save, slug, to_quat

# Whose tongues there are
LICKERS = {'': 'Surfer', '_tower_breaker': 'TowerBreaker', '_crowd_carrier': 'CrowdCarrier', '_car_hunter': 'CarHunter', '_kite_surfer': 'KiteSurfer', '_small_surfer': 'SmallSurfer'}

# meshes: what it is made of, as the start of their names. rig: the armature, when there are several. clips: other names for some clips. aim: the bone that turns, with everything on it.
# spots: bones the game asks for, a star stands for numbers. only: parts that belong to one clip and are gone in all others. loop: clips that go round. shadow: 0 for see-through things.
# without: starts of names that belong to another model in the same file. drop: clips the game doesn't need. sets: the same clip several times with other parts showing, which are gone everywhere else. worn: hangs on this bone of the surfer in that file, and moves with his clips.
MODELS = {
    'SlushieMachine': dict(file='slushie-machine', meshes=['SlushieMachine_'], aim='riptide_turn', spots=['blast', 'riptide_turn', 'peak'], solid='Slushie_Col_'),
    'SlushRoad': dict(file='slushie-machine', meshes=['SlushRoad']), 'SlushEnd': dict(file='slushie-machine', meshes=['SlushEnd']), 'SlushPuddle': dict(file='slushie-machine', meshes=['SlushPuddle']), 'SlushCollar': dict(file='slushie-machine', meshes=['SlushCollar']),
    'Frankenfridge': dict(file='frankenfridge', meshes=['FF_'], spots=['FF_Head', 'FF_Door', 'FF_Body_Pivot'], solid='FF_Col_', only={'FF_FX_Strike': 'Attack', 'FF_FX_Shock': 'Attack', 'FF_FX_Fog': 'Attack', 'FF_Snowman_': 'Attack'}),
    'Snowman_1': dict(file='snowman', meshes=['Snowman_Topper'], loop=['March']), 'Snowman_2': dict(file='snowman', meshes=['Snowman_Sparky'], loop=['March']), 'Snowman_3': dict(file='snowman', meshes=['Snowman_Bobble'], loop=['March']),
    'EelOfFortune': dict(file='eel-of-fortune', meshes=['EelOfFortune_'], clips={'Spin': 'Attack'}, spots=['wheel', 'riptide_gun', 'livewire_head', 'zap'], solid='EelOfFortune_Col_'),
    'BadHairDay': dict(file='bad-hair-day', meshes=['BadHairDay_'], spots=['live_head', 'gusto_head', 'fx_bolts', 'fx_wind'], solid='BadHairDay_Col_'),
    'CarWash': dict(file='car-wash', meshes=['CarWash_'], spots=['roller', 'light_go', 'light_wait'], solid='CarWash_Col_'),
    'Sweeper': dict(file='car-wash', meshes=['Sweeper_'], rig='Sweeper', loop=['Roll']),
    'SurferFoam': dict(file='car-wash-SurferFoam', meshes=['SurferFoam'], shadow=0),  # written by art/big-enemy-moves/source/export.py, like the tongue below
    'SnowGlobe': dict(file='snow-globe', meshes=['SnowGlobe_'], spots=['globe', 'penguin_head', 'gusto_head', 'rider_*'], solid='SnowGlobe_Col_'),
    'SurferGlobe': dict(file='snow-globe', meshes=['SurferGlobe'], shadow=0),
    'DunkTank': dict(file='dunk-tank', meshes=['DunkTank_'], aim='riptide_turn', spots=['phony', 'riptide_turn', 'bag', 'splash'], solid='Dunk_Col_'),
    'DunkWave': dict(file='dunk-tank', meshes=['DunkWave'], shadow=0), 'DunkPuddle': dict(file='dunk-tank', meshes=['DunkPuddle'], shadow=0),
    'WackyWalter': dict(file='wacky-walter', meshes=['WackyWalter_'], spots=['walter_hand_L', 'walter_hand_R', 'walter_head', 'bag'], solid='Walter_Col_'),
    'FlumeOfDoom': dict(file='flume-of-doom', meshes=['FD_', 'GU_', 'KK_'], spots=['FD_Ride_*', 'GU_Bowl', 'KK_Card'], solid='FD_Col_', clips={'Ride': 'Attack'},
                        only={'FD_FX_': 'Attack', 'FD_Ring_': 'Attack', 'KK_Card': 'Attack'}, leave=['FD_Col_Slide']),
    'SpeedTrap': dict(file='speed-trap', meshes=['SpeedTrap_'], aim='glare_turn', spots=['glare_eye', 'glare_turn', 'whistler_head'], solid='SpeedTrap_Col_'),
    'SurferTicket': dict(file='speed-trap', meshes=['SurferTicket'], shadow=0),
    'BugZapper': dict(file='bug-zapper', meshes=['BugZapper_'], spots=['heart', 'lamp', 'phony', 'bag'], solid='BugZapper_Col_', loop=['BagWait']),
    'FreeSamples': dict(file='free-samples', meshes=['FreeSamples_'], spots=['phony_body', 'phony_hand_L', 'phony_hand_R', 'penguin_head', 'bag'], solid='FreeSamples_Col_'),
    'SampleCone': dict(file='free-samples', meshes=['SampleCone']), 'SampleIce': dict(file='free-samples', meshes=['SampleIce'], shadow=0),
    'GoWithTheFlow': dict(file='go-with-the-flow', meshes=['GF_', 'GU_', 'MV_'], without=['GF_Pool_', 'GF_Ring', 'GF_Surfer_'], clips={'Flow': 'Attack'}, solid='GF_Col_', spots=['MV_Head', 'GU_Lid'], loop=['Faster']),
    'FlowPool': dict(file='go-with-the-flow', meshes=['GF_Pool_'], loop=['PoolDrift'], drop=['PoolFast'], shadow=0),  # PoolFast is PoolDrift at twice the speed, and the game speeds it up by itself
    'FlowRing': dict(file='go-with-the-flow', meshes=['GF_Ring']), 'FlowSlices': dict(file='go-with-the-flow', meshes=['GF_Surfer_Slices'], worn=('surfer-flow', 'head'), loop=['Drift'], shadow=0),
    # Her ramp, her legs and her tail are Kicker's own shapes, only bigger, see Ramp in data/merged_looks.csv. Nobody bumps his head on their belly during a jump.
    'GoodCoachBadCoach': dict(file='good-coach-bad-coach', meshes=['GB_', 'KK_', 'MV_'], without=['GB_Arrow_', 'GB_Bonk'], clips={'Orders': 'Attack'}, solid='GB_Col_', leave=['GB_Col_Body'], spots=['KK_Head', 'MV_Head'],
                              sets={'Score': {f'Score_{n}': [f'KK_Card_{n:02}', f'MV_Card_{16 - n:02}'] for n in range(6, 11)}}),
    'CoachArrows': dict(file='good-coach-bad-coach', meshes=['GB_Arrow_', 'GB_Bonk'], shadow=0),
    # One tongue for everybody, with clips for each one's own: Lick_CarHunter, LickStuck_CarHunter and so on.
    'SurferTongue': dict(file='free-samples-SurferTongue', meshes=['SurferTongue'], shadow=0, loop=[f'{c}_{k}' for c in ('Lick', 'LickStuck') for k in LICKERS.values()],
                         clips={f'Tongue_{c}{w}': f'{c}_{k}' for c in ('Lick', 'LickStuck', 'LickFree') for w, k in LICKERS.items()}),
}


def lod(name): m = re.search(r'_LOD(\d)$', name); return int(m[1]) if m else 0


def bake(g, name, spec):
    """All versions of one model at once. Returns its pieces as {(lod, aims): primitives}, its frames, its clips and the places the game asks for."""
    base = lambda i: g.by.get(re.sub(r'_LOD\d$', '', g.nodes[i]['name']), i)  # the lighter parts have no moves of their own and follow the full ones
    meshes = [i for i, x in enumerate(g.nodes) if 'mesh' in x and x['name'].startswith(tuple(spec['meshes'])) and not x['name'].startswith(tuple(spec.get('without', ()))) and '_Col_' not in x['name']]
    if not meshes: raise SystemExit(f'{name}: no meshes called {spec["meshes"]}. There are: {sorted(x["name"] for x in g.nodes if "mesh" in x)}')
    spots = {}
    for s in spec.get('spots', ()):
        found = [n for n in g.by if re.fullmatch(re.escape(s).replace(r'\*', r'\d+'), n)]
        if not found: raise SystemExit(f'{name}: no place called {s}')
        spots |= {n: g.by[n] for n in sorted(found, key=lambda n: [int(x) for x in re.findall(r'\d+', n)])}
    aim = g.by[spec['aim']] if 'aim' in spec else None
    aimed = set(g.below(aim)) if aim is not None else set()

    def line(i):
        out = []
        while i is not None: out.append(i); i = g.up.get(i)
        return out
    needs = set()
    for i in meshes:
        for k in (g.j['skins'][g.nodes[i]['skin']]['joints'] if 'skin' in g.nodes[i] else [base(i)]): needs |= set(line(k))
    for i in spots.values(): needs |= set(line(i))
    anims = sorted((a for a in g.j.get('animations', []) if any(c['target'].get('node') in needs for c in a['channels'])), key=lambda a: a['name'])
    clips = []
    for a in anims or [None]:
        c = Clip(g, a, None); c.span(needs); whole = slug(a['name']) if a else 'Idle'; label = whole.split('_')[-1]
        if label not in spec.get('drop', ()): clips += [(n, c) for n in spec.get('sets', {}).get(label, [spec.get('clips', {}).get(whole, spec.get('clips', {}).get(label, label))])]
    if len({n for n, _ in clips}) != len(clips): raise SystemExit(f'{name}: two clips with the same name: {[a["name"] for a in anims]}')

    shows = {k: {v} for k, v in spec.get('only', {}).items()}  # the clips it shows in, for parts that come and go
    for versions in spec.get('sets', {}).values():
        for n, parts in versions.items():
            for k in parts: shows.setdefault(k, set()).add(n)
    for x in g.nodes:  # all but one of them are shrunk to nothing in the art. Here the version decides
        if any(x['name'].startswith(k) for v in spec.get('sets', {}).values() for parts in v.values() for k in parts): x.pop('scale', None)
    gone = lambda i: next((v for k, v in shows.items() if any(g.nodes[n]['name'].startswith(k) for n in line(i))), None)
    rest = Clip(g, None, None); rest.span(set())
    flat = lambda i: bool(gone(i)) or abs(np.linalg.det(rest.place(i)[0][:3, :3])) < .1  # parts that flicker or come and go may rest at any size, so they keep their own space
    bones, known, pieces, mixed = [], {}, {}, 0  # bones: (node, bind matrix, the only clips it shows in)

    def bone(key, node, bind, only=None):
        if key not in known: known[key] = len(bones); bones.append((node, bind, only))
        return known[key]
    for i in sorted(meshes, key=lambda i: (lod(g.nodes[i]['name']), g.nodes[i]['name'])):
        x = g.nodes[i]; skin = g.j['skins'][x['skin']] if 'skin' in x else None
        for p in g.j['meshes'][x['mesh']]['primitives']:
            a = p['attributes']; v = g.get(a['POSITION']).astype(float); nrm = g.get(a['NORMAL']).astype(float); uv = g.get(a['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in a else np.zeros((len(v), 2))
            t = g.get(p['indices']).reshape(-1, 3).astype(int)
            if skin:
                inv = g.get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); j, w = g.get(a['JOINTS_0']).astype(int), g.get(a['WEIGHTS_0']).astype(float)
                k = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, k, 1), np.take_along_axis(w, k, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
                j = np.where(w > 1e-4, j, j[:, :1]); turns = np.isin(np.array(skin['joints'])[j], list(aimed))
                mixed += int((turns.any(1) & ~turns.all(1)).sum()); turns = turns[:, 0]
                table = {q: bone(skin['joints'][q], skin['joints'][q], inv[q]) for q in np.unique(j)}
                j = np.vectorize(table.get)(j)
            else:
                b = base(i); m = rest.place(b)[0] if not flat(b) else np.eye(4)
                # A lighter part has the shape and the place of the full one. Its own node in the GLB can't be trusted: the export leaves the full parts in the pose of a clip, but not the lighter ones.
                v = v @ m[:3, :3].T + m[:3, 3]; nrm = nrm @ np.linalg.inv(m[:3, :3]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
                if np.linalg.det(m[:3, :3]) < 0: t = t[:, ::-1]
                still = not anims
                q = bone('still', None, np.eye(4)) if still else bone(b, b, np.linalg.inv(rest.place(b)[0]) if not flat(b) else np.eye(4), gone(b))
                j, w = np.full((len(v), 3), q), np.tile([1., 0, 0], (len(v), 1)); turns = np.zeros(len(v), bool)
            mat = slug(g.j['materials'][p['material']]['name']) if 'material' in p else 'None'
            for turn in (False, True):
                keep = t[turns[t[:, 0]] == turn]
                if not len(keep): continue
                use, back = np.unique(keep, return_inverse=True)
                slot = pieces.setdefault((lod(x['name']), turn), {}).setdefault(mat, dict(at={}, tris=[], n=0))
                for key, val in dict(POSITION=v, NORMAL=nrm, TEXCOORD_0=uv, TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1)).items(): slot['at'].setdefault(key, []).append(np.asarray(val[use], np.float32))
                slot['tris'].append(back.reshape(-1, 3) + slot['n']); slot['n'] += len(use)
    if mixed: print(f'   {name}: {mixed} points hang between the aiming part and the rest')
    rows, table, places = [], {}, {s: {} for s in spots}
    for label, c in clips:
        m = np.stack([(np.tile(np.eye(4), (c.n, 1, 1)) if n is None else c.place(n) if not only or label in only else np.zeros((c.n, 4, 4))) @ bind for n, bind, only in bones], 1)
        out = np.zeros((c.n, len(bones), 3, 4)); out[..., :3] = P3 @ m[..., :3, :3] @ P3; out[..., 3] = m[..., :3, 3] @ P3
        table[label] = [sum(len(r) for r in rows), c.n, label == 'Idle' and c.n > 1 or label in spec.get('loop', ())]; rows.append(out)
        for s, i in spots.items():
            f = c.place(i); r = P3 @ f[:, :3, :3] @ P3; at = f[:, :3, 3] @ P3 * 100
            places[s][label] = [round(float(v), 3) for k in range(c.n) for v in (*at[k], *to_quat(r[k]))]
    return pieces, np.concatenate(rows), table, places, [s for s, i in spots.items() if i in aimed]


def worn(g, bone, spec):
    """Clips for something without any, on a bone of the surfer. It has to lie where it would be on a surfer at rest."""
    skin = g.j['skins'][0]; k = [g.nodes[i]['name'] for i in skin['joints']].index(bone); node = skin['joints'][k]; bind = g.get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)[k]
    rows, table = [], {}
    for a in sorted(g.j['animations'], key=lambda a: a['name']):
        c = Clip(g, a, None); c.span({ch['target']['node'] for ch in a['channels']}); m = c.place(node) @ bind; label = slug(a['name']).split('_')[-1]
        out = np.zeros((c.n, 1, 3, 4)); out[..., :3] = (P3 @ m[:, :3, :3] @ P3)[:, None]; out[..., 3] = (m[:, :3, 3] @ P3)[:, None]
        table[label] = [sum(len(r) for r in rows), c.n, label in spec.get('loop', ())]; rows.append(out)
    return np.concatenate(rows), table


def exr(path, rgba):
    """A plain uncompressed EXR with full numbers."""
    h, w, _ = rgba.shape; full = rgba.astype('<f4')
    attr = lambda n, t, d: n.encode() + b'\0' + t.encode() + b'\0' + struct.pack('<i', len(d)) + d
    chans = b''.join(c.encode() + b'\0' + struct.pack('<iBBBBii', 2, 0, 0, 0, 0, 1, 1) for c in 'ABGR') + b'\0'
    box = struct.pack('<4i', 0, 0, w - 1, h - 1)
    head = struct.pack('<ii', 20000630, 2) + attr('channels', 'chlist', chans) + attr('compression', 'compression', b'\0') + attr('dataWindow', 'box2i', box) + attr('displayWindow', 'box2i', box) \
        + attr('lineOrder', 'lineOrder', b'\0') + attr('pixelAspectRatio', 'float', struct.pack('<f', 1)) + attr('screenWindowCenter', 'v2f', struct.pack('<2f', 0, 0)) + attr('screenWindowWidth', 'float', struct.pack('<f', 1)) + b'\0'
    size = w * 16; at = len(head) + 8 * h
    with open(path, 'wb') as f:
        f.write(head); f.write(b''.join(struct.pack('<Q', at + y * (size + 8)) for y in range(h)))
        for y in range(h): f.write(struct.pack('<ii', y, size) + full[y][:, [3, 2, 1, 0]].T.tobytes())


def hulls(path, start, leave):
    """What the car bumps into, in Unreal's cm. Blender is right-handed, so Y turns round."""
    if not start or not os.path.exists(path): return []
    return [[[round(x * 100, 2), round(-y * 100, 2), round(z * 100, 2)] for x, y, z in pts] for n, pts in sorted(json.load(open(path)).items()) if n.startswith(start) and n not in leave]


def shell(blocks):
    """Something for Unreal to import. Nobody sees it, and the real shapes are set by build_merged.py."""
    v = np.array([p for b in blocks for p in b], np.float32)[:, [0, 2, 1]] / 100; t, at = [], 0
    for b in blocks: t += [[at, at + k, at + k + 1] for k in range(1, len(b) - 1)]; at += len(b)
    n, two = np.tile(np.array([0, 1, 0], np.float32), (len(v), 1)), np.zeros((len(v), 2), np.float32)
    return dict(Solid=dict(at=dict(POSITION=[v], NORMAL=[n], TEXCOORD_0=[two]), tris=[np.array(t)], n=len(v)))


if __name__ == '__main__':
    src, out = sys.argv[1:3]
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(os.path.join(out, 'pictures')); os.makedirs(os.path.join(out, 'pieces')); os.makedirs(os.path.join(out, 'solid'))
    models, frames, pictures, notes, start, have = {}, [], {}, {}, 0, {}
    for name, spec in MODELS.items():
        path = os.path.join(src, spec['file'] + '.glb')
        if not os.path.exists(path): print('MERGED missing', spec['file']); continue
        if have.get('file') != spec['file']: have = dict(file=spec['file'], glb=Glb(path))
        g = have['glb']; pieces, m, clips, places, aimed = bake(g, name, spec); used, listed = set(), []
        if 'worn' in spec:
            on = os.path.join(src, spec['worn'][0] + '.glb')
            if not os.path.exists(on): print('MERGED missing', spec['worn'][0]); continue
            m, clips = worn(Glb(on), spec['worn'][1], spec)
        for (k, turn), prims in sorted(pieces.items()):
            piece = name + ('_Aim' if turn else '') + (f'_{k}' if k else ''); save(os.path.join(out, 'pieces', piece + '.glb'), prims); used |= set(prims)
            listed.append(dict(mesh=f'/Game/Art/Merged/{piece}.{piece}', lod=k, aim=turn))
        for c in clips.values(): c[0] += start
        models[name] = dict(pieces=listed, clips=clips, spots=places, aim=spec.get('aim', ''), aimed=aimed, shadow=bool(spec.get('shadow', 1)), solid=hulls(os.path.join(src, spec['file'] + '-solid.json'), spec.get('solid'), spec.get('leave', ())))
        if models[name]['solid']: save(os.path.join(out, 'solid', name + '_Solid.glb'), shell(models[name]['solid']))
        frames.append(m); start += len(m); materials(g, used, os.path.join(out, 'pictures'), pictures, notes)
        print(f'MERGED {name:15} {"/".join(str(sum(sum(len(t) for t in p["tris"]) for p in v.values())) for _, v in sorted(pieces.items())):34} triangles {m.shape[1]:3} bones, {len(models[name]["solid"]):2} hulls  {" ".join(f"{k}:{v[1]}{chr(126) if v[2] else str()}" for k, v in clips.items())}')
    wide = max(m.shape[1] for m in frames); sheet = np.zeros((start, wide * 3, 4), np.float32); y = 0
    for m in frames: sheet[y:y + len(m), :m.shape[1] * 3] = m.reshape(len(m), -1, 4); y += len(m)
    exr(os.path.join(out, 'merged_bones.exr'), sheet)
    json.dump(dict(fps=FPS, models=models), open(os.path.join(out, 'merged.json'), 'w'), separators=(',', ':')); json.dump(notes, open(os.path.join(out, 'materials.json'), 'w'), indent=1)
    print('MERGED picture', sheet.shape[1], 'x', sheet.shape[0], 'largest move', round(float(np.abs(sheet[..., 3]).max()), 1), 'm,', len(pictures), 'pictures,', len(notes), 'materials')
