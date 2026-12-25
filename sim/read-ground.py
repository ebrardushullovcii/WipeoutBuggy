"""Reads what kind of ground lies where on a map, so the simulation knows what tires are worth.
Uses the same rules as the game's own export, so sand here is sand there. Never saves the map.
Use: blender -b --factory-startup -t 2 -P sim/read-ground.py -- <map.blend> sim/ground-<map>.json [water level]"""
import json, os, re, sys


def ground_rules(text):
    start = re.search(r'^GROUND = \(', text, re.M)
    end = re.search(r'^def trunk\(', text, re.M)
    if not start or not end or end.start() <= start.start():
        raise ValueError('Game/Tools/export_art.py needs "GROUND = (" before "def trunk("')
    return text[start.start():end.start()]


if __name__ == '__main__':
    import bpy
    import numpy as np
    source, target, *water = sys.argv[sys.argv.index('--') + 1:]
    WATER = float(water[0]) if water else 0  # metres. A map without water needs a number below its lowest point
    CELL = 4  # metres
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Game/Tools/export_art.py'), encoding='utf8') as f:
        exec(ground_rules(f.read()))
    with bpy.data.libraries.load(source, link=False) as (have, take):
        take.collections = [c for c in have.collections if c.startswith('01')]
    pts, kinds, seen = [], [], {}
    for coll in take.collections:
        for o in coll.all_objects:
            if o.type != 'MESH' or 'Dye' not in o.data.color_attributes: continue
            assert o.parent is None, o.name
            me = o.data; seen[o.name] = classify(me); n = len(me.polygons)
            mid = np.empty(n*3, np.float32); me.polygons.foreach_get('center', mid); k = np.empty(n, np.int32); me.polygons.foreach_get('material_index', k)
            m = np.array(o.matrix_basis); pts.append(mid.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]); kinds.append(k)
    p, k = np.concatenate(pts), np.concatenate(kinds)
    x0, y0 = np.floor(p[:, :2].min(0)/CELL).astype(int); w, h = np.ceil(p[:, :2].max(0)/CELL).astype(int) - (x0, y0) + 1
    i, j = (np.floor(p[:, 0]/CELL).astype(int) - x0), (np.floor(p[:, 1]/CELL).astype(int) - y0)
    top = np.full((h, w), -99.); np.maximum.at(top, (j, i), p[:, 2])
    near = p[:, 2] > top[j, i] - 1.5  # what you drive on, not what lies under a bridge
    votes = np.zeros((h, w, 4)); np.add.at(votes, (j[near], i[near], k[near]), 1)
    z, n = np.zeros((h, w)), np.zeros((h, w)); np.add.at(z, (j[near], i[near]), p[near, 2]); np.add.at(n, (j[near], i[near]), 1); z /= np.maximum(n, 1)
    rows = [''.join('.' if not votes[r, c].any() else 'W' if z[r, c] < WATER else 'GDSM'[votes[r, c].argmax()] for c in range(w)) for r in range(h)]
    json.dump(dict(cell=CELL, x0=int(x0)*CELL, y0=int(y0)*CELL, letters='G grass, D dirt, S sand, M mud, W water, . off the map', rows=rows), open(target, 'w'))
    print('RESULT', w, 'x', h, seen, {c: sum(r.count(c) for r in rows) for c in 'GDSMW.'}, 'z', z.min(), z.max())
