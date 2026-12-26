"""Turns the models of the storm tide and The Drop into plain meshes plus one small picture of all their movements, like bake_finale.py does for the finale.

  python bake_shows.py <folder with the GLB files of export_shows.py> <output folder>

In shows.exr every row is one frame and every bone takes three pixels. storm.json and drop.json say where each clip starts, in the same way as props.json. There are two, so that the coast never loads Redwater's boats.
What cars drive on comes out as plain meshes called Show_Col_*.
"""
import json, os, re, shutil, sys
import numpy as np
import bake_finale as F, bake_props as B  # the finale brings its own list of loops, so ours comes after it

LOOPS = {'Cheese_Peek', 'Cheese_Watch', 'Cheese_Wait', 'Wave_Run', 'Barry_Idle', 'Barry_Hold', 'Rower_Row', 'Rower_Cheer', 'Boat_Wave', 'Slurp_Loop', 'Sand_Spring'}
B.LOOPS, B.ONCE = re.compile('^(?:' + '|'.join(sorted(LOOPS)) + ')$'), set()

CARD = ('Cheese_Score', 'Cheese_Laugh', 'Cheese_Wait')
# File, then per piece: the node it hangs on, and its one mesh if that's another. keep: the only clips it needs. spots and shadow as in bake_props.py.
PIECES = {
    'storm-tide': ('storm', dict(BigCheese=dict(root='BigCheese_Rig', mesh='Big Cheese', shadow=0), **{f'Score{n}': dict(root='BigCheese_Rig', mesh=f'Score {n}', keep=CARD, shadow=0) for n in range(3, 11)},
                                 StormWave=dict(root='StormWave_Rig', mesh='Storm Wave', shadow=0, spots=[f'seat_{n:02}' for n in range(1, 17)]),
                                 **{f'GiantPopcorn{n}': dict(root=f'Giant Popcorn {n}', shadow=0) for n in (1, 2, 3)}, Barry=dict(root='Barry_Rig', mesh='Barry Barometer'))),
    'the-drop': ('drop', dict(**{f'Boat{n}': dict(root=f'Regatta boat {n} afloat') for n in range(1, 9)}, Rower=dict(root='Regatta rower', mesh='Rower'), Oars=dict(root='Regatta rower', mesh='Rower oars', shadow=0),
                              **{f'Hat{n}': dict(root='Regatta rower', mesh=f'Rower hat {n}', shadow=0) for n in range(1, 9)}, BoatRamp=dict(root='Boat wave', mesh='Boat wave ramp', shadow=0), BoatFoam=dict(root='Boat wave', mesh='Boat wave foam', shadow=0),
                              Crown=dict(root='Drop crown', mesh='Drop crown water', shadow=0), SlurpWater=dict(root='Slurp', mesh='Slurp water', shadow=0), SlurpFoam=dict(root='Slurp', mesh='Slurp foam', shadow=0),
                              SpringWater=dict(root='Sand spring', mesh='Sand spring water', shadow=0), SpringSand=dict(root='Sand spring', mesh='Sand spring sand', shadow=0),
                              SignToday=dict(root='Sign • next drop today'), StartNow=dict(root='Regatta start • now', shadow=0), StandToday=dict(root='Regatta stand • today', shadow=0), FlagNow=dict(root='Regatta flag • now'))),
}
# What stops or carries a car. Nobody ever sees it.
SOLID = {'storm-tide': {'Show_Col_StormWave': ('Storm Wave Solid', 'Storm Wave Solid')}, 'the-drop': {'Show_Col_BoatRamp': ('Boat wave', 'Boat wave ramp')}}


def one(g, spec):
    """Marks the piece's mesh so that no other name can begin like it: 'Rower' is also the beginning of 'Rower hat 1'."""
    root = F.find(g, spec['root']); mesh = spec.get('mesh')
    here = [i for i in g.below(g.by[root]) if 'mesh' in g.nodes[i] and (not mesh or re.sub(r'\.\d+$', '', g.nodes[i]['name']) == mesh)]
    if len(here) != 1: raise SystemExit(f'{spec}: wanted one mesh, found {[g.nodes[i]["name"] for i in here]}')
    was = g.nodes[here[0]]['name']; g.nodes[here[0]]['name'] = '>' + was
    return dict(spec, root=root, only=['>' + was]), lambda: g.nodes[here[0]].update(name=was)


def points(g, name, spec):
    prims, m, clips, places, size = B.bake(g, name, spec); extra = F.layers(g, spec['root'], spec); mesh = {}
    for mat, p in prims.items():
        at = {k: np.concatenate(v) for k, v in p['at'].items()}; e = extra[mat]
        if len(e['paint']) != len(at['POSITION']): raise SystemExit(f'{name}: paint and points do not match on {mat}')
        at['COLOR_0'] = e['paint'].copy()
        # The first two layers stay free, then the bones, the same way as for the finale.
        bones = [at.pop(f'TEXCOORD_{k}') for k in (1, 2, 3)]; at['TEXCOORD_1'] = e['two']
        for k, v in enumerate(bones): at[f'TEXCOORD_{k + 2}'] = v
        mesh[mat] = (at, np.concatenate(p['tris']))
    return mesh, m, clips, places, size


def main(src, out):
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(os.path.join(out, 'pieces')); lists, blocks, meshes, looks = {}, {}, {}, {}
    for file, (list_, specs) in PIECES.items():
        g = B.Glb(os.path.join(src, file + '.glb')); every = g.j.get('animations', []); pieces = lists[list_] = {}
        for m in g.j['materials']: looks[B.slug(m['name'])] = m.get('pbrMetallicRoughness', {}).get('roughnessFactor', 1)
        for name, spec in specs.items():
            spec, back = one(g, spec); g.j['animations'] = [a for a in every if a['name'] in spec.get('keep', (a['name'],))]
            for q in spec.get('spots', ()): g.by[q] = next(i for i in g.below(g.by[spec['root']]) if g.nodes[i]['name'] == q)
            mesh, m, clips, places, size = points(g, name, spec); back(); meshes[name], blocks[name] = mesh, m
            if name == 'BoatRamp':  # its far end is cut straight. There it dissolves, so no pale line lies on the sea
                for at, _ in mesh.values(): x = at['POSITION'][:, 0]; at['COLOR_0'][:, 3] = np.clip((x - x.min()) / 4.5, 0, 1)
            pieces[name] = dict(mesh=f'/Game/Art/Props/Show_{name}.Show_{name}', shadow=bool(spec.get('shadow', 1)), first=next((c for c in clips if c in LOOPS), next(iter(clips))), clips=clips, spots=places)
            print(f'{name:14} {sum(len(t) for _, t in mesh.values()):6} triangles {m.shape[1]:3} bones {size:6.1f} m  {" ".join(f"{k}:{v[1]}{"~" if v[3] else ""}" for k, v in clips.items())}  {"/".join(mesh)}')
        g.j['animations'] = []
        for name, (root, mesh) in SOLID[file].items():
            spec, back = one(g, dict(root=root, mesh=mesh)); made = points(g, name, spec)[0]; back()
            F.save(os.path.join(out, 'pieces', name + '.glb'), {k: (dict(POSITION=at['POSITION'], NORMAL=at['NORMAL'], TEXCOORD_0=at['TEXCOORD_0']), t) for k, (at, t) in made.items()})
    where, sheet, _ = B.pack(blocks, {})
    for pieces in lists.values():
        for name, p in pieces.items():
            y, x = where[name]
            for c in p['clips'].values(): c[0] += y
            for at, _ in meshes[name].values(): at['TEXCOORD_2'] = at['TEXCOORD_2'] + x; at['TEXCOORD_4'] = at['TEXCOORD_4'] + [x, 0]
            F.save(os.path.join(out, 'pieces', f'Show_{name}.glb'), meshes[name])
    B.exr(os.path.join(out, 'shows.exr'), sheet)
    for name, pieces in lists.items(): json.dump(dict(pieces=pieces), open(os.path.join(out, name + '.json'), 'w'), separators=(',', ':'))
    json.dump(looks, open(os.path.join(out, 'materials.json'), 'w'), indent=1)
    print('shows.exr', sheet.shape[1], 'x', sheet.shape[0], 'largest move', round(float(np.abs(sheet[..., 3]).max()), 1), 'm')


if __name__ == '__main__': main(*sys.argv[1:3])
