"""Prepare the longer Abandon Ship's car deck after settle_race.py, before the map import.

python Game/Tools/car_deck.py <race_AbandonShipLong folder>

Only writes car_deck.json. The map still carries the old parking for F1. All of the new
pieces come from this race, including the passengers in the duck boats.
"""
import argparse
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from settle_race import Surface
from stretch_race import Glb, OURS


def parking(folder):
    layout = json.loads((folder / 'layout.json').read_text(encoding='utf8'))
    route = layout['route']
    points = np.asarray(route['points'])
    metres = route['first'] + route['step'] * np.arange(len(points))
    half = np.asarray(route['half'])
    if abs(route['length'] - 4200) > 1 or 'longer' not in route:
        raise ValueError('Expected the 4,200 m Abandon Ship')

    @lru_cache(None)
    def triangles(name):
        g = Glb(folder / (name + '.glb'))
        return np.concatenate([(g.list(q['attributes']['POSITION']) @ OURS.T)[g.list(q['indices']).reshape(-1, 3)]
                               for m in g.doc['meshes'] for q in m['primitives']])

    # Several floors lie above each other. The car deck itself rolls up at both edges.
    floor = Surface(np.concatenate([triangles(p['mesh']) for p in layout['places'] if p['mesh'].startswith('Car_deck_floor_')]))
    def height(pt):
        z = floor.heights(pt)
        if not len(z):
            raise ValueError(f'Outside the car deck at {pt}')
        return z.max()

    def unit(v):
        return v / np.linalg.norm(v)

    pieces = []
    occupied = []
    for item in layout['places']:
        if item['mesh'].startswith(('Leak_', 'Deck_sign_', 'Giant_duck', 'FLY_', 'PASS_Post')):
            mat = np.asarray(item['matrix'])
            vertices = triangles(item['mesh']).reshape(-1, 3) @ mat[:3, :3].T + mat[:3, 3]
            occupied.append((vertices.min(0), vertices.max(0), item['name']))
    fewest = 100.
    def put(name, station, across, size=1., angle=0, slide=False):
        """Across is positive to the driver's right. Local X of a sliding car points downhill."""
        nonlocal fewest
        at = int(np.searchsorted(metres, station))
        mid = np.array([np.interp(station, metres, axis) for axis in points[:, :2].T])
        ahead = unit(points[at + 1, :2] - points[at - 1, :2])
        right = np.array([ahead[1], -ahead[0]])
        xy = mid + right * across
        inward = -np.sign(across) * right
        a = np.deg2rad(angle)
        along = inward if slide else ahead * np.cos(a) - right * np.sin(a)
        other = np.array([-along[1], along[0]])
        # Sample the bank along the whole slide. Cars turn with the slope as they roll down.
        def pose(pos):
            rise = (height(pos + along) - height(pos - along)) / 2
            x = unit(np.r_[along, rise])
            up = unit(np.cross(x, np.r_[other, (height(pos + other) - height(pos - other)) / 2]))
            mat = np.eye(4)
            mat[:3, :3] = np.column_stack([x, np.cross(up, x), up]) * size
            mat[:3, 3] = np.r_[pos, height(pos) - .04]
            return mat
        path = [pose(xy + along * k) for k in range(5 if slide else 1)]
        if slide and path[0][2, 3] - path[-1][2, 3] < .4:
            raise ValueError(f'No downhill run for {name} at {station}')
        vertices = triangles(name).reshape(-1, 3)
        ends = np.vstack([vertices @ mat[:3, :3].T + mat[:3, 3] for mat in path])
        # Measure against the curved road, including the shoulders near the jump.
        clearance = np.inf
        for j in np.flatnonzero(abs(metres - station) < 15):
            d = points[j + 1, :2] - points[j, :2]
            off = ends[:, :2] - points[j, :2]
            k = np.clip((off @ d) / (d @ d), 0., 1.)
            gap = np.linalg.norm(off - k[:, None] * d, axis=1) - half[j] - k * (half[j + 1] - half[j])
            clearance = min(clearance, gap.min())
        if clearance < 2.5:
            raise ValueError(f'{name} at {station} only {clearance:.1f} m from the kerb')
        fewest = min(fewest, clearance)
        lo, hi = ends.min(0), ends.max(0)
        for low, high, near in occupied:
            if (lo < high + .2).all() and (hi > low - .2).all():
                raise ValueError(f'{name} at {station} overlaps {near}')
        occupied.append((lo, hi, station))
        pieces.append(dict(mesh=name, station=station, poses=[mat.tolist() for mat in path]))

    # The luggage is leaving first. Orderly rows give way to a train of loaded trolleys.
    for side in (-1, 1):
        for i in range(10):
            # Leave room for the water coming out of the walls.
            if (side < 0 and i == 6) or (side > 0 and i in (3, 5, 7, 9)):
                continue
            put(f'Parked_car_{1 + (i * 5 + side) % 6}', 2633 + i * 13 + side * 3, side * 20.6, 1.12, -90)
    for i in range(7):
        put('Cabin_trolley', 2650 + i * 9, -15.5, 1.16, -10 + i * 4)
    # Cars on the sloping shoulders lose their handbrakes, first on one side, then the other.
    for start, side, spacing in ((2795, 1, 8), (2847, -1, 10), (2971, 1, 10)):
        for i in range(3):
            put(f'Parked_car_{1 + (i * 2 + side + 1) % 6}', start + i * spacing, side * 20.65, 1.07, slide=True)
        for i in range(4):
            put(f'Parked_car_{i + 2}', start + i * 11, -side * 18.8, 1.1, side * (i * 8 - 12))
    # The wall on the right opens to the sea. Leave the opening alone.
    # The other side has become a lifeboat queue, with some questionable lifeboats.
    for i in range(10):
        put(('Duck_boat_1', 'Duck_boat_2', 'Cabin_bathtub')[i % 3], 3010 + i * 19, -16.9, 1.18, -22)
    for i in range(6):
        put('Cabin_trolley', 3216 + i * 10, -16., 1.18, 20)

    # Give the giant duck and the jump the full view. The band is still playing
    # on the far side, and passengers have parked their duck boats in the marina.
    put('Ballroom_piano', 3426, -19., 1.16, 35)
    put('Quartet', 3458, -19., 1.38, -33)
    for i in range(3):
        put('Beach_set_1', 3423 + i * 14, 19., 1.2, -105)
    for i in range(8):
        side = 1 if i % 2 else -1
        put(f'Duck_boat_{1 + i % 2}', 3485 + i * 14, side * 17.1, 1.25, 22 * side)
        put(f'Parked_car_{1 + i % 6}', 3485 + i * 14, -side * 17.55, 1.09, -30 * side)
    for i in range(4):
        put('Cabin_bathtub' if i == 3 else 'Duck_boat_1', 3608 + i * 16, (1 if i % 2 else -1) * 16.5, 1.08, 0)
    before = sum(len(triangles(p['mesh'])) for p in layout['places'] if p['mesh'].startswith('Parked_car_'))
    after = sum(len(triangles(p['mesh'])) for p in pieces)
    if after > before:
        raise ValueError(f'Car deck exceeds the original {before} triangles')
    print(f'{len(pieces)} props, {sum(len(p["poses"]) > 1 for p in pieces)} moving, {fewest:.2f} m minimum clearance, {before} to {after} triangles')
    return pieces


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    data = parking(args.folder)
    (args.output or args.folder / 'car_deck.json').write_text(json.dumps(data, allow_nan=False), encoding='utf8')
