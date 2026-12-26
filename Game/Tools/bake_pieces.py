"""Turns a map's own models into plain meshes plus one small picture of all their movements, like bake_props.py does for the weapons.

  python bake_pieces.py <art folder> <ArtCache> [map ...]

Every map has a list of its own, Tools/pieces/<Map>.py, and gets sets of its own: a picture of movements, a .json and a folder in the game that no other map shares.
So a new model on one map never bakes or imports anything of another one. See docs/map-pieces.md.
"""
import glob, json, os, shutil, sys
import numpy as np
import bake_props as B
import map_pieces


def bake_set(art, cache, name, set_, sheet, list_):
    B.LOOPS, B.ONCE = map_pieces.loops(name), set()
    out = os.path.join(cache, 'pieces', name, set_); shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, 'pictures')); os.makedirs(os.path.join(out, 'pieces'))
    pieces, frames, shapes, pictures, notes = {}, {}, {}, {}, {}
    for file, specs in list_.items():
        ready = os.path.join(art, file + '.glb'); made = map_pieces.glb(cache, name, file); path = ready if os.path.exists(ready) else made
        if not os.path.exists(path): raise SystemExit(f'{name}: {file} is neither exported nor there as a .glb')
        g = B.Glb(path); used = set()
        for piece, spec in specs.items():
            if piece.lower() in {p.lower() for p in pieces}: raise SystemExit(f'{name}: two pieces called {piece}')
            prims, m, clips, places, size = B.bake(g, piece, spec)
            shapes[piece] = prims; frames[piece] = m; used |= set(prims)
            pieces[piece] = dict(mesh=f'/Game/Art/Pieces/{set_}/{piece}.{piece}', shadow=bool(spec.get('shadow', 1)), first=spec.get('first') or next((c for c in clips if B.LOOPS.search(c)), next(iter(clips))), clips=clips, spots=places)
            if pieces[piece]['first'] not in clips: raise SystemExit(f'{piece} has no clip {pieces[piece]["first"]}, only {list(clips)}')
            print(f'{piece:22} {sum(sum(len(t) for t in p["tris"]) for p in prims.values()):6} triangles {m.shape[1]:3} bones {size:5.1f} m  {" ".join(f"{k}:{v[1]}{"~" if v[3] else ""}" for k, v in clips.items())}  {"/".join(prims)}')
        for icon in glob.glob(os.path.join(art, os.path.dirname(file), 'icons', '*.png')): os.makedirs(os.path.join(out, 'icons'), exist_ok=True); shutil.copy(icon, os.path.join(out, 'icons'))
        B.materials(g, used, os.path.join(out, 'pictures'), pictures, notes)
    where, moves, _ = B.pack(frames, {})
    for piece, prims in shapes.items():
        y, x = where[piece]
        for c in pieces[piece]['clips'].values(): c[0] += y
        for p in prims.values():
            for v in p['at']['TEXCOORD_1']: v += x
            for v in p['at']['TEXCOORD_3']: v[:, 0] += x
        B.save(os.path.join(out, 'pieces', piece + '.glb'), prims)
    B.exr(os.path.join(out, f'Moves_{set_}.exr'), moves)
    with open(os.path.join(out, sheet + '.json'), 'w') as f: json.dump(dict(pieces=pieces), f, separators=(',', ':'))
    with open(os.path.join(out, 'materials.json'), 'w') as f: json.dump(notes, f, indent=1)
    print(f'Moves_{set_}.exr', moves.shape[1], 'x', moves.shape[0], 'largest move', round(float(np.abs(moves[..., 3]).max()), 1), 'm,', len(pictures), 'pictures,', len(notes), 'paints')


def main(art, cache, *only):
    for name in only or map_pieces.maps():
        for set_, sheet, list_ in map_pieces.sets(name): bake_set(art, cache, name, set_, sheet, list_)


if __name__ == '__main__': main(*sys.argv[1:])
