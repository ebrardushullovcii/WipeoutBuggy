"""Small, reviewed corrections to the original race levels, in Blender metres.

Applied when assembling the level, after any stretching. The longer races have
their own placement pass and never receive these corrections.
"""
import csv
import math
from pathlib import Path


def place(track, places):
    with Path(__file__).with_name('race_scenery.csv').open(encoding='utf8') as f:
        moves = {row['Name']: row for row in csv.DictReader(f) if row['Track'] == track}
    for p in places:
        row = moves.get(p['name'])
        if not row or p['role'] != row['Role'] or p['role'] not in ('prop', 'far', 'foliage'):
            continue
        m = p['matrix']
        if any(abs(m[i][3] - float(row[k])) > .002 for i, k in enumerate('XYZ')):
            continue
        for i, k in enumerate('XYZ'):
            m[i][3] += float(row['Move' + k])
        # Two menu boards stand on especially tight bends. A smaller board
        # fits the wall there. MoveZ keeps their lettering at eye level.
        scale = float(row['Scale'])
        for axis in m[:3]:
            for i in range(3):
                axis[i] *= scale
        angle = math.radians(float(row['Turn']))
        if angle:
            c, s = math.cos(angle), math.sin(angle)
            for i in range(3):
                x, y = m[0][i], m[1][i]
                m[0][i], m[1][i] = c*x - s*y, s*x + c*y
        del moves[p['name']]
    if moves:
        print('SCENERY no longer in the same place:', track, list(moves))
