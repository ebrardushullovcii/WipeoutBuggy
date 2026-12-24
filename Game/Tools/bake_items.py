"""Turns what the car throws into plain meshes plus one small picture of all their movements, like bake_props.py does for the weapons: Grandpa, the goat, the springboard and the marks for aiming.

  python bake_items.py <folder with the GLB files> <output folder>

One clip is made right here: Board_Bend goes from the straight board to the fully bent one, so the game can stop anywhere in between. The farther the throw, the deeper it bends.
items.json says where each clip starts, in the same way as props.json, and where the springboard goes on each car.
"""
import json, os, re, shutil, sys
import numpy as np
import bake_props as B

B.LOOPS, B.ONCE = re.compile('^(?:Goat_(?:Hold|Fly|Run|Mad)|Grandpa_(?:Sleep|Stir|Stomp)|Board_Hold)$'), set()
# File, then per piece: root, only, spots and shadow as in bake_props.py. The small parts of Grandpa only show in some clips, and Items.cpp knows in which.
PIECES = {
    'goat/angry-goat': dict(Goat=dict(only=['Goat_Mesh', 'Goat_Towel']), Goat_Thread=dict(root='Goat', only=['Goat_Thread'], clips=['Goat_Leave'], shadow=0), Goat_Star=dict(shadow=0)),
    'grandpa/grandpas-nap': dict(Grandpa=dict(only=['Grandpa_Mesh', 'Grandpa_Chair', 'Grandpa_Parasol']), **{'Grandpa_' + n: dict(root='Grandpa', only=['Grandpa_' + n], shadow=int(n == 'Paper')) for n in ('Paper', 'Zzz', 'Shout', 'Grumble')}),
    'springboard/springboard': dict(Springboard=dict(only=['Springboard_Mesh'], spots=['Item_Spot']), Springboard_Bars=dict(root='Springboard', only=['Springboard_Bars'], clips=0), Springboard_BikeBars=dict(root='Springboard', only=['Springboard_BikeBars'], clips=0)),
    'aim/aim': {n: dict(shadow=0) for n in ('Aim_Float', 'Aim_Float_White', 'Aim_Float_No', 'Aim_Mark', 'Aim_Mark_No', 'Aim_Column')},
}


def bend(g, frames=24):
    """Board_Bend: from the end of Board_Out to the start of Board_Hold."""
    clips = {a['name']: a for a in g.j['animations']}; out, hold = clips['Board_Out'], clips['Board_Hold']; new = dict(name='Board_Bend', channels=[], samplers=[])
    def keep(a): i = len(g.j['accessors']) + len(g.kept) + 1000; g.kept[i] = a; return i
    when = keep(np.array([[0.], [frames / B.FPS]])); held = {(c['target']['node'], c['target']['path']): hold['samplers'][c['sampler']] for c in hold['channels']}
    for c in out['channels']:
        t = c['target']; a = g.get(out['samplers'][c['sampler']]['output'])[-1]; b = g.get(held[t['node'], t['path']]['output'])[0]
        new['samplers'].append(dict(input=when, output=keep(np.array([a, b], float)))); new['channels'].append(dict(target=t, sampler=len(new['samplers']) - 1))
    g.j['animations'].append(new)


def bake_all(src, out, list_of_pieces, name_of_sheet, prefix, before=lambda file, g: None):
    """Bakes every piece into one sheet of its own. Returns the pieces for the json."""
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(os.path.join(out, 'pictures')); os.makedirs(os.path.join(out, 'pieces'))
    pieces, frames, pictures, notes, start = {}, [], {}, {}, 0
    for file, list_ in list_of_pieces.items():
        g = B.Glb(os.path.join(src, file + '.glb')); used = set()
        before(file, g)
        for name, spec in list_.items():
            prims, m, clips, places, size = B.bake(g, name, spec)
            B.save(os.path.join(out, 'pieces', prefix + name + '.glb'), prims); used |= set(prims)
            for c in clips.values(): c[0] += start
            pieces[name] = dict(mesh=f'/Game/Art/Props/{prefix}{name}.{prefix}{name}', shadow=bool(spec.get('shadow', 1)), first=next((c for c in clips if B.LOOPS.search(c)), next(iter(clips))), clips=clips, spots=places)
            frames.append(m); start += len(m)
            print(f'{name:20} {sum(sum(len(t) for t in p["tris"]) for p in prims.values()):6} triangles {m.shape[1]:3} bones {size:5.1f} m  {" ".join(f"{k}:{v[1]}{"~" if v[3] else ""}" for k, v in clips.items())}  {"/".join(prims)}')
        B.materials(g, used, os.path.join(out, 'pictures'), pictures, notes)
    wide = max(m.shape[1] for m in frames); sheet = np.zeros((start, wide * 3, 4)); y = 0
    for m in frames: sheet[y:y + len(m), :m.shape[1] * 3] = m.reshape(len(m), -1, 4); y += len(m)
    B.exr(os.path.join(out, name_of_sheet + '.exr'), sheet); json.dump(notes, open(os.path.join(out, 'materials.json'), 'w'), indent=1)
    print(name_of_sheet + '.exr', sheet.shape[1], 'x', sheet.shape[0], 'largest move', round(float(np.abs(sheet[..., 3]).max()), 1), 'm,', len(pictures), 'pictures')
    return pieces


def main(src, out):
    pieces = bake_all(src, out, PIECES, 'items', 'Item_', lambda file, g: bend(g) if 'springboard' in file else None)
    cars = json.load(open(os.path.join(src, 'springboard', 'places.json'), encoding='utf8'))['cars']
    json.dump(dict(pieces=pieces, cars=cars), open(os.path.join(out, 'items.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__': main(*sys.argv[1:3])
