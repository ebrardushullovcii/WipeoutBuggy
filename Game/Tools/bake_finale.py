"""Turns the models of the dam's finale into plain meshes plus one small picture of all their movements, like bake_props.py does for the weapons.

  python bake_finale.py <folder with the GLB files of export_finale.py> <output folder>

Three things are different here: many pieces have no pictures, only paint in their points, so the paint comes along. The bursting water has two layers of
UVs of its own, so its bones wait in later ones. And the king's great wave is made right here, because the game has to stretch it from 14 to 110 m.
In finale.exr every row is one frame and every bone takes three pixels. finale.json says where each clip starts, in the same way as props.json.
"""
import json, math, os, re, shutil, sys
import numpy as np
import bake_props as B

LOOPS = {'Foam_Roll', 'Foam_Break', 'Soap_Surf', 'Ring_Bob', 'Lift_Bob', 'Lift_Wait', 'Lift_Party', 'Wave_Cheer', 'Wave_Belly', 'DamLeak_Loop', 'DamBurst_Pour', 'Whirl_Loop', 'Toys_Loop', 'Ride', 'Puddle_Wave', 'Float', 'Cheer', 'Roll', 'Board_Surf', 'Still', 'Tub_Float', 'Fir_Sneak', 'Fir_Frozen', 'Fir_Run', 'Fir_Peek', 'Toll_Sleep', 'Toll_Paper', 'Toll_Paper_Torn'}
B.LOOPS, B.ONCE = re.compile('^(?:' + '|'.join(sorted(LOOPS)) + ')$'), set()

SURFERS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')
CARS = ('Buggy', 'Motorcycle', 'Monster Truck', 'Tow Truck', 'Ice Cream Truck', 'Shopping Cart')
KING = {0: ('Ride', 'Entrance', 'Cheer', 'Wipeout'), 1: ('Ride', 'Wipeout'), 2: ('Ride', 'Cheer', 'Wipeout'), 3: ('Wipeout', 'Puddle_Wave', 'Float')}
# File, then per piece: root, the node it hangs on. only: names of its meshes. keep: the only clips it needs. spots and shadow as in bake_props.py.
PIECES = {
    'breaking-wave': {**{f'FoamRoll{i}': dict(root=f'FoamRoll{i}_Rig', shadow=0, spots=['ride_1', 'ride_2', 'ride_3']) for i in (1, 2, 3)}, **{f'FoamCrest{i}': dict(root=f'FoamCrest{i}_Rig', shadow=0) for i in (1, 2)},
                      'FoamCurtain': dict(root='FoamCurtain_Rig', shadow=0), 'FoamTrailThick': dict(root='Foam Trail Thick', shadow=0), 'FoamTrailThin': dict(root='Foam Trail Thin', shadow=0), 'SoapSurfer': dict(root='SoapSurfer_Rig')},
    'last-ride': {'RideRing': dict(root='Ride Ring rig'), **{f'Lift{n}': dict(root=f'Lift {n} rig', spots=['seat']) for n in ('Jetty', 'Sofa', 'Bathtub', 'Fridge', 'Washer', 'Roof')}},
    'passengers': {f'Rider_{n}': dict(root='surfer-dam', only=[f'surfer-{n}_LOD0']) for n in SURFERS},
    'dam-burst': dict(DamLeak=dict(root='DamLeak_Rig', lod=1), DamBurst=dict(root='DamBurst_Rig', lod=1)),
    'plughole': dict(PlugholeWhirl=dict(root='PlugholeWhirl_Rig', shadow=0, lod=1), PlugholeToys=dict(root='PlugholeToys_Rig', lod=1)),
    'king': {f'King{k}': dict(root='KK_Rig', step=k, keep=clips) for k, clips in KING.items()},
    'kings-board': dict(KingsBoard=dict(root='Kings_Board')),
    'kings-ride-wave': dict(KingsRideWave=dict(root='KR_Rig', shadow=0)),
    'car-boards': {**{'Board_' + c.replace(' ', ''): dict(root=c + ' board rig', only=['Board ' + c]) for c in CARS}, **{'Wake_' + c.replace(' ', ''): dict(root=c + ' board rig', only=['Wake ' + c], shadow=0) for c in CARS}},
    **{c.lower().replace(' ', '-') + '-board': {'Board_' + c.replace(' ', ''): dict(root=c + ' board rig', only=['Board ' + c]), 'Wake_' + c.replace(' ', ''): dict(root=c + ' board rig', only=['Wake ' + c], shadow=0)} for c in ('Lawnmower', 'Bumper Car', 'Swan Boat', 'Stretch Limo', 'Dragster')},
    # Pipe Dream's surprises. The surfer in the tub is a piece of his own, drawn at the tub's place with the same clip and frame
    'pipe-tub': dict(PipeTub=dict(root='Pipe Tub rig', only=['Pipe Tub']), PipeTub_Kip=dict(root='Pipe Tub rig', only=['surfer-kip_LOD0'])),
    'sneaky-firs': {'SneakyFir_' + n: dict(root=f'Sneaky Fir {n} rig') for n in ('Flowers', 'Stripes', 'Kid')},
    'toll-booth': dict(TollBooth=dict(root='Toll Booth rig'), TollPaper=dict(root='Toll Paper rig')),
    'hay-bale': dict(HayBale=dict(root='HayBale')),
}


def find(g, name):
    """The exporter may put something behind a name that a mesh or a bone has as well."""
    if name in g.by: return name
    for n in g.by:
        if re.sub(r'[.\d]+$', '', n) == name: return n
    raise SystemExit(f'no node {name}. There are: {sorted(g.by)}')


def layers(g, name, spec):
    """Paint and the first two UVs of every point, in the order in which bake_props.bake() puts the points together."""
    out = {}
    for i in g.below(g.by[name]):
        x = g.nodes[i]
        if 'mesh' not in x or not x['name'].startswith(tuple(spec['only'])): continue
        for p in g.j['meshes'][x['mesh']]['primitives']:
            a = p['attributes']; n = g.j['accessors'][a['POSITION']]['count']
            paint = g.get(a['COLOR_0']).astype(float) if 'COLOR_0' in a else np.ones((n, 4))
            if paint.shape[1] == 3: paint = np.column_stack([paint, np.ones(n)])
            uv = [g.get(a[f'TEXCOORD_{k}']).astype(float) if f'TEXCOORD_{k}' in a else np.zeros((n, 2)) for k in (0, 1)]
            s = out.setdefault(B.slug(g.j['materials'][p['material']]['name']) if 'material' in p else 'None', dict(paint=[], one=[], two=[]))
            s['paint'].append(paint); s['one'].append(uv[0]); s['two'].append(uv[1])
    return {k: {n: np.concatenate(v).astype(np.float32) for n, v in s.items()} for k, s in out.items()}


def save(path, prims):
    """Like bake_props.save(), for any number of UVs and with paint."""
    kinds = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}; views, acc, data, out, mats = [], [], b'', [], []
    def add(a, target):
        nonlocal data
        raw = np.ascontiguousarray(a).tobytes(); data += b'\0' * (-len(data) % 4); views.append(dict(buffer=0, byteOffset=len(data), byteLength=len(raw), target=target)); data += raw
        e = dict(bufferView=len(views) - 1, componentType=5126 if a.dtype == np.float32 else 5125, count=len(a), type=kinds[1 if a.ndim == 1 else a.shape[1]])
        if e['type'] == 'VEC3': e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        acc.append(e); return len(acc) - 1
    for name, (at, tris) in prims.items():
        mats.append(dict(name=name)); out.append(dict(attributes={k: add(np.asarray(v, np.float32), 34962) for k, v in at.items()}, indices=add(np.asarray(tris, np.uint32).ravel(), 34963), material=len(mats) - 1))
    data += b'\0' * (-len(data) % 4); n = os.path.basename(path)[:-4]
    j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=n)], materials=mats, meshes=[dict(name=n, primitives=out)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(data))])
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); S = B.struct.pack
    with open(path, 'wb') as f: f.write(S('<4sII', b'glTF', 2, 28 + len(t) + len(data)) + S('<I4s', len(t), b'JSON') + t + S('<I4s', len(data), b'BIN\0') + data)


def great_wave():
    """The king's wave on the horizon, as map-dam/source/build.py makes it, but one metre high. The points hold the flat line it stands on.
    UV1 is how far back a point lies and UV2 how high, both per metre of the wave's height, so the material can give it any height. UV0 is where it is along the wave."""
    prof = [(-1.2, 0), (-1., .012), (-.8, .05), (-.6, .12), (-.42, .22), (-.28, .34), (-.17, .47), (-.1, .6), (-.08, .72), (-.12, .83), (-.2, .91), (-.31, .95), (-.41, .93), (-.47, .86), (-.44, .95), (-.34, 1.03), (-.18, 1.06), (0, 1.03), (.25, .9), (.7, .5), (1.3, 0)]
    n, m = 260, len(prof); at, back, paint = [], [], []
    hue = lambda h: ((np.array(list(bytes.fromhex(h))) / 255 + .055) / 1.055) ** 2.4; mix = lambda a, b, t: a + (b - a) * t
    for i in range(n + 1):
        x = -1000 + 2000 * i / n; k = (1 + .05 * math.sin(x * .021) + .035 * math.sin(x * .047 + 1)) * (1 - .45 * (abs(x) / 1000) ** 2)
        for j, (a, b) in enumerate(prof):
            c = mix(hue('0b5f9e'), hue('35d0d8'), min(1, b))
            if 1 < j < 11: c = mix(c, hue('9beee8'), .35 * max(0, math.sin(x * .16 + b * 5)) ** 3)
            at.append((x, -(x / 1000) ** 2 * 330, 0)); back.append((a, b * k)); paint.append((*(hue('ffffff') if 11 <= j <= 17 or (j == 10 and math.sin(x * .13) > .1) else hue('e8fbff') if j < 2 else c), 1))
    at, back = np.array(at, float), np.array(back, float)
    tris = np.array([t for i in range(n) for j in range(m - 1) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))])
    # Shading for a wave of 60 m, which is close enough for all of them.
    full = at + np.column_stack([np.zeros(len(at)), back[:, 0] * 60, back[:, 1] * 60]); face = np.cross(full[tris[:, 1]] - full[tris[:, 0]], full[tris[:, 2]] - full[tris[:, 0]]); nor = np.zeros_like(full)
    for q in range(3): np.add.at(nor, tris[:, q], face)
    nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
    # Not quite flat: Unreal throws away triangles without any area on import, and that was the whole wave. Ten centimetres are nothing on 90 metres.
    at = at + np.column_stack([np.zeros(len(at)), back[:, 0] * .1, back[:, 1] * .1])
    # The mesh lies almost flat and the material lifts it, so two specks of a centimetre tell the game how much room the wave takes. Else it goes missing when you look up.
    for spot in ((0, 145, 120), (-1000, -470, 0)):
        tris = np.vstack([tris, len(at) + np.arange(3)]); at = np.vstack([at, np.array(spot) + [(0, 0, 0), (.01, 0, 0), (0, .01, 0)]]); back = np.vstack([back, np.zeros((3, 2))]); nor = np.vstack([nor, [(0, 0, 1)] * 3]); paint += [(1, 1, 1, 1)] * 3
    up = lambda v: np.column_stack([v[:, 0], v[:, 2], -v[:, 1]])  # Blender's axes to glTF's
    return {'Great_Wave': (dict(POSITION=up(at), NORMAL=up(nor), COLOR_0=np.array(paint), TEXCOORD_0=np.column_stack([at[:, 0] / 1000, np.zeros(len(at))]), TEXCOORD_1=np.column_stack([back[:, 0], np.zeros(len(at))]), TEXCOORD_2=np.column_stack([back[:, 1], np.zeros(len(at))])), tris)}


def main(src, out):
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(os.path.join(out, 'pictures')); os.makedirs(os.path.join(out, 'pieces'))
    pieces, frames, pictures, notes, looks, start = {}, [], {}, {}, {}, 0
    for file, list_ in PIECES.items():
        g = B.Glb(os.path.join(src, file + '.glb')); used, every = set(), g.j.get('animations', [])
        for name, spec in list_.items():
            root = find(g, spec['root']); below = [g.nodes[i]['name'] for i in g.below(g.by[root]) if 'mesh' in g.nodes[i]]
            if 'step' in spec: only = [n for n in below if str(spec['step']) in n.split('_')[1]]
            else: only = [n for n in below if n in spec.get('only', below)]
            for q in spec.get('spots', ()): g.by[q] = next(i for i in g.below(g.by[root]) if g.nodes[i]['name'] == q)  # every lift has its own seat
            spec = dict(spec, root=root, only=only); g.j['animations'] = [a for a in every if a['name'] in spec.get('keep', (a['name'],))]
            prims, m, clips, places, size = B.bake(g, name, spec); extra = layers(g, root, spec)
            painted, mesh = any(k for k in extra if (extra[k]['paint'] != 1).any()), {}
            for mat, p in prims.items():
                at = {k: np.concatenate(v) for k, v in p['at'].items()}; e = extra[mat]
                if len(e['paint']) != len(at['POSITION']): raise SystemExit(f'{name}: paint and points do not match on {mat}')
                at['COLOR_0'] = e['paint']
                # Two layers of its own first, then the bones, the same way for every piece.
                bones = [at.pop(f'TEXCOORD_{k}') for k in (1, 2, 3)]; at['TEXCOORD_0'], at['TEXCOORD_1'] = e['one'], e['two']
                for k, v in enumerate(bones): at[f'TEXCOORD_{k + 2}'] = v
                mesh[mat] = (at, np.concatenate(p['tris'])); looks[mat] = looks.get(mat, False) or painted
            save(os.path.join(out, 'pieces', f'Fin_{name}.glb'), mesh); used |= set(prims)
            for c in clips.values(): c[0] += start
            pieces[name] = dict(mesh=f'/Game/Art/Props/Fin_{name}.Fin_{name}', shadow=bool(spec.get('shadow', 1)), first=next((c for c in clips if c in LOOPS), next(iter(clips))), clips=clips, spots=places)
            frames.append(m); start += len(m)
            print(f'{name:18} {sum(len(t) for _, t in mesh.values()):6} triangles {m.shape[1]:3} bones {size:6.1f} m  {" ".join(f"{k}:{v[1]}{"~" if v[3] else ""}" for k, v in clips.items())}  {"/".join(prims)}')
        g.j['animations'] = every; B.materials(g, used, os.path.join(out, 'pictures'), pictures, notes)
    for k, n in notes.items(): n['painted'] = bool(looks.get(k)) and 'base' not in n
    save(os.path.join(out, 'pieces', 'Fin_GreatWave.glb'), great_wave())
    wide = max(m.shape[1] for m in frames); sheet = np.zeros((start, wide * 3, 4), np.float32); y = 0
    for m in frames: sheet[y:y + len(m), :m.shape[1] * 3] = m.reshape(len(m), -1, 4); y += len(m)
    B.exr(os.path.join(out, 'finale.exr'), sheet)
    json.dump(dict(pieces=pieces), open(os.path.join(out, 'finale.json'), 'w'), separators=(',', ':')); json.dump(notes, open(os.path.join(out, 'materials.json'), 'w'), indent=1)
    print('finale.exr', sheet.shape[1], 'x', sheet.shape[0], 'largest move', round(float(np.abs(sheet[..., 3]).max()), 1), 'm,', len(pictures), 'pictures')


if __name__ == '__main__': main(*sys.argv[1:3])
